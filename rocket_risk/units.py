"""Display conversions. Simulation, comparison storage and criteria stay in SI."""
from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Measure:
    label: str
    factor: float = 1.

    def __call__(self, value):
        return value * self.factor

    def format(self, value):
        return f"{self(value):,.2f} {self.label}"


@dataclass(frozen=True)
class Units:
    length: Measure
    wind: Measure
    mass: Measure
    diameter: Measure
    region: Measure

    @property
    def speed(self):
        return Measure(self.length.label + "/s", self.length.factor)

    def channels(self):
        return (f"Altitude ({self.length.label})", f"Vertical velocity ({self.speed.label})",
                f"Vertical acceleration ({self.length.label}/s²)")

    def trials(self, df):
        result = df.copy()
        for key, measure in (("x", self.length), ("y", self.length), ("drift", self.length),
                             ("apogee", self.length), ("speed", self.speed), ("wind", self.wind),
                             ("structure_kg", self.mass)):
            result[key] = measure(df[key])
        return result.rename(columns=self.labels())

    def labels(self):
        return {"x": f"East ({self.length.label})", "y": f"North ({self.length.label})",
                "drift": f"Drift ({self.length.label})", "apogee": f"Apogee ({self.length.label})",
                "speed": f"Impact ({self.speed.label})", "wind": f"Wind ({self.wind.label})",
                "structure_kg": f"Structure ({self.mass.label})"}

    def comparisons(self, table):
        result = table.copy()
        names = {}
        for col in table:
            if col.endswith(" (m)"):
                measure = self.length
            elif col.endswith(" (m/s)"):
                measure = self.wind if "wind" in col else self.speed
            else:
                continue
            result[col] = measure(table[col])
            names[col] = f"{col.rsplit(' (', 1)[0]} ({measure.label})"
        return result.rename(columns=names)


METRIC = Units(Measure("m"), Measure("m/s"), Measure("g", 1000),
               Measure("cm", 100), Measure("km"))
IMPERIAL = Units(Measure("ft", 1 / .3048), Measure("mph", 1 / .44704),
                 Measure("lb", 1 / .45359237), Measure("in", 1 / .0254),
                 Measure("mi", 1 / 1.609344))


def input_si(label, measure, default, minimum=0.):
    """Keep the original SI float on unit changes, even for rounded widgets."""
    storage = f"si:{label}"
    key = f"{label}:{measure.label}"
    si = st.session_state.setdefault(storage, default)

    def edited():
        st.session_state[storage] = st.session_state[key] / measure.factor

    st.number_input(f"{label} ({measure.label})", min_value=measure(minimum),
                    value=measure(si), step=0.1, format="%.3f", key=key, on_change=edited)
    return st.session_state[storage]
