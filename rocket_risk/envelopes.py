import numpy as np
import plotly.graph_objects as go

from .units import METRIC

CHANNELS = METRIC.channels()


class Envelopes:
    def __init__(self):
        self.samples = []

    def capture(self, branch, types):
        channels = (types.TYPE_TIME, types.TYPE_ALTITUDE, types.TYPE_VELOCITY_Z,
                    types.TYPE_ACCELERATION_Z)
        t, *values = [np.asarray(branch.get(c).toArray(), dtype=float) for c in channels]
        end = next((e.getTime() for e in branch.getEvents()
                    if e.getType().name() == "GROUND_HIT"), t[-1])
        self.add(t, values, end)

    def add(self, t, values, end):
        # All trials share a finer time grid during early ascent.
        if not np.isfinite(end) or end <= 0 or np.any(np.diff(t) < 0):
            raise ValueError("Invalid flight timeline")
        grid = self.times(int(np.floor(np.log1p(end) * 150)) + 1)
        series = np.array([np.interp(grid, t, y, left=np.nan, right=np.nan)
                           for y in values], dtype=np.float32)
        self.samples.append(series)

    @staticmethod
    def times(n):
        return np.expm1(np.arange(n) / 150)

    def bands(self, index):
        width = max(s.shape[1] for s in self.samples)
        data = np.full((len(self.samples), width), np.nan, dtype=np.float32)
        for i, sample in enumerate(self.samples):
            data[i, :sample.shape[1]] = sample[index]
        data[~np.isfinite(data)] = np.nan
        count = np.isfinite(data).sum(axis=0)
        valid = count > 0
        if not valid.any():
            raise ValueError(f"No recorded values for {CHANNELS[index]}")
        data[:, ~valid] = 0
        bounds = np.nanpercentile(data, [5, 50, 95], axis=0, overwrite_input=True)
        bounds[:, ~valid] = np.nan
        return self.times(width), count, bounds

    def chart(self, index, units=METRIC):
        t, n, percentiles = self.bands(index)
        low, mid, high = units.length(percentiles)
        fig = go.Figure()
        for name, y, fill in [("5th percentile", low, None), ("5th–95th percentile", high, "tonexty")]:
            fig.add_scatter(x=t, y=y, mode="lines", line=dict(width=0),
                            fill=fill, fillcolor="rgba(20,151,143,0.22)",
                            name=name, showlegend=bool(fill), hoverinfo="skip")
        fig.add_scatter(x=t, y=mid, mode="lines", name="Median",
                        line=dict(color="#109982", width=2),
                        customdata=np.column_stack([low, high, n]),
                        hovertemplate=("Time %{x:.3f} s<br>Median %{y:.2f}<br>"
                                       "P5–P95 %{customdata[0]:.2f} to %{customdata[1]:.2f}"
                                       "<br>Flights %{customdata[2]:.0f}<extra></extra>"))
        fig.update_layout(height=345, xaxis_title="Elapsed time (s)", yaxis_title=units.channels()[index],
                          margin=dict(t=30, b=40), legend=dict(orientation="h", y=1.12))
        return fig
