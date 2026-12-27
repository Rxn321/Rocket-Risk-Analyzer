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


if __name__ == "__main__":
    test_example()
