"""Session-only comparisons of completed recovery batches."""
import pandas as pd
import streamlit as st
from .security import spreadsheet_csv
from .wind import describe


def summarize(df, radius, limit):
    outside = df.drift > radius
    fast = df.speed > limit
    failed = outside | fast
    return {
        "Pass rate (%)": 100 * (~failed).mean(),
        "Failed": int(failed.sum()),
        "Trials": len(df),
        "Mean apogee (m)": df.apogee.mean(),
        "Mean impact (m/s)": df.speed.mean(),
        "Mean drift (m)": df.drift.mean(),
        "Outside radius": int(outside.sum()),
        "Above speed": int(fast.sum()),
        "Both": int((outside & fast).sum()),
        "Radius (m)": radius,
        "Limit (m/s)": limit,
    }


def render(current=None, *, units):
    saved = st.session_state.setdefault("comparisons", {})
    if current is None and not saved:
        return
    st.subheader("Design comparison")
    st.caption("Saved summaries last for this browser session. Export the table before refreshing or closing the page.")
    if current is not None:
        with st.form("save_summary", clear_on_submit=True):
            name = st.text_input("Run name", placeholder=current["Simulation"], max_chars=80)
            save = st.form_submit_button("Save for comparison")
        if save:
            name = name.strip() or current["Simulation"]
            if name in saved:
                st.warning("That name is already saved. Choose a different name.")
            else:
                saved[name] = dict(current)
                st.success("Run saved. Change the settings or upload another design to compare.")
    if not saved:
        return
    table = pd.DataFrame.from_dict(saved, orient="index").rename_axis("Run")
    if len(table) > 1:
        if table[["Radius (m)", "Limit (m/s)"]].nunique().max() > 1:
            st.warning("Recovery limits differ. Pass rates use different criteria.")
        inputs = ["Trials", "Seed", "Min wind (m/s)", "Max wind (m/s)", "Mass ± (%)", "Cd ± (%)",
                  "Wind mode", "Wind levels", "Wind ± (%)"]
        if table[inputs].nunique().max() > 1:
            st.info("Trial counts, seeds or sampling ranges differ. Compare the settings before attributing differences to design.")
    table["Wind levels"] = table["Wind levels"].map(lambda levels: describe(levels, units) or "File average")
    table = units.comparisons(table)
    st.dataframe(table.round(3).T.astype(str), width="stretch")
    st.caption("Failure totals count each failed trial once. The two individual checks include overlaps.")
    st.download_button("Export comparison", spreadsheet_csv(table, index=True), "comparison.csv", "text/csv",
                       on_click="ignore")
    with st.expander("Remove a saved run"):
        target = st.selectbox("Saved run", list(saved))
        if st.button("Remove selected run"):
            del saved[target]
            st.rerun()
