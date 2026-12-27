from collections import Counter

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from . import theme

REASONS = ["Outside radius only", "Above speed only", "Both limits"]


def classify(outside, fast):
    return np.select([outside & fast, outside, fast],
                     [REASONS[2], REASONS[0], REASONS[1]], default="Passed")


def convergence(passed):
    n = np.arange(1, len(passed) + 1)
    rate = np.cumsum(np.asarray(passed, dtype=float)) / n
    z = 1.95996398454
    center = (rate + z*z/(2*n)) / (1 + z*z/n)
    half = z * np.sqrt(rate*(1-rate)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return n, rate, np.maximum(0, center-half), np.minimum(1, center+half)


def warning_counts(messages):
    counts = Counter()
    for line in messages:
        counts.update({w.strip() for w in line.split(" | ") if w.strip()})
    return counts


@st.fragment
def inspect_trial(failed, radius, limit, u):
    trial = st.selectbox("Inspect a failed trial", failed.trial.tolist(),
                         format_func=lambda i: f"Trial #{i}")
    row = failed.loc[failed.trial == trial].iloc[0]
    st.write(f"**{row.reason}**")
    st.write(f"Drift {u.length.format(row.drift)} (limit {u.length.format(radius)}) · "
             f"Impact speed {u.speed.format(row.speed)} (limit {u.speed.format(limit)})")
    cd = "unavailable" if row.parachute_cd is None else f"{row.parachute_cd:.3f}"
    st.caption(f"Wind {u.wind.format(row.wind)} · Structure {u.mass.format(row.structure_kg)} · "
               f"Parachute Cd {cd} · Apogee {u.length.format(row.apogee)}")
    if row.warnings:
        st.text(row.warnings)


def render(df, radius, limit, series, u):
    failed = df[df.reason != "Passed"]
    st.subheader(f"{len(failed):,} of {len(df):,} trials exceeded a recovery limit")
    if not failed.empty:
        counts = failed.reason.value_counts().reindex(REASONS, fill_value=0)
        left, right = st.columns(2)
        chart = go.Figure(go.Bar(y=REASONS, x=counts.values, orientation="h",
                          marker_color=["#c17332", "#df8650", "#b94036"],
                          text=counts.values, textposition="outside", cliponaxis=False))
        chart.update_layout(height=220, margin=dict(t=12,b=18,r=35),
                            xaxis_title="Trials", yaxis_autorange="reversed")
        theme.plot(chart, target=left)
        with right:
            inspect_trial(failed, radius, limit, u)
    st.subheader("OpenRocket warnings")
    warnings = warning_counts(df.warnings)
    if warnings:
        for warning, count in warnings.most_common():
            st.text(f"{count} / {len(df)} trials  ·  {warning}")
    else:
        st.caption("No simulation warnings recorded.")
    st.subheader("Pass rate as trials accumulate")
    n, rate, low, high = series
    chart = go.Figure()
    chart.add_scatter(x=n, y=low, mode="lines", line_width=0,
                      showlegend=False, hoverinfo="skip")
    chart.add_scatter(x=n, y=high, mode="lines", line_width=0, fill="tonexty",
                      fillcolor="rgba(20,151,143,0.2)", name="95% Wilson interval",
                      hoverinfo="skip")
    chart.add_scatter(x=n, y=rate, name="Running pass rate", line_color="#109982",
                      mode="lines" if len(n)>1 else "markers",
                      customdata=np.column_stack((low, high)),
                      hovertemplate=("%{x} trials · %{y:.1%}<br>95% interval "
                                     "%{customdata[0]:.1%} to %{customdata[1]:.1%}<extra></extra>"))
    chart.update_layout(height=330, xaxis_title="Completed trials",
                        yaxis=dict(tickformat=".0%", range=[0,1]), margin=dict(t=15))
    theme.plot(chart)
    st.caption("Pointwise intervals describe sampling uncertainty assuming independent trials. "
               "They exclude errors in the model and input assumptions.")
