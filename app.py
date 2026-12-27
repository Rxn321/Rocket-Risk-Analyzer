import hashlib
from math import degrees

import streamlit as st

from rocket_risk import theme, dashboard, comparison, engine, results, wind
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
scope = (hashlib.sha256(source).digest(), idx)
direction = round(degrees(opts.getWindDirection()) % 360, 3)
levels = ()
wind_pct = 0.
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
        mode = st.selectbox("Wind mode", ["Simple", "Manual", "Altitude profile"])
        if mode != "Altitude profile":
            st.session_state.wind_editor_units = None
        if mode == "Simple":
            st.caption(f"Uniform around the file average of {u.wind.format(base)}, clipped at zero.")
            spread = input_si("Wind variation ±", u.wind, 1.)
        else:
            st.caption("Wind from 0° N, 90° E, 180° S or 270° W. No added turbulence.")
            if mode == "Manual":
                speed = input_si("Wind speed", u.wind, base)
                bearing = st.number_input("Wind from (°)", 0., 360., direction, step=1.)
                levels = ((0., speed, bearing),)
            wind_pct = st.number_input("Wind speed ± (%)", 0., 100., 0., step=1.)
            st.caption("Zero keeps winds fixed. Each trial scales all speeds by the same random percentage.")
    count = st.number_input("Trials", 1, engine.MAX_TRIALS, 50)
    seed = st.number_input("Sampling seed", 0, value=42)
    st.subheader("Recovery limits")
    st.caption("Illustrative defaults. Adjust for your analysis.")
    radius = input_si("Recovery radius", u.length, 25., minimum=1.)
    limit = input_si("Max impact speed", u.speed, 6.)

if mode == "Altitude profile":
    try:
        levels = wind.editor(u, base, direction, scope)
    except ValueError as exc:
        st.warning(str(exc))
        st.stop()
if levels:
    base = levels[0][1]
    spread = base * wind_pct / 100
    if wind_pct and not any(speed for _, speed, _ in levels):
        st.info("All wind speeds are zero. Percentage variation will keep them at zero.")
        wind_pct = 0.
settings = (scope, mode, levels, wind_pct, chute_idx, mass_pct, cd_pct,
            spread, count, seed, radius, limit)
if run:
    progress = st.progress(0)
    profiles = Envelopes()
    rows = []
    try:
        trial_doc, _ = engine.load(source)
        for row in engine.flights(trial_doc.getSimulation(idx), count, max(0., base-spread),
                                  base+spread, seed, mass_pct, cd_pct, chute_idx, profiles,
                                  levels=levels, wind_pct=wind_pct):
            rows.append(row)
            progress.progress(len(rows)/count)
    except Exception as exc:
        st.error(f"Batch stopped after {len(rows)} completed trials. {exc}")
        st.stop()
    progress.empty()
    st.session_state.batch = settings, rows, profiles
if "batch" not in st.session_state or st.session_state.batch[0] != settings:
    dashboard.preview(str(doc.getRocket().getName()), str(sim.getName()),
                      engine.structure_mass(sim), base, chutes[chute_idx] if chutes else None, u,
                      levels=levels)
    comparison.render(units=u)
    st.stop()
_, rows, profiles = st.session_state.batch
chute = chutes[chute_idx] if chutes else None
results.render(rows, profiles, u, radius=radius, limit=limit, seed=seed, mode=mode,
               levels=levels, wind_pct=wind_pct, base=base, spread=spread, mass_pct=mass_pct,
               cd_pct=cd_pct, latitude=opts.getLaunchLatitude(), longitude=opts.getLaunchLongitude(),
               map_key=f"{scope[0].hex()}-{idx}",
               metadata={"Design": str(doc.getRocket().getName()),
                         "File": file.name if file else "Bundled example",
                         "Simulation": str(sim.getName()),
                         "Parachute": str(chute.getName()) if chute else "None"},
               report_options=dict(mass_g=engine.structure_mass(sim)*1000,
                                   diameter_cm=chute.getDiameter()*100 if chute else None,
                                   cd=chute.getCD() if chute else None, import_warnings=len(warnings)))
