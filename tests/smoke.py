from pathlib import Path
from rocket_risk import engine
engine.start()
from streamlit.testing.v1 import AppTest
app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=90).run()
assert not app.exception and not app.error, (app.exception,app.error)
app.sidebar.number_input[5].set_value(1.)
app.sidebar.number_input[0].set_value(5.)
app.sidebar.number_input[1].set_value(10.)
app.sidebar.button[0].click().run()
assert len(app.metric)==3 and not app.exception, (app.exception,app.error)
assert len(app.get("plotly_chart")) == 8
assert app.title[0].value == "Rocket Risk Analyzer"
df = next(t.value for t in app.dataframe if "trial" in t.value.columns)
assert df["Structure (g)"].nunique() > 1 and df.parachute_cd.nunique() > 1
next(x for x in app.selectbox if x.label == "Inspect a failed trial").select(int(df.trial.iloc[1])).run()
assert not app.exception and df.equals(next(t.value for t in app.dataframe if "trial" in t.value.columns))
app.sidebar.toggle[0].set_value(True).run()
assert app.session_state["dark_mode"] and not app.exception
assert df.equals(next(t.value for t in app.dataframe if "trial" in t.value.columns))
app.sidebar.toggle[1].set_value(True).run()
converted = next(t.value for t in app.dataframe if "trial" in t.value.columns)
assert converted.status.equals(df.status)
assert (converted["Drift (ft)"] * .3048 - df["Drift (m)"]).abs().max() < 1e-8
assert abs(app.sidebar.number_input[5].value * .3048 - 1) < 1e-8
app.main.toggle[0].set_value(True).run()
assert any("France" in item.value for item in app.caption)
assert all(widget.label != "Basemap" for widget in app.selectbox)
assert not app.exception and len(app.get("plotly_chart")) == 9
next(x for x in app.selectbox if x.label == "Landing layer").select("Heatmap").run()
assert not app.exception and len(app.get("plotly_chart")) == 9
app.main.toggle[0].set_value(False).run()
app.sidebar.toggle[1].set_value(False).run()
assert df.equals(next(t.value for t in app.dataframe if "trial" in t.value.columns))
app.sidebar.toggle[0].set_value(False).run()

def save_run(name):
    app.text_input[0].set_value(name)
    next(b for b in app.button if b.label == "Save for comparison").click().run()
    assert not app.exception

save_run("First")
app.sidebar.number_input[5].set_value(25.)
app.sidebar.number_input[0].set_value(0.)
app.sidebar.number_input[1].set_value(0.)
app.sidebar.button[0].click().run()
baseline = next(t.value for t in app.dataframe if "trial" in t.value.columns)
doc, _ = engine.load(engine.example())
sim = doc.getSimulation(0)
assert (baseline["Structure (g)"] == engine.structure_mass(sim)*1000).all()
assert (baseline.parachute_cd == engine.parachutes(sim)[0].getCD()).all()
save_run("Second")
saved = app.session_state["comparisons"]
assert saved["First"]["Radius (m)"] == 1 and saved["Second"]["Radius (m)"] == 25
assert any("Recovery limits differ" in w.value for w in app.warning)
next(b for b in app.button if b.label == "Remove selected run").click().run()
assert list(app.session_state["comparisons"]) == ["Second"]
print("PASS", [m.value for m in app.metric])
