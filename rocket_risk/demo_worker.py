"""Run one bounded, bundled-example batch in a disposable Python/JVM process."""
import gzip
import json
from pathlib import Path
import sys

from . import engine
from .envelopes import Envelopes


def generate(config):
    count = config["count"]
    if not 1 <= count <= 50:
        raise ValueError("Demo batches support 1–50 trials.")
    doc, warnings = engine.load(engine.example())
    sim = doc.getSimulation(0)
    opts = sim.getOptions()
    chute = engine.parachutes(sim)[0]
    base = float(opts.getWindSpeedAverage())
    low, high = max(0., base-config["spread"]), base+config["spread"]
    profiles = Envelopes()
    result = dict(design=str(doc.getRocket().getName()), simulation=str(sim.getName()),
                  mass_g=engine.structure_mass(sim)*1000, chute=str(chute.getName()),
                  diameter_cm=chute.getDiameter()*100, cd=chute.getCD(), base=base,
                  lat=opts.getLaunchLatitude(), lon=opts.getLaunchLongitude(),
                  warnings=warnings, config=config)
    result["rows"] = list(engine.flights(sim, count, low, high, config["seed"],
                          config["mass"], config["drag"], envelopes=profiles,
                          levels=config["levels"], wind_pct=config["variation"]))
    result["samples"] = [sample.tolist() for sample in profiles.samples]
    return result


if __name__ == "__main__":
    output = Path(sys.argv[1])
    if len(sys.argv) == 3:
        engine.JAR = Path(sys.argv[2])
        engine.start(cloud=True)
    with gzip.open(output, "wt", encoding="utf8") as stream:
        json.dump(generate(json.load(sys.stdin)), stream, separators=(",", ":"))
