"""Per-session colors for Streamlit controls and Plotly charts."""
import streamlit as st

DARK = """<style>
:root {--rr-bg:#0b1724;--rr-card:#132538;--rr-edge:#2e465d;--rr-text:#edf5fb;--rr-muted:#adc2d3}
.stApp, [data-testid="stHeader"], [data-testid="stMain"] {
  background:var(--rr-bg); color:var(--rr-text)}
[data-testid="stSidebar"], [data-testid="stMetric"], .rr-cell, [data-testid="stPlotlyChart"] {
  background:var(--rr-card)!important;border-color:var(--rr-edge)!important;color:var(--rr-text)}
.stApp :is(h1,h2,h3,h4,h5,h6,label,p,summary,[data-testid="stMetricValue"],[data-testid="stText"]) {
  color:var(--rr-text)}
.stApp .st-key-banner p {color:#82e2ce}
.stApp :is([data-testid="stCaptionContainer"] p,.rr-cell span,small) {color:var(--rr-muted)}
.stApp :is([data-testid="stMetricValue"],[aria-selected="true"] p,a) {color:#6be0ce}
.stApp :is([data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div,
 [data-testid="stNumberInputContainer"],[data-testid="stFileUploaderDropzone"],details,
 [data-testid="stBaseButton-secondary"],[data-testid="stNumberInputStepUp"],
 [data-testid="stNumberInputStepDown"],[data-testid="stAlertContainer"]),
[data-baseweb="popover"] :is(ul,li,div) {
  background:var(--rr-card)!important;border-color:var(--rr-edge)!important;color:var(--rr-text)!important}
.stApp :is([data-baseweb="select"] *,input,button svg,summary svg,[data-testid="stIconMaterial"]) {
  color:var(--rr-text)!important;-webkit-text-fill-color:var(--rr-text)}
.stApp input::placeholder {color:var(--rr-muted);-webkit-text-fill-color:var(--rr-muted)}
.stApp :is(details summary:hover,[data-testid="stBaseButton-secondary"]:hover),
[data-baseweb="popover"] li:hover {background:#254259!important}
.stApp [data-testid="stAlertContainer"] {border-left:3px solid #4bd4bf!important}
.stApp [data-testid="stDataFrame"] canvas {filter:invert(.91) hue-rotate(180deg)}
.stApp [data-testid="stSidebar"] {border-right:1px solid var(--rr-edge)}
.stApp .st-key-banner {border:1px solid var(--rr-edge)}

[data-testid="stSelectbox"] div:has(> input), [role="listbox"], [role="option"] {
  color:var(--rr-text)!important;background-color:var(--rr-card)!important;border-color:var(--rr-edge)!important}
[role="option"]:hover, [role="option"][aria-selected="true"] {background-color:#254259!important}
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] *,
.stApp [data-testid="stFileUploaderDropzone"] small, .stApp [data-testid="stFileUploaderDropzoneInstructions"] * {
  opacity:1!important;color:var(--rr-muted)!important}
.stApp [data-testid="stCaptionContainer"] a {color:#6be0ce!important}
</style>"""


def configure():
    if st.sidebar.toggle("Dark mode", key="dark_mode"):
        st.html(DARK)


def plot(fig, *, target=st, **options):
    if st.session_state.get("dark_mode", False):
        fig.update_layout(template="plotly_dark", paper_bgcolor="#132538",
                          plot_bgcolor="#102031", font_color="#e3eff7",
                          legend_font_color="#e3eff7")
        fig.update_xaxes(gridcolor="#2e465d")
        fig.update_yaxes(gridcolor="#2e465d")
        options["theme"] = None
    target.plotly_chart(fig, **options)
