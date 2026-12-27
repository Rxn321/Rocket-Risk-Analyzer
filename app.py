import hashlib

import streamlit as st
import pandas as pd
import plotly.express as px

from rocket_risk import theme, dashboard, report, comparison, engine, failures, geography, sensitivity
from rocket_risk.envelopes import Envelopes
from rocket_risk.units import METRIC, IMPERIAL, input_si

st.set_page_config(page_title="Rocket Risk Analyzer", layout="wide")
dashboard.header()
theme.configure()
imperial = st.sidebar.toggle("Imperial units", key="imperial")
u = IMPERIAL if imperial else METRIC
st.sidebar.caption("Feet · ft/s · mph · pounds · inches" if imperial else "Metres · m/s · grams · centimetres")
st.caption("Recovery analysis only. Distance and impact speed checks cannot establish flight safety or certification eligibility.")
file = st.sidebar.file_uploader("Trusted local design", type=["ork"])
try:
    with st.spinner("Loading OpenRocket and motor database…"):
        source = file.getvalue() if file else engine.example()
        doc, warnings = engine.load(source)
except Exception as exc:
    st.error(f"Could not load design. {exc}")
    st.stop()
if not file:
    st.sidebar.caption("Using OpenRocket’s bundled example.")

for warning in warnings:
    st.warning(warning)
sims = list(doc.getSimulations())
if not sims:
    st.error("Save a simulation in OpenRocket first.")
    st.stop()
idx = st.sidebar.selectbox("Simulation", range(len(sims)), format_func=lambda i: str(sims[i].getName()))
sim = sims[idx]
opts = sim.getOptions()
if str(opts.getWindModelType()) != "AVERAGE":
    st.error("Select a simulation with the average wind model.")
    st.stop()
base = float(opts.getWindSpeedAverage())
chutes = engine.parachutes(sim)
chute_idx = 0
if len(chutes) > 1:
    chute_idx = st.sidebar.selectbox("Parachute to vary", range(len(chutes)),
        format_func=lambda i: f"{i+1}. {chutes[i].getName()}")
with st.sidebar.container():
    run = st.button("Run simulations", type="primary", width="stretch")
    with st.expander("Design uncertainty"):
        st.caption(f"Structure · {u.mass.format(engine.structure_mass(sim))} excluding motors. Independent uniform ranges.")
        mass_pct = st.number_input("Structure mass ± (%)", 0., 90., 0., help="Scale component masses together. Motors stay unchanged.")
        cd_pct = 0.
        if chutes:
            chute = chutes[chute_idx]
            st.caption(f"{chute.getName()} · {u.diameter.format(chute.getDiameter())} · Cd {chute.getCD():.3f}")
            cd_pct = st.number_input("Parachute drag coefficient ± (%)", 0., 90., 0.,
                help="Sample a fixed drag coefficient per trial. Zero preserves the file model.")
    with st.expander("Wind sampling"):
        st.caption(f"Uniform around the file average of {u.wind.format(base)}, clipped at zero.")
        spread = input_si("Wind variation ±", u.wind, 1.)
    count = st.number_input("Trials", 1, 10000, 50)
    seed = st.number_input("Sampling seed", 0, value=42)
    st.subheader("Recovery limits")
    st.caption("Illustrative defaults. Adjust for your analysis.")
    radius = input_si("Recovery radius", u.length, 25., minimum=1.)
    limit = input_si("Max impact speed", u.speed, 6.)

settings = (hashlib.sha256(source).digest(), idx, chute_idx, mass_pct, cd_pct,
            spread, count, seed, radius, limit)
if run:
    progress = st.progress(0)
    profiles = Envelopes()
    rows = []
    try:
        trial_doc, _ = engine.load(source)
        for row in engine.flights(trial_doc.getSimulation(idx), count, max(0., base-spread),
                                  base+spread, seed, mass_pct, cd_pct, chute_idx, profiles):
            rows.append(row)
            progress.progress(len(rows)/count)
    except Exception as exc:
        st.error(f"Batch stopped after {len(rows)} completed trials. {exc}")
        st.stop()
    progress.empty()
    st.session_state.batch = settings, rows, profiles
if "batch" not in st.session_state or st.session_state.batch[0] != settings:
    dashboard.preview(str(doc.getRocket().getName()), str(sim.getName()),
                      engine.structure_mass(sim), base, chutes[chute_idx] if chutes else None, u)
    comparison.render(units=u)
    st.stop()
