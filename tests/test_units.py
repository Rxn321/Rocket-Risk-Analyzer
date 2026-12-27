from math import isclose
import pandas as pd

from rocket_risk.units import IMPERIAL, METRIC


def test_units():
    u = IMPERIAL
    for measure, value in [(u.length, .3048), (u.speed, .3048), (u.wind, .44704),
                           (u.mass, .45359237), (u.diameter, .0254), (u.region, 1.609344)]:
        assert isclose(measure(value), 1.)
        assert isclose(1 / measure.factor, value)
    table = pd.DataFrame([{"Mean drift (m)": 30.48, "Mean impact (m/s)": 3.048,
                           "Min wind (m/s)": 4.4704, "Trials": 100}])
    converted = u.comparisons(table)
    assert isclose(converted["Mean drift (ft)"][0], 100.)
    assert isclose(converted["Mean impact (ft/s)"][0], 10.)
    assert isclose(converted["Min wind (mph)"][0], 10.)
    assert METRIC.comparisons(table).equals(table)
    assert "ft/s²" in u.channels()[2]


if __name__ == "__main__":
    test_units()
