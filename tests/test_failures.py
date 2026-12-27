import numpy as np
from rocket_risk.failures import classify, convergence, warning_counts, REASONS


def test_failures():
    outside = np.array([False, True, False, True])
    fast = np.array([False, False, True, True])
    assert list(classify(outside, fast)) == ["Passed", *REASONS]
    n, rates, low, high = convergence([True, False, True, False])
    assert np.allclose(rates, [1, .5, 2/3, .5])
    assert np.allclose([low[-1], high[-1]], [.15004, .84996], atol=.00001)
    assert convergence([False])[3][0] > 0
    assert warning_counts(["A | A | B", "", "B"]) == {"A": 1, "B": 2}


if __name__ == "__main__":
    test_failures()