_, rows, profiles = st.session_state.batch
df = pd.DataFrame(rows)
outside = df.drift > radius
fast = df.speed > limit
passed = ~(outside | fast)
df["status"] = passed.map({True:"Within both limits", False:"Limit exceeded"})
df["reason"] = failures.classify(outside, fast)
series = failures.convergence(passed)
summary = {
    **comparison.summarize(df, radius, limit),
    "Design": str(doc.getRocket().getName()),
    "File": file.name if file else "Bundled example",
    "Simulation": str(sim.getName()),
    "Parachute": str(chutes[chute_idx].getName()) if chutes else "None",
    "Min wind (m/s)": max(0., base-spread),
    "Max wind (m/s)": base+spread,
    "Mass ± (%)": mass_pct,
    "Cd ± (%)": cd_pct,
    "Seed": seed,
}
heading, export = st.columns([3, 1.25], vertical_alignment="center")
heading.subheader(summary["Design"], anchor=False)
heading.caption(f'{summary["Simulation"]}   /   {count:,} trials   /   Seed {seed}')
a,b,c = st.columns(3)
a.metric("Within both limits", f"{passed.mean():.1%}")
a.caption(f"95% sampling interval {series[2][-1]:.1%} to {series[3][-1]:.1%}")
b.metric("Outside radius", f"{outside.sum()} / {count}")
c.metric("Above speed limit", f"{fast.sum()} / {count}")
b.caption(f"Recovery radius · {u.length.format(radius)}")
c.caption(f"Impact limit · {u.speed.format(limit)}")
st.caption("Failure counts can overlap. Warnings are reported separately.")
if df.warnings.any():
    st.warning("Review OpenRocket warnings in the trial table.")
display = u.trials(df)
labels = u.labels()
fig = px.scatter(display, x=labels["x"], y=labels["y"], color="status",
                 hover_data=["trial", labels["wind"], labels["structure_kg"], "parachute_cd",
                             labels["speed"], labels["drift"]],
                 color_discrete_map={"Within both limits":"#109982","Limit exceeded":"#e05c40"})
fig.add_shape(type="circle", x0=-u.length(radius), y0=-u.length(radius), x1=u.length(radius), y1=u.length(radius),
              line=dict(color="#8192a5", dash="dot"))
fig.add_scatter(x=[0], y=[0], mode="markers", marker=dict(symbol="cross",size=12), name="Launch")
fig.update_yaxes(scaleanchor="x", scaleratio=1, title=labels["y"])
fig.update_xaxes(title=labels["x"])
fig.update_layout(height=430, margin=dict(t=15,b=25,l=15,r=15),
                  legend=dict(orientation="h", y=-0.19), plot_bgcolor="#f2f7fa")
pdf = report.build_pdf(df, summary, mass_g=engine.structure_mass(sim)*1000,
                       diameter_cm=chutes[chute_idx].getDiameter()*100 if chutes else None,
                       cd=chutes[chute_idx].getCD() if chutes else None,
                       import_warnings=len(warnings), units=u)
export.download_button("Download PDF report", pdf, "recovery-report.pdf", "application/pdf",
                   on_click="ignore")

landing, breakdown, curves, sensitivity_tab, compare, trials = st.tabs(
    ["Landing map", "Failure analysis", "Flight envelopes", "Sensitivity", "Compare designs", "Trials"])
with breakdown:
    failures.render(df, radius, limit, series, u)
with landing:
    geography.render(df, radius, opts.getLaunchLatitude(), opts.getLaunchLongitude(),
                     f"{settings[0].hex()}-{idx}", u)
    theme.plot(fig)
with sensitivity_tab:
    st.subheader("Which inputs track recovery outcomes?")
    st.write("Inputs are ranked by the strength of their Spearman correlation. Positive values mean higher inputs tend to accompany higher outcomes. Negative values mean the opposite.")
    fixed = [name for key, name in sensitivity.INPUTS.items() if df[key].nunique() < 2]
    if fixed:
        st.caption("Fixed or unavailable inputs omitted · " + ", ".join(fixed))
    if count < 3:
        st.info("Run at least three trials to calculate correlations.")
    elif len(fixed) == len(sensitivity.INPUTS):
        st.info("Increase at least one variation setting and run again.")
    else:
        for col, (key, label) in zip(st.columns(2), [("drift", "Landing drift"), ("speed", "Impact speed")]):
            col.markdown(f"**{label}**")
            scores = sensitivity.rankings(df, key)
            if scores.empty:
                col.info("This outcome did not vary.")
            else:
                theme.plot(sensitivity.chart(scores), target=col, key=f"sensitivity_{key}")
    st.caption(f"Based on {count:,} trials and your chosen ranges. Small batches can give unstable rankings. Correlation can miss curved relationships and does not establish causation.")
with curves:
    st.caption("Shading spans the 5th to 95th percentiles at each time. Landed flights drop out. Hover to see the sample count. Positive vertical values point upward.")
    for i, label in enumerate(u.channels()):
        st.subheader(label)
        try:
            theme.plot(profiles.chart(i, u))
        except ValueError as exc:
            st.warning(str(exc))
with trials:
    st.caption("The seed repeats sampled inputs. Flight outputs may vary.")
    st.download_button("Export trials", display.to_csv(index=False), "recovery.csv", "text/csv", on_click="ignore")
    st.dataframe(display)

with compare:
    comparison.render(summary, units=u)
