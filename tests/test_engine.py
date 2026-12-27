from rocket_risk import engine


def test_example():
    doc, warnings = engine.load(engine.example())
    # Preset-bearing files ask for the DAO even when the example does not.
    app = engine.jpype.JPackage("info").openrocket.core.startup.Application
    assert app.getComponentPresetDao().listAll().size() > 0
    sim = doc.getSimulation(0)
    print(sim.getOptions().getWindModelType(), warnings)
    rows = list(engine.flights(sim, 3, 1., 3., 42))
    varied = list(engine.flights(sim, 4, 2., 2., 42, 5., 10.))
    for key in ("structure_kg", "parachute_cd", "speed"):
        assert len({r[key] for r in varied}) == 4
    print("PASS", varied[0])
    assert len({r['drift'] for r in rows}) > 1
    replay = list(engine.flights(sim, 3, 1., 3., 42))
    assert [r["wind"] for r in rows] == [r["wind"] for r in replay]
    east = ((0., 3., 90.),)
    manual = next(engine.flights(sim, 1, 0., 0., 42, levels=east))
    assert manual["wind"] == 3. and manual["x"] < 0
    levels = ((0., 0., 90.), (100., 6., 90.))
    varied = list(engine.flights(sim, 3, 0., 0., 42, levels=levels, wind_pct=10.))
    factors = [row["wind_factor"] for row in varied]
    assert len(set(factors)) == 3 and all(.9 <= f <= 1.1 for f in factors)
    model = sim.getOptions().getMultiLevelWindModel()
    for height, speed in [(0., 0.), (50., 3.), (200., 6.)]:
        vector = model.getWindVelocity(0., 1500., height)
        assert abs(vector.x - speed * factors[-1]) < 1e-6


if __name__ == "__main__":
    test_example()
