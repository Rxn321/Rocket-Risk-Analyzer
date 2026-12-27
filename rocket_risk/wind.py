"""Manual winds use metres above launch, m/s and meteorological degrees from."""
from math import isfinite, radians

import jpype
import pandas as pd
import streamlit as st


def validate(levels):
    if not 1 <= len(levels) <= 50:
        raise ValueError("Enter between 1 and 50 wind levels.")
    if levels[0][0] != 0:
        raise ValueError("Start the profile at 0 above launch.")
    previous = -1
    for height, speed, direction in levels:
        if not all(isfinite(x) for x in (height, speed, direction)):
            raise ValueError("Complete all three cells in each wind row.")
        if height <= previous:
            raise ValueError("Enter heights in increasing order without duplicates.")
        if speed < 0 or not 0 <= direction <= 360:
            raise ValueError("Use nonnegative speeds and directions from 0 to 360°.")
        previous = height


def apply(options, levels, factor):
    api = jpype.JPackage("info").openrocket.core.models.wind
    model = options.getMultiLevelWindModel()
    model.clearLevels()
    model.setAltitudeReference(api.WindModel.AltitudeReference.AGL)
    for height, speed, direction in levels:
        # OpenRocket takes the wind-from bearing clockwise from north, in radians.
        model.addWindLevel(float(height), float(speed * factor),
                           radians(direction % 360), 0.)
    options.setWindModelType(api.WindModelType.MULTI_LEVEL)


def describe(levels, units):
    return " | ".join(f"{units.length.format(h)}: {units.wind.format(s)} from {d:g}°"
                      for h, s, d in levels)


def editor(units, base, direction, scope):
    """Keep the editor's source stable across edits and convert only on unit changes."""
    state = st.session_state
    if state.get("wind_scope") != scope:
        state.wind_scope = scope
        state.wind_rows = tuple((h, base, direction) for h in (0., 100., 500.))
        state.wind_editor_units = None
    if state.wind_editor_units != units.length.label:
        state.wind_editor_units = units.length.label
        state.wind_source = state.wind_rows
        state.wind_revision = state.get("wind_revision", 0) + 1
    st.subheader("Wind by altitude", anchor=False)
    st.caption("Start at launch (0). Add rows in ascending order or select rows to delete. "
               "OpenRocket interpolates wind vectors and holds the highest wind above the last row.")
    columns = [f"Height above launch ({units.length.label})",
               f"Speed ({units.wind.label})", "From (°)"]
    frame = pd.DataFrame([(units.length(h), units.wind(s), d) for h, s, d in state.wind_source],
                         columns=columns, dtype=float)
    edited = st.data_editor(frame, num_rows="dynamic", hide_index=True, width="stretch",
                            key=f"wind_levels_{state.wind_revision}",
                            column_config={
                                name: st.column_config.NumberColumn(min_value=0., required=True,
                                    max_value=360. if i == 2 else None, format="%.3f")
                                for i, name in enumerate(columns)})
    rows = []
    for i, (h, s, d) in enumerate(edited.itertuples(index=False, name=None)):
        if pd.isna(h) or pd.isna(s) or pd.isna(d):
            raise ValueError("Complete all three cells in each wind row.")
        old = state.wind_source[i] if i < len(state.wind_source) else None
        height = old[0] if old and h == units.length(old[0]) else h / units.length.factor
        speed = old[1] if old and s == units.wind(old[1]) else s / units.wind.factor
        rows.append((height, speed, d))
    validate(rows)
    if len(rows) < 2:
        raise ValueError("Enter at least two heights or choose Manual for a single wind.")
    state.wind_rows = tuple(rows)
    return state.wind_rows
