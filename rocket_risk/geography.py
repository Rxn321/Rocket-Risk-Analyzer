"""Geographic display of OpenRocket's local east/north offsets."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

EARTH_M = 6371008.8


def project(lat, lon, east, north):
    """Move from a display origin along spherical great-circle bearings."""
    phi = np.radians(lat)
    arc = np.hypot(east, north) / EARTH_M
    bearing = np.arctan2(east, north)
    dest = np.arcsin(np.sin(phi)*np.cos(arc) +
                     np.cos(phi)*np.sin(arc)*np.cos(bearing))
    delta = np.arctan2(np.sin(bearing)*np.sin(arc)*np.cos(phi),
                       np.cos(arc)-np.sin(phi)*np.sin(dest))
    return np.degrees(dest), lon + np.degrees(delta)


def chart(df, radius, lat, lon, style, heat):
    y, x = project(lat, lon, df.x.to_numpy(), df.y.to_numpy())
    angles = np.linspace(0, 2*np.pi, 181)
    by, bx = project(lat, lon, radius*np.cos(angles), radius*np.sin(angles))
    fig = go.Figure()
    if heat:
        fig.add_densitymap(lat=y, lon=x, radius=22, colorscale="Turbo",
                           showscale=False, hoverinfo="skip", opacity=0.8)
    else:
        inside = df.drift.to_numpy() <= radius
        for mask, label, color in [(inside, "Inside radius", "#25d9a5"),
                                   (~inside, "Outside radius", "#ff594d")]:
            if not mask.any():
                continue
            fig.add_scattermap(lat=y[mask], lon=x[mask], name=label, mode="markers",
                marker=dict(color=color, size=9, opacity=0.85),
                customdata=df.loc[mask, ["trial", "drift", "speed"]].to_numpy(),
                hovertemplate=("Trial %{customdata[0]:.0f}<br>Drift %{customdata[1]:.1f} m"
                               "<br>Impact %{customdata[2]:.2f} m/s<extra></extra>"))
    fig.add_scattermap(lat=by, lon=bx, name=f"{radius:g} m boundary",
                       mode="lines", line=dict(color="#ffc547", width=3), hoverinfo="skip")
    for size, color in [(17, "#172436"), (10, "#ffffff")]:
        fig.add_scattermap(lat=[lat], lon=[lon], name="Launch", mode="markers",
                           marker=dict(size=size, color=color), showlegend=size == 10,
                           hovertemplate="Launch<extra></extra>")
    extent = max(radius, df.drift.max(), 1)
    zoom = np.log2(2*np.pi*EARTH_M*np.cos(np.radians(lat))*170/(512*extent))
    fig.update_layout(map=dict(style=style, center=dict(lat=lat, lon=lon),
                               zoom=float(np.clip(zoom, 0, 18))),
                      height=535, margin=dict(l=0,r=0,t=0,b=0),
                      legend=dict(orientation="h", y=-0.04))
    return fig


@st.fragment
def render(df, radius, lat, lon, key):
    st.caption("Online maps request tiles from external providers, revealing the displayed area. The local scatter plot works offline.")
    if not st.toggle("Show geographic map", key=f"map-{key}"):
        return
    st.caption("Verify the file coordinates before relying on the overlay. Moving the map origin only repositions the plotted results.")
    left, right = st.columns(2)
    lat = left.number_input("Launch latitude (°)", -85., 85., float(np.clip(lat,-85,85)),
                            format="%.6f", step=.001, key=f"lat-{key}")
    lon = right.number_input("Launch longitude (°)", -180., 180., float(lon),
                             format="%.6f", step=.001, key=f"lon-{key}")
    base = left.selectbox("Basemap", ["Satellite", "Streets"])
    layer = right.selectbox("Landing layer", ["Points", "Heatmap"])
    heat = layer == "Heatmap"
    style = "satellite" if base == "Satellite" else "carto-positron"
    st.plotly_chart(chart(df, radius, lat, lon, style, heat), key="landing-geographic")
    st.caption("Warmer colors show denser clusters at this zoom." if heat else
               "Point colors show radius containment only. Hover for impact speed and drift.")
