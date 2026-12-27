import engine
engine.start()
from streamlit.testing.v1 import AppTest
app = AppTest.from_file("app.py", default_timeout=90).run()
assert not app.exception and not app.error, (app.exception,app.error)
app.number_input[5].set_value(1.)
app.number_input[0].set_value(5.)
app.number_input[1].set_value(10.)
app.button[0].click().run()
assert len(app.metric)==3 and not app.exception, (app.exception,app.error)
assert len(app.get("plotly_chart")) == 8
assert app.title[0].value == "Rocket Risk Analyzer"
df = app.dataframe[0].value
assert df.structure_kg.nunique() > 1 and df.parachute_cd.nunique() > 1
next(x for x in app.selectbox if x.label == "Inspect a failed trial").select(int(df.trial.iloc[1])).run()
assert not app.exception and df.equals(app.dataframe[0].value)
app.number_input[5].set_value(25.)
app.number_input[0].set_value(0.)
app.number_input[1].set_value(0.)
app.button[0].click().run()
baseline = app.dataframe[0].value
doc, _ = engine.load(engine.example())
sim = doc.getSimulation(0)
assert (baseline.structure_kg == engine.structure_mass(sim)).all()
assert (baseline.parachute_cd == engine.parachutes(sim)[0].getCD()).all()
print("PASS", [m.value for m in app.metric])
