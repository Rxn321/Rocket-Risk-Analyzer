import numpy as np
import pandas as pd

from rocket_risk.geography import project, chart


def test_projection():
    lat, lon = project(45., -80., [0, 100, 0], [0, 0, 100])
    assert np.allclose([lat[0], lon[0]], [45., -80.])
    assert np.isclose(lon[1] + 80, .001272, atol=.000001)
    assert np.isclose(lat[2] - 45, .000899, atol=.000001)
    df = pd.DataFrame(dict(x=[0,100], y=[10,0], drift=[10,100],
                           speed=[7,3], trial=[1,2]))
    points = chart(df, 10, 45., -80., "satellite", False)
    assert points.data[0].customdata[0][0] == 1
    assert points.data[1].customdata[0][0] == 2
    heat = chart(df, 10, 45., -80., "carto-positron", True)
    assert heat.data[0].type == "densitymap"
    assert len(heat.data[0].lat) == 2


if __name__ == "__main__":
    test_projection()
