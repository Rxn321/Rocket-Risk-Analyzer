"""Results shared by the desktop app and hosted example."""
import pandas as pd
import plotly.express as px
import streamlit as st

from . import comparison, failures, geography, insights, report, sensitivity, theme, wind
from .security import spreadsheet_csv


def render(rows, profiles, u, *, radius, limit, seed, mode, levels, wind_pct, base,
           spread, mass_pct, cd_pct, metadata, report_options, latitude, longitude, map_key):
    count = len(rows)
    df = pd.DataFrame(rows)
    outside = df.drift > radius
    fast = df.speed > limit
    passed = ~(outside | fast)
    df["status"] = passed.map({True:"Within both limits", False:"Limit exceeded"})
    df["reason"] = failures.classify(outside, fast)
    series = failures.convergence(passed)
    summary = {
        **comparison.summarize(df, radius, limit),
        **metadata,
        "Wind mode": mode,
        "Wind levels": levels,
        "Wind ± (%)": wind_pct if levels else None,
        "Min wind (m/s)": max(0., base-spread),
        "Max wind (m/s)": base+spread,
        "Mass ± (%)": mass_pct,
        "Cd ± (%)": cd_pct,
        "Seed": seed,
    }
    heading, export = st.columns([3, 1.25], vertical_alignment="center")
    heading.subheader(summary["Design"], anchor=False)
    heading.caption(f'{summary["Simulation"]}   /   {count:,} trials   /   Seed {seed}')
    if levels:
        st.caption(f"{mode} · {wind.describe(levels, u)} · ±{wind_pct:g}% per trial. Wind values in results refer to launch height.")
    a,b,c = st.columns(3)
    a.metric("Within both limits", f"{passed.mean():.1%}")
    a.caption(f"95% sampling interval {series[2][-1]:.1%} to {series[3][-1]:.1%}")
    b.metric("Outside radius", f"{outside.sum()} / {count}")
    c.metric("Above speed limit", f"{fast.sum()} / {count}")
    b.caption(f"Recovery radius · {u.length.format(radius)}")
    c.caption(f"Impact limit · {u.speed.format(limit)}")
    st.caption("Failure counts can overlap. Warnings are reported separately.")
    insights.render(df)
    if df.warnings.any() and summary["Failed"] * 2 <= count:
        st.warning("Review OpenRocket warnings in the trial table.")
    display = u.trials(df)
    if levels:
        display["Wind mode"] = mode
        display["Wind levels (before scaling)"] = wind.describe(levels, u)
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
    pdf = report.build_pdf(df, summary, units=u, **report_options)
    export.download_button("Download PDF report", pdf, "recovery-report.pdf", "application/pdf",
                       on_click="ignore")

    landing, breakdown, curves, sensitivity_tab, compare, trials = st.tabs(
        ["Landing map", "Failure analysis", "Flight envelopes", "Sensitivity", "Compare designs", "Trials"])
    with breakdown:
        failures.render(df, radius, limit, series, u)
    with landing:
        geography.render(df, radius, latitude, longitude,
                         map_key, u)
        theme.plot(fig)
    with sensitivity_tab:
        st.subheader("Which inputs track recovery outcomes?")
        st.write("Inputs are ranked by the strength of their Spearman correlation. Positive values mean higher inputs tend to accompany higher outcomes. Negative values mean the opposite.")
        inputs = sensitivity.inputs(df)
        fixed = [name for key, name in inputs.items() if df[key].nunique() < 2]
        if fixed:
            st.caption("Fixed or unavailable inputs omitted · " + ", ".join(fixed))
        if count < 3:
            st.info("Run at least three trials to calculate correlations.")
        elif len(fixed) == len(inputs):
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
        st.download_button("Export trials", spreadsheet_csv(display), "recovery.csv", "text/csv", on_click="ignore")
        st.dataframe(display)

    with compare:
        comparison.render(summary, units=u)
