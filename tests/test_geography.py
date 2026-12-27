import numpy as np
import pandas as pd

from rocket_risk.geography import project, chart
from rocket_risk.location import coordinates, nearest


def test_projection():
    town, country, km = nearest(45., 0.)
    assert country == "France" and town and 1 < km < 2
    assert "S" in coordinates(-12, -80) and "W" in coordinates(-12, -80)
    assert nearest(0, 180)[:2] == nearest(0, -180)[:2]
    lat, lon = project(45., -80., [0, 100, 0], [0, 0, 100])
    assert np.allclose([lat[0], lon[0]], [45., -80.])
    assert np.isclose(lon[1] + 80, .001272, atol=.000001)
    assert np.isclose(lat[2] - 45, .000899, atol=.000001)
    df = pd.DataFrame(dict(x=[0,100], y=[10,0], drift=[10,100],
                           speed=[7,3], trial=[1,2]))
    points = chart(df, 10, 45., -80., 125., False)
    assert points.data[0].customdata[0][0] == 1
    assert points.data[1].customdata[0][0] == 2
    heat = chart(df, 10, 45., -80., 125., True)
    assert heat.data[0].type == "histogram2d"
    assert len(heat.data[0].x) == 2
    from unittest.mock import patch
    from rocket_risk.tiles import mosaic
    with patch("rocket_risk.tiles.fetch", side_effect=OSError("offline")):
        _, missing, total = mosaic(45, 0, 125.)
    assert missing == total and total > 0
    assert all(t.type == "scatter" for t in points.data)
    assert points.data[-1].name == "Launch"


if __name__ == "__main__":
    test_projection()
