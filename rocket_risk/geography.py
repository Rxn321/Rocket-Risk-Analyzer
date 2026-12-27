"""Geographic display of OpenRocket's local east/north offsets."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .tiles import mosaic
from .units import METRIC
from . import location, theme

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


def chart(df, radius, lat, lon, extent, heat, u=METRIC):
    fig = go.Figure()
    if heat:
        bins = dict(start=-extent, end=extent, size=extent/30)
        fig.add_histogram2d(x=df.x, y=df.y, xbins=bins, ybins=bins,
            zsmooth="best", showscale=False, hoverinfo="skip",
            colorscale=[[0,"rgba(21,140,228,0)"], [.15,"rgba(19,185,232,.55)"],
                        [.55,"#ffc547"], [1,"#ff493d"]], zmin=0)
    else:
        inside = df.drift <= radius
        for mask, label, color in [(inside, "Inside radius", "#25d9a5"),
                                   (~inside, "Outside radius", "#ff594d")]:
            if not mask.any():
                continue
            subset = df.loc[mask]
            y, x = project(lat, lon, subset.x.to_numpy(), subset.y.to_numpy())
            fig.add_scatter(x=subset.x, y=subset.y, name=label, mode="markers",
                marker=dict(color=color, size=9, opacity=.9, line=dict(width=.7,color="#172436")),
                customdata=np.column_stack([subset.trial, u.length(subset.drift), u.speed(subset.speed), y, x]),
                hovertemplate=("Trial %{customdata[0]:.0f}<br>Drift %{customdata[1]:.1f} " + u.length.label +
                               "<br>Impact %{customdata[2]:.2f} " + u.speed.label +
                               "<br>%{customdata[3]:.6f}, %{customdata[4]:.6f}<extra></extra>"))
    angles = np.linspace(0, 2*np.pi, 181)
    fig.add_scatter(x=radius*np.cos(angles), y=radius*np.sin(angles),
                    mode="lines", line=dict(color="#ffc547", width=3),
                    name=f"{u.length.format(radius)} boundary", hoverinfo="skip")
    fig.add_scatter(x=[0], y=[0], mode="markers", name="Launch",
                    marker=dict(size=12, color="white", line=dict(width=3,color="#172436")),
                    hovertemplate="Launch<extra></extra>")
    axis = dict(range=[-extent,extent], constrain="domain", showgrid=False,
                zeroline=False, visible=False)
    fig.update_layout(height=555, margin=dict(l=0,r=0,t=5,b=0),
                      plot_bgcolor="#28394b", dragmode="pan",
                      xaxis=axis, yaxis=dict(axis, scaleanchor="x",scaleratio=1),
                      legend=dict(orientation="h",y=-.03))
    return fig


@st.fragment
def render(df, radius, lat, lon, key, u=METRIC):
    st.caption("Online maps request tiles from external providers, revealing the displayed area. The local scatter plot works offline.")
    if not st.toggle("Show geographic map", key=f"map-{key}"):
        return
    st.caption("Verify the file coordinates before relying on the overlay. Moving the map origin only repositions the plotted results.")
    origin = (lat, lon)
    left, right = st.columns(2)
    lat = left.number_input("Launch latitude (°)", -85., 85., float(np.clip(lat,-85,85)),
                            format="%.6f", step=.001, key=f"lat-{key}")
    lon = right.number_input("Launch longitude (°)", -180., 180., float(lon),
                             format="%.6f", step=.001, key=f"lon-{key}")
    name, country, km = location.nearest(lat, lon)
    source = "File coordinates" if origin == (lat, lon) else "Adjusted display location"
    st.markdown(f"**Map center** · {location.coordinates(lat, lon)}")
    st.caption(f"{source} · Nearest listed town is {name}, {country} ({u.region(km):.1f} {u.region.label} away). "
               "Place names from [GeoNames](https://www.geonames.org/).")
    layer = st.selectbox("Landing layer", ["Points", "Heatmap"])
    heat = layer == "Heatmap"
    extent = max(radius, df.drift.max(), 1) * 1.25
    fig = chart(df, radius, lat, lon, extent, heat, u)
    with st.spinner("Loading map imagery..."):
        try:
            layer, missing, total = mosaic(lat, lon, extent)
        except ValueError:
            st.warning("Map extent too large. Use the local landing plot.")
            return
    if missing < total:
        fig.add_layout_image(layer)
    if missing:
        st.warning(f"{missing} of {total} tiles unavailable. Dark areas show only the local overlay.")
        st.button("Retry imagery")
    theme.plot(fig, key="landing-geographic", theme=None,
                    config={"scrollZoom": True, "displaylogo": False})
    st.caption("Satellite imagery by Esri World Imagery")
    st.caption("North up. Scroll to zoom within this snapshot. Double-click to reset.")
    st.caption("Warmer colors show denser clusters at this zoom." if heat else
               "Point colors show radius containment only. Hover for impact speed and drift.")
