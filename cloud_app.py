"""Streamlit Community Cloud entry point. No upload or arbitrary design execution."""
import subprocess
import time

import numpy as np
import streamlit as st

from rocket_risk import cloud, dashboard, results, theme, wind
from rocket_risk.envelopes import Envelopes
from rocket_risk.units import METRIC, IMPERIAL, input_si

st.set_page_config(page_title="Rocket Risk Analyzer · Demo", layout="wide")
dashboard.header()
theme.configure()
u = IMPERIAL if st.sidebar.toggle("Imperial units", key="imperial") else METRIC
live = st.sidebar.radio("Demo mode", ["Example results", "Live simulation"]) == "Live simulation"
st.sidebar.caption("Bundled rocket only. Use the desktop version for your own designs.")
st.sidebar.link_button("View project on GitHub", "https://github.com/Rxn321/Rocket-Risk-Analyzer/tree/streamlit-demo")
st.caption("OpenRocket example · Recovery estimates only. These simulations cannot establish flight safety.")

if live:
    with st.sidebar:
        mode = st.selectbox("Wind mode", ["Simple", "Manual", "Altitude profile"])
        spread = variation = 0.
        levels = ()
        if mode == "Simple":
            st.caption(f"File average · {u.wind.format(2.)}")
            spread = input_si("Wind variation ±", u.wind, 1.)
        else:
            if mode == "Manual":
                speed = input_si("Wind speed", u.wind, 2.)
                direction = st.number_input("Wind from (°)", 0., 360., 90.)
                levels = ((0., speed, direction),)
            variation = st.number_input("Wind speed ± (%)", 0., 100., 0.)
        with st.expander("Design uncertainty"):
            mass = st.number_input("Structure mass ± (%)", 0., 50., 5.)
            drag = st.number_input("Parachute drag coefficient ± (%)", 0., 50., 10.)
        count = st.number_input("Trials", 1, 50, 25)
        seed = st.number_input("Sampling seed", 0, value=42)
        run = st.button("Run simulations", type="primary", width="stretch")
    if mode == "Altitude profile":
        try:
            levels = wind.editor(u, 2., 90., "example")
        except ValueError as exc:
            st.warning(str(exc))
            st.stop()
    else:
        st.session_state.wind_editor_units = None
    if spread > 30 or any(h > 10000 or s > 30 for h, s, _ in levels):
        st.warning("The demo supports heights up to 10 km and wind inputs up to 30 m/s.")
        st.stop()
    config = dict(count=count, seed=seed, mass=mass, drag=drag, levels=levels,
                  variation=variation, spread=spread)
    if run:
        if time.monotonic() < st.session_state.get("next_run", 0):
            st.info("Please wait a few seconds before starting another batch.")
            st.stop()
        st.session_state.next_run = time.monotonic() + 15
        try:
            with st.spinner("Running OpenRocket. The first run downloads the verified engine…"):
                batch = cloud.simulate(config)
        except (OSError, ValueError, subprocess.SubprocessError):
            st.warning("Live simulation unavailable. Try fewer trials or select Example results.")
            st.stop()
        if batch is None:
            st.info("Another batch is running. Please try again shortly.")
            st.stop()
        st.session_state.live_batch = (config, batch)
    previous, data = st.session_state.get("live_batch", (None, None))
    if previous != config:
        st.info("Choose your settings and select **Run simulations** to simulate OpenRocket’s simple model rocket.")
        st.stop()
else:
    mode = "Simple"
    data = cloud.read_batch(cloud.ROOT / "demo.json.gz")
    st.caption("50 precomputed flights · Adjust recovery limits to recheck these landings or choose Live simulation for new flights.")

with st.sidebar:
    st.subheader("Recovery limits")
    radius = input_si("Recovery radius", u.length, 25., minimum=1.)
    limit = input_si("Max impact speed", u.speed, 6.)
    st.caption("Illustrative limits. Changes reclassify the current batch.")
cfg = data["config"]
levels = tuple(map(tuple, cfg["levels"]))
base = levels[0][1] if levels else data["base"]
profiles = Envelopes()
profiles.samples = [np.asarray(sample, dtype=np.float32) for sample in data["samples"]]
for warning in data["warnings"]:
    st.warning(warning)
results.render(data["rows"], profiles, u, radius=radius, limit=limit, seed=cfg["seed"],
               mode=mode, levels=levels, wind_pct=cfg["variation"], base=base,
               spread=base*cfg["variation"]/100 if levels else cfg["spread"],
               mass_pct=cfg["mass"], cd_pct=cfg["drag"], latitude=data["lat"],
               longitude=data["lon"], map_key="demo",
               metadata={"Design": data["design"], "Simulation": data["simulation"],
                         "File": "Bundled example", "Parachute": data["chute"]},
               report_options=dict(mass_g=data["mass_g"], diameter_cm=data["diameter_cm"],
                                   cd=data["cd"], import_warnings=len(data["warnings"])))
