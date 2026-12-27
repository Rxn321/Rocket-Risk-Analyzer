"""Advisory summaries of completed batches. Each trial contributes once."""
from dataclasses import dataclass

import streamlit as st

from . import failures, sensitivity


@dataclass(frozen=True)
class Insights:
    counts: tuple[int, int, int]
    severity: str
    focus: str
    suggestions: tuple[str, ...]


def analyze(df):
    totals = df.reason.value_counts()
    counts = tuple(int(totals.get(reason, 0)) for reason in failures.REASONS)
    drift, speed, both = counts
    failed, n = sum(counts), len(df)
    if failed * 5 >= n * 4:
        severity = "Major review recommended"
    elif failed * 2 > n:
        severity = "Improvements recommended"
    elif failed * 10 > n:
        severity = "Review recommended"
    else:
        severity = "Low simulated failure rate"

    if failed * 2 <= n:
        return Insights(counts, severity, "", ())

    if drift > max(speed, both):
        focus = "Landing drift"
        outcomes = ("drift",)
        tips = ["Check the wind profile against your expected conditions. Use the flight "
                "envelopes to review time aloft and the landing map to check the drift pattern."]
    elif speed > max(drift, both):
        focus = "Impact speed"
        outcomes = ("speed",)
        tips = ["Check the structural mass, selected parachute, drag coefficient and deployment "
                "settings against your design in OpenRocket."]
    else:
        focus = "Drift and impact speed"
        outcomes = ("drift", "speed")
        tips = ["Inspect individual failures in **Failure analysis**. Compare recovery configurations "
                "against both limits so a lower impact speed doesn’t conceal an increase in drift."]

    # Suppress weak correlations and very small batches. These cutoffs are display heuristics.
    if n < 10:
        tips.append("Run more trials before drawing conclusions from this small batch.")
    else:
        for outcome in outcomes:
            scores = sensitivity.rankings(df, outcome)
            if scores.empty or abs(scores.iloc[0]) < .5:
                continue
            name, score = scores.index[0], scores.iloc[0]
            label = "drift" if outcome == "drift" else "impact speed"
            tips.append(f"Review the range for **{name}**. It had the strongest measured association "
                        f"with {label} in this batch (Spearman ρ = {score:+.2f}).")
    flagged = int(df.warnings.astype(bool).sum())
    if flagged:
        tips.insert(0, f"Review OpenRocket warnings in **Trials** before comparing changes "
                       f"({flagged} of {n} trials flagged).")
    tips.append("Save this run in **Compare designs**, change one setting and rerun with the same "
                "recovery limits, trial count and seed.")
    return Insights(counts, severity, focus, tuple(tips))


def render(df):
    result = analyze(df)
    failed, n = sum(result.counts), len(df)
    title = f"Recovery insights · {failed/n:.2%} failed · {result.severity}"
    with st.expander(title, expanded=bool(result.suggestions)):
        drift, speed, both = result.counts
        st.caption(f"{failed} of {n} failed · {drift} radius only · {speed} speed only · {both} both limits")
        if result.suggestions:
            st.markdown(f"**What to review first — {result.focus}**")
            st.markdown("\n".join(f"- {tip}" for tip in result.suggestions))
            st.caption("Correlations depend on the sampled ranges and do not establish cause. "
                       "These suggestions cannot establish flight safety.")
        else:
            st.caption("Suggestions appear when more than half the trials exceed a limit.")
