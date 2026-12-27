import os
from pathlib import Path
from zipfile import ZipFile
import jpype

HOME = Path(os.getenv("OPENROCKET_HOME", r"C:\Program Files\OpenRocket"))
JAR = HOME / "jar/OpenRocket-24.12.jar"


def example():
    with ZipFile(JAR) as jar:
        return jar.read("datafiles/examples/A simple model rocket.ork")


def start():
    jpype.startJVM(str(HOME / "jre/bin/server/jvm.dll"), "-Djava.awt.headless=true",
                   "--add-opens=java.base/java.lang=ALL-UNNAMED", classpath=[str(JAR)])
    jpype.JClass("org.slf4j.LoggerFactory").getLogger("ROOT").setLevel(jpype.JClass("ch.qos.logback.classic.Level").WARN)
    return jpype.JPackage("info").openrocket

from tempfile import TemporaryDirectory
from threading import RLock
from random import Random
from math import isfinite, hypot

lock = RLock()


def bind_presets(core):
    """Expose the headless core database through the DAO used by the .ork loader."""
    app = core.startup.Application
    injector = app.getInjector()
    dao = core.database.ComponentPresetDao.class_
    guice = jpype.JPackage("com").google.inject
    if injector.getExistingBinding(guice.Key.get(dao)) is not None:
        return
    database = injector.getInstance(core.database.ComponentPresetDatabase.class_)

    def configure(binder):
        binder.bind(dao).toInstance(database)

    module = jpype.JProxy(guice.Module, dict(configure=configure))
    app.setInjector(injector.createChildInjector(module))


def load(data):
    with lock, TemporaryDirectory() as folder:
        if not jpype.isJVMStarted():
            start()
        core = jpype.JPackage("info").openrocket.core
        if not core.startup.OpenRocketCore.isInitialized():
            core.startup.OpenRocketCore.initialize()
        bind_presets(core)
        path = Path(folder) / "design.ork"
        path.write_bytes(data)
        loader = core.file.GeneralRocketLoader(jpype.java.io.File(str(path)))
        doc = loader.load()
        return doc, [str(w) for w in loader.getWarnings()]


def structure_mass(sim):
    calculator = jpype.JPackage("info").openrocket.core.masscalc.MassCalculator
    return float(calculator.calculateStructure(sim.getActiveConfiguration()).getMass())


def parachutes(sim):
    chute = jpype.JPackage("info").openrocket.core.rocketcomponent.Parachute
    return [p for p in sim.getActiveConfiguration().getActiveComponents()
            if isinstance(p, chute)]


def flights(sim, count, low, high, seed, mass_pct=0., cd_pct=0., chute_index=0, envelopes=None):
    """Run on a disposable simulation loaded separately from the displayed design."""
    rng = Random(seed)
    mass_rng = Random(f"mass:{seed}")
    cd_rng = Random(f"cd:{seed}")
    types = jpype.JPackage("info").openrocket.core.simulation.FlightDataType
    with lock:
        opts = sim.getOptions()
        initial = structure_mass(sim)
        parts = [(p, p.getMass()) for p in sim.getActiveConfiguration().getActiveComponents()
                 if p.getMass() > 0 and p.getMassOverriddenBy() is None]
        chutes = parachutes(sim)
        chute = chutes[chute_index] if chutes else None
        if cd_pct and chute is None:
            raise ValueError("No active parachute.")
        base_cd = chute.getCD() if chute is not None else None
        for i in range(count):
            factor = 1 + mass_rng.uniform(-mass_pct, mass_pct) / 100
            if mass_pct:
                for part, mass in parts:
                    if not part.isMassOverridden():
                        part.setSubcomponentsOverriddenMass(False)
                        part.setMassOverridden(True)
                    part.setOverrideMass(mass * factor)
            actual = structure_mass(sim)
            if abs(actual - initial * factor) > max(1e-8, initial * 1e-5):
                raise ValueError("Mass overrides prevent proportional scaling. Set mass variation to zero.")
            if cd_pct:
                chute.setCDAutomatic(False)
                chute.setCD(base_cd * (1 + cd_rng.uniform(-cd_pct, cd_pct) / 100))
            wind = rng.uniform(low, high)
            opts.setWindSpeedAverage(wind)
            opts.setRandomSeed(rng.randrange(1, 2147483647))
            sim.simulate()
            data = sim.getSimulatedData()
            if data.getBranchCount() != 1:
                raise ValueError("Only single-branch flights are supported.")
            branch = data.getBranch(0)
            x, y = (float(branch.getLast(t)) for t in
                    (types.TYPE_POSITION_X, types.TYPE_POSITION_Y))
            speed = float(data.getGroundHitVelocity())
            if not all(map(isfinite, (x, y, speed))):
                raise ValueError(f"No complete landing data for trial {i+1}.")
            if envelopes is not None:
                envelopes.capture(branch, types)
            yield dict(trial=i+1, wind=wind, x=x, y=y, drift=hypot(x,y),
                       structure_kg=actual, parachute_cd=chute.getCD() if chute is not None else None,
                       speed=abs(speed), apogee=float(data.getMaxAltitude()),
                       warnings=" | ".join(map(str, data.getWarningSet())))
