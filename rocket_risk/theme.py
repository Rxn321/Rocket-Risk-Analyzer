"""Per-session colors for Streamlit controls and Plotly charts."""
import streamlit as st

LIGHT = """<style>
[data-testid="stMain"] {background:linear-gradient(#fff,#edf3f8 55%,#e2e9f1)}
.stApp [data-testid="stMain"] :is(h2,h3) {color:#3673ce}
.stApp [data-testid="stTabs"] [role="tablist"] {background:#eff0f2}
.stApp [role="tab"][aria-selected="true"] {background:#e0e4ff}
.stApp [role="tab"][aria-selected="true"] p {color:#484fac}
.stApp [data-testid="stAlertContainer"] {background:#eef1ff;color:#364258;border-left:3px solid #a4abff}
</style>"""

DARK = """<style>
:root, .stApp {--st-primary-color:#b45b21}
:root {--rr-bg:#272729;--rr-card:#38383a;--rr-edge:#504f50;--rr-text:#f6f4f1;--rr-muted:#d4d1cf;--rr-accent:#ffb36c}
.stApp, [data-testid="stHeader"], [data-testid="stMain"] {
  background:var(--rr-bg); color:var(--rr-text)}
[data-testid="stSidebar"], [data-testid="stMetric"], .rr-cell, [data-testid="stPlotlyChart"] {
  background:var(--rr-card)!important;border-color:var(--rr-edge)!important;color:var(--rr-text)}
[data-testid="stSidebar"] {background:#2d2d30!important}
[data-testid="stMain"] {background:linear-gradient(165deg,var(--rr-bg),#403c39)}
.stApp [data-testid="stBaseButton-primary"] {background:#ffb36c;border-color:transparent;color:#272729}
.stApp [data-testid="stBaseButton-primary"]:hover {background:#ffc58f}
.stApp [data-testid="stBaseButton-primary"] p {color:#272729}
.st-key-banner {background-color:#343436!important;border-color:#504f50!important}
.stApp :is(h1,h2,h3,h4,h5,h6,label,p,summary,[data-testid="stMetricValue"],[data-testid="stText"]) {
  color:var(--rr-text)}
.stApp .st-key-banner p {color:#ffb36c}
.stApp :is([data-testid="stCaptionContainer"] p,.rr-cell span,small) {color:var(--rr-muted)}
.stApp :is([aria-selected="true"] p,a) {color:#ffb36c}
.stApp :is([data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div,
 [data-testid="stNumberInputContainer"],[data-testid="stFileUploaderDropzone"],details,
 [data-testid="stNumberInputStepUp"],
 [data-testid="stNumberInputStepDown"],[data-testid="stAlertContainer"]),
[data-baseweb="popover"] :is(ul,li,div) {
  background:var(--rr-card)!important;border-color:var(--rr-edge)!important;color:var(--rr-text)!important}
.stApp :is([data-baseweb="select"] *,[data-testid="stSelectbox"] svg,input,button svg,summary svg,[data-testid="stIconMaterial"]) {
  color:var(--rr-text)!important;-webkit-text-fill-color:var(--rr-text)}
.stApp input::placeholder {color:var(--rr-muted);-webkit-text-fill-color:var(--rr-muted);opacity:1}
/* Streamlit renders links, submit actions and ordinary buttons as distinct controls. */
.stApp :is([data-testid^="stBaseButton-secondary"],[data-testid^="stBaseLinkButton-secondary"],
           [data-testid="stTextInputRootElement"]) {
  background:#414144!important;color:var(--rr-text)!important;border-color:#949499!important}
.stApp [data-testid="stTextInputField"] {background:transparent!important}
.stApp [data-testid="InputInstructions"], .stApp [data-testid="InputInstructions"] * {
  color:var(--rr-muted)!important}
.stApp [data-testid="stSelectbox"] :is(button,[role="button"]) {
  background:transparent!important;color:var(--rr-text)!important}
.stApp :is([data-testid^="stBaseButton-header"],[data-testid="stElementToolbar"]) {
  color:var(--rr-text)!important;background:var(--rr-bg)!important}
.stApp :is([data-testid^="stBaseButton-secondary"],[data-testid^="stBaseLinkButton-secondary"]):hover {
  background:#505054!important;border-color:var(--rr-accent)!important}
.stApp :is(button,a,summary):focus-visible,
.stApp :is([data-testid="stTextInputRootElement"],[data-testid="stNumberInputContainer"]):focus-within {
  outline:2px solid var(--rr-accent)!important;outline-offset:1px}
.stApp details summary:hover,
[data-baseweb="popover"] li:hover {background:#49484a!important}
.stApp [data-testid="stAlertContainer"] {border-left:3px solid #ffb36c!important}
.stApp [data-testid="stDataFrame"] canvas {filter:invert(1) hue-rotate(180deg) brightness(1.25)}
.stApp [data-testid="stDataFrame"] :is(input,textarea) {
  background:var(--rr-card)!important;color:var(--rr-text)!important;caret-color:var(--rr-text)}
.stApp [data-testid="stSidebar"] {border-right:1px solid var(--rr-edge)}
.stApp .st-key-banner {border:1px solid var(--rr-edge)}

[data-testid="stSelectbox"] div:has(> input), [role="listbox"], [role="option"] {
  color:var(--rr-text)!important;background-color:var(--rr-card)!important;border-color:var(--rr-edge)!important}
[role="option"]:hover, [role="option"][aria-selected="true"] {background-color:#49484a!important}
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] *,
.stApp [data-testid="stFileUploaderDropzone"] small, .stApp [data-testid="stFileUploaderDropzoneInstructions"] * {
  opacity:1!important;color:var(--rr-muted)!important}
.stApp [data-testid="stCaptionContainer"] a {color:#ffb36c!important}
</style>"""


def configure():
    if st.sidebar.toggle("Dark mode", value=True, key="dark_mode"):
        st.html(DARK)
    else:
        st.html(LIGHT)


def plot(fig, *, target=st, **options):
    if st.session_state.get("dark_mode", False):
        fig.update_layout(template="plotly_dark", paper_bgcolor="#38383a",
                          modebar=dict(bgcolor="#38383a", color="#dedde1", activecolor="#ffb36c"),
                          hoverlabel=dict(bgcolor="#272729", font_color="#f6f4f1"),
                          plot_bgcolor="#38383a", font_color="#f6f4f1",
                          legend_font_color="#f6f4f1")
        fig.update_xaxes(gridcolor="#504f50")
        fig.update_yaxes(gridcolor="#504f50")
        options["theme"] = None
    target.plotly_chart(fig, **options)
