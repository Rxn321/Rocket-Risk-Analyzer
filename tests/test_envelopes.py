import numpy as np
from rocket_risk.envelopes import Envelopes


def test_landing():
    curves = Envelopes()
    curves.add(np.array([0., 1., 2.]), [[0., 2., 0.]] * 3, 1.)
    curves.add(np.array([0., 2.]), [[0., 8.]] * 3, 2.)
    for i in range(3):
        t, count, (low, mid, high) = curves.bands(i)
        assert np.all(count[t <= 1] == 2)
        assert np.all(count[t > 1] == 1)
        assert np.allclose(mid[t <= 1], 3*t[t <= 1])
        assert np.allclose(mid[t > 1], 4*t[t > 1])
        assert np.all(low <= mid) and np.all(mid <= high)


if __name__ == "__main__":
    test_landing()
