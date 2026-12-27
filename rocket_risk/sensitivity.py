import plotly.graph_objects as go

INPUTS = {"wind": "Mean wind", "structure_kg": "Structural mass",
          "parachute_cd": "Parachute Cd"}


def inputs(df):
    if "wind_factor" in df:
        return {"wind_factor": "Wind speed scale", **{k: v for k, v in INPUTS.items() if k != "wind"}}
    return INPUTS


def rankings(df, outcome):
    """Spearman correlations with average ranks for tied observations."""
    names = inputs(df)
    ranks = df[[*names, outcome]].rank()
    scores = ranks[list(names)].corrwith(ranks[outcome]).dropna().clip(-1, 1)
    return scores.rename(index=names).sort_values(key=abs)


def chart(scores):
    fig = go.Figure(go.Bar(
        x=scores.values, y=scores.index, orientation="h",
        marker_color=["#109982" if r >= 0 else "#c17332" for r in scores],
        text=[f"{r:+.2f}" for r in scores], textposition="outside",
        cliponaxis=False, hovertemplate="%{y}<br>Spearman ρ %{x:+.3f}<extra></extra>"))
    fig.update_xaxes(range=[-1.25, 1.25], tickvals=[-1, -.5, 0, .5, 1],
                     zeroline=True, zerolinewidth=2, zerolinecolor="#8192a5")
    fig.update_layout(height=230, margin=dict(t=12,b=30,l=10,r=12))
    return fig
