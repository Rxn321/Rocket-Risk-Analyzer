"""Presentation shared by the design preview and the results page."""
from html import escape
from base64 import b64encode
import streamlit as st

ILLUSTRATION = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 160">
<defs><pattern id="grid" width="18" height="18" patternUnits="userSpaceOnUse">
<path d="M0 18V0H18" fill="none" stroke="#76bdc3" opacity=".22"/></pattern>
<linearGradient id="fade"><stop stop-color="#102d44"/><stop offset="1" stop-color="#102d44" stop-opacity="0"/></linearGradient></defs>
<path fill="url(#grid)" d="M0 0H340V160H0z"/>
<g stroke="#58909f" fill="none"><circle cx="205" cy="76" r="63"/>
<circle cx="205" cy="76" r="86" stroke-dasharray="3 6"/>
<path d="M205 0V160M102 76H324" stroke-dasharray="4 5"/></g>
<path fill="url(#fade)" d="M0 0H110V160H0z"/>
<g transform="translate(204,76) rotate(-28)" stroke-linejoin="round">
<path d="M-77 -6L-111 -6M-77 6L-134 6M-75 0L-159 0" stroke="#5fdfc4" stroke-width="2"/>
<path d="M-69 -7H-57V7H-69Z" fill="#95b9cc"/>
<path d="M-28 -9L-53 -28H-68L-60 -8V8L-68 28H-53L-28 9Z" fill="#48cfb8"/>
<path d="M-60 -10H47Q70 -10 97 0Q70 10 47 10H-60Z" fill="#e4f2fa"/>
<path d="M-60 2H89L47 10H-60Z" fill="#b5d1df"/>
<path d="M40 -10H47Q70 -10 97 0Q70 10 47 10H40Z" fill="#ffab65"/>
<path d="M23 -10V10M-46 -10V10" stroke="#185066" stroke-width="5"/>
<path d="M-67 0H-25" stroke="#257d82" stroke-width="4"/></g></svg>"""


def header():
    image = b64encode(ILLUSTRATION.encode()).decode()
    st.html("""<style>
    .stMainBlockContainer {padding: 3.7rem 3.5% 3rem;max-width:1440px}
    .st-key-banner {background:#102d44 url(data:image/svg+xml;base64,IMAGE) right center / auto 100% no-repeat;
        border-radius:18px;padding:22px 28px;gap:0.2rem}
    .st-key-banner h1 {font-size:clamp(24px,3vw,40px);letter-spacing:-1.4px;color:white;padding:12px 0 4px!important;line-height:1.18}
    .st-key-banner p {font:600 11px monospace;letter-spacing:1.7px;color:#82e2ce;margin:0;line-height:1.4}
    .st-key-banner [data-testid="stVerticalBlock"] {gap:7px}
    [data-testid="stMetric"] {background:white;border:1px solid #dbe5ea;border-radius:14px;padding:15px 18px}
    [data-testid="stMetricValue"] {font-weight:650;letter-spacing:-1px;color:#123c53}
    [data-testid="stSidebar"] [data-testid="stForm"] {padding:0;border:none}
    [data-testid="stSidebar"] h2 {font-size:20px;letter-spacing:-.4px}
    [data-testid="stSidebar"] h3 {font-size:16px}
    [data-testid="stPlotlyChart"] {border-radius:14px;overflow:hidden;background:white}
    .rr-spec {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
    .rr-cell {background:white;padding:19px 22px;border:1px solid #dbe5ea;border-radius:14px;overflow-wrap:anywhere}
    .rr-cell span {display:block;font-size:13px;color:#496476;margin-bottom:6px}
    .rr-cell b {font-size:20px;font-weight:600}
    @media(max-width:1000px){.st-key-banner{background-size:190px auto}}
    @media(max-width:760px){.st-key-banner{background-image:none;padding:18px}.rr-spec{grid-template-columns:1fr}}
    </style>""".replace("IMAGE", image))
    with st.container(key="banner"):
        st.markdown("OPENROCKET 24.12   /   MONTE CARLO")
        st.title("Rocket Risk Analyzer", anchor=False)
    st.sidebar.header("Simulation setup")


def preview(name, simulation, kg, base, chute, u):
    st.subheader(name, anchor=False)
    specs = [
        ("Simulation", simulation),
        ("Structure without motors", u.mass.format(kg)),
        ("Selected parachute", f"{u.diameter.format(chute.getDiameter())} · Cd {chute.getCD():g}" if chute is not None else "None"),
        ("Mean wind from file", u.wind.format(base)),
    ]
    cells = "".join(f'<div class="rr-cell"><span>{label}</span><b>{escape(str(value))}</b></div>'
                    for label, value in specs)
    st.html(f'<div class="rr-spec">{cells}</div>')
    st.info("Review the recovery limits in the sidebar, then select **Run simulations** to see the landing map, flight envelopes and failure counts.")
