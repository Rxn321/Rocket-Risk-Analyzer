"""Presentation shared by the design preview and the results page."""
from html import escape
from base64 import b64encode
import streamlit as st

ILLUSTRATION = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 160">
<defs><pattern id="grid" width="18" height="18" patternUnits="userSpaceOnUse">
<path d="M0 18V0H18" fill="none" stroke="#888888" opacity=".22"/></pattern>
<linearGradient id="fade"><stop stop-color="#343436"/><stop offset="1" stop-color="#343436" stop-opacity="0"/></linearGradient></defs>
<path fill="url(#grid)" d="M0 0H340V160H0z"/>
<g stroke="#616163" fill="none"><circle cx="205" cy="76" r="63"/>
<circle cx="205" cy="76" r="86" stroke-dasharray="3 6"/>
<path d="M205 0V160M102 76H324" stroke-dasharray="4 5"/></g>
<path fill="url(#fade)" d="M0 0H110V160H0z"/>
<g transform="translate(204,76) rotate(-28)" stroke-linejoin="round">
<path d="M-77 -6L-111 -6M-77 6L-134 6M-75 0L-159 0" stroke="#ffb36c" stroke-width="2"/>
<path d="M-69 -7H-57V7H-69Z" fill="#a7a3a0"/>
<path d="M-28 -9L-53 -28H-68L-60 -8V8L-68 28H-53L-28 9Z" fill="#e39b60"/>
<path d="M-60 -10H47Q70 -10 97 0Q70 10 47 10H-60Z" fill="#faf8f5"/>
<path d="M-60 2H89L47 10H-60Z" fill="#d5d2ce"/>
<path d="M40 -10H47Q70 -10 97 0Q70 10 47 10H40Z" fill="#ffab65"/>
<path d="M23 -10V10M-46 -10V10" stroke="#575557" stroke-width="5"/>
<path d="M-67 0H-25" stroke="#777477" stroke-width="4"/></g></svg>"""


def header():
    illustration = ILLUSTRATION
    if not st.session_state.get("dark_mode", True):
        for original, light in {
            "#343436": "#eff1f4", "#616163": "#cad2df", "#888888": "#aab6ca",
            "#ffb36c": "#989fff", "#e39b60": "#818df4", "#ffab65": "#54a3ff",
            "#faf8f5": "#ffffff", "#d5d2ce": "#b6c6df",
        }.items():
            illustration = illustration.replace(original, light)
    image = b64encode(illustration.encode()).decode()
    st.html("""<style>
    :root {
        --rr-bg:#f5f8fc;
        --rr-card:#ffffff;
        --rr-edge:#d7dde6;
        --rr-text:#364258;
        --rr-muted:#59687e;
        --rr-accent:#365fc5;
    }
    * {box-sizing:border-box}
    html, body, [data-testid="stAppViewContainer"] {
        background:var(--rr-bg);
        color:var(--rr-text);
    }
    [data-testid="stHeader"] {background:transparent}
    [data-testid="stToolbar"] {right:1rem}
    .stMainBlockContainer {
        max-width:1150px;
        padding:4.5rem 3.5% 3.5rem;
    }
    [data-testid="stSidebar"] {
        background:#f7f9fc;
        border-right:1px solid var(--rr-edge);
        min-width:250px;
        width:250px;
    }
    [data-testid="stSidebar"] > div {padding-top:1.35rem}
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.55rem}
    [data-testid="stSidebar"] [data-testid="stForm"] {padding:0;border:none}
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {color:var(--rr-text)}
    [data-testid="stSidebar"] h2 {
        font-size:16px;
        letter-spacing:-.2px;
        margin-bottom:.25rem;
    }
    [data-testid="stSidebar"] h3 {font-size:13px}
    [data-testid="stSidebar"] hr {margin:.75rem 0}
    .st-key-banner {
        background:#eff1f4 url(data:image/svg+xml;base64,IMAGE) right 8% center / min(42%,245px) 100% no-repeat;
        border:1px solid var(--rr-edge);
        border-radius:22px;
        padding:20px 26px;
        gap:.15rem;
        box-shadow:0 8px 24px rgba(21,48,61,.06);
    }
    .st-key-banner h1 {
        font-size:clamp(26px,3vw,38px);
        letter-spacing:-1.2px;
        color:var(--rr-text);
        padding:7px 0 3px!important;
        line-height:1.12;
    }
    .st-key-banner p {
        font:700 10px ui-monospace,SFMono-Regular,Consolas,monospace;
        letter-spacing:1.45px;
        color:#575ec0;
        margin:0;
    }
    .st-key-banner [data-testid="stVerticalBlock"] {gap:5px}
    [data-testid="stMetric"] {
        background:var(--rr-card);
        border:1px solid var(--rr-edge);
        border-radius:16px;
        padding:14px 16px;
        box-shadow:0 2px 10px rgba(28,54,67,.035);
    }
    [data-testid="stMetricValue"] {
        font-weight:650;
        letter-spacing:-.8px;
        color:var(--rr-text);
    }
    [data-testid="stMetricLabel"] {color:var(--rr-muted)}
    [data-testid="stTabs"] {margin-top:.5rem}
    [data-testid="stTabs"] [role="tablist"] {
        width:fit-content;
        max-width:100%;
        margin:auto;
        padding:4px;
        gap:2px;
        background:var(--rr-card);
        border:1px solid var(--rr-edge);
        border-radius:32px;
        overflow-x:auto;
    }
    [data-testid="stTabs"] [role="tablist"] > div:empty,
    [data-testid="stTabs"] [role="tablist"] + div:empty {display:none}
    [data-testid="stTab"] {
        padding:0 14px;
        border-radius:24px;
        flex-shrink:0;
    }
    [data-testid="stTab"][aria-selected="true"] {background:var(--rr-bg);color:var(--rr-accent)}
    [data-testid="stPlotlyChart"] {
        border:1px solid var(--rr-edge);
        border-radius:16px;
        overflow:hidden;
        background:var(--rr-card);
    }
    [data-testid="stDataFrame"] {
        border:1px solid var(--rr-edge);
        border-radius:8px;
        overflow:hidden;
    }
    [data-testid="stBaseButton-primary"] {
        background:var(--rr-accent);
        border:1px solid var(--rr-accent);
        border-radius:24px;
        color:white;
    }
    [data-testid="stBaseButton-primary"]:hover {
        background:#284ca6;
        border-color:#284ca6;
        color:white;
    }
    [data-baseweb="input"] > div,
    [data-baseweb="select"] > div,
    [data-testid="stNumberInputContainer"],
    [data-testid="stFileUploaderDropzone"] {
        border-radius:7px!important;
    }
    [data-testid="stAlert"] {border-radius:8px}
    .rr-spec {
        display:grid;
        grid-template-columns:repeat(2,minmax(0,1fr));
        gap:1px;
        background:var(--rr-edge);
        border:1px solid var(--rr-edge);
        border-radius:18px;
        overflow:hidden;
    }
    .rr-cell {
        background:var(--rr-card);
        padding:20px 24px;
        overflow-wrap:anywhere;
    }
    .rr-cell span {
        display:block;
        font-size:12px;
        color:var(--rr-muted);
        margin-bottom:5px;
    }
    .rr-cell b {font:normal 19px Georgia,serif}
    @media(max-width:1000px) {
        .st-key-banner{background-size:min(36%,230px) 100%}
        [data-testid="stSidebar"] {width:240px;min-width:240px}
    }
    @media(max-width:760px) {
        .stMainBlockContainer {padding:4rem 4% 2.5rem}
        .st-key-banner{background-image:none;padding:18px}
        .rr-spec{grid-template-columns:1fr}
    }
    </style>""".replace("IMAGE", image))
    with st.container(key="banner"):
        st.markdown("OPENROCKET 24.12   /   MONTE CARLO")
        st.title("Rocket Risk Analyzer", anchor=False)
    st.sidebar.header("Simulation setup")


def preview(name, simulation, kg, base, chute, u, *, levels=()):
    st.subheader(name, anchor=False)
    specs = [
        ("Simulation", simulation),
        ("Structure without motors", u.mass.format(kg)),
        ("Selected parachute", f"{u.diameter.format(chute.getDiameter())} · Cd {chute.getCD():g}" if chute is not None else "None"),
        ("Wind at launch", f"{u.wind.format(base)} from {levels[0][2]:g}°") if levels
        else ("Mean wind from file", u.wind.format(base)),
    ]
    cells = "".join(f'<div class="rr-cell"><span>{label}</span><b>{escape(str(value))}</b></div>'
                    for label, value in specs)
    st.html(f'<div class="rr-spec">{cells}</div>')
    st.info("Review the recovery limits in the sidebar, then select **Run simulations** to see the landing map, flight envelopes and failure counts.")
