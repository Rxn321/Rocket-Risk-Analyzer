import unittest

import pandas as pd

from rocket_risk import failures, insights


def batch(radius, speed=0, both=0, n=10):
    labels = failures.REASONS
    reasons = [labels[0]] * radius + [labels[1]] * speed + [labels[2]] * both
    return pd.DataFrame(dict(reason=reasons + ["Passed"] * (n-len(reasons)),
                             warnings="", wind=range(n), structure_kg=1., parachute_cd=None,
                             drift=range(n), speed=range(n)))


class RecoveryInsightsTests(unittest.TestCase):
    def test_thresholds_and_overlap(self):
        for count, label in ((0, "Low"), (1, "Low"), (2, "Review"), (5, "Review"),
                             (6, "Improvements"), (8, "Major"), (10, "Major")):
            result = insights.analyze(batch(0, both=count))
            self.assertTrue(result.severity.startswith(label))
            self.assertEqual(result.counts, (0, 0, count))
            self.assertEqual(bool(result.suggestions), count > 5)

    def test_focus(self):
        self.assertEqual(insights.analyze(batch(6)).focus, "Landing drift")
        self.assertEqual(insights.analyze(batch(0, 6)).focus, "Impact speed")
        self.assertEqual(insights.analyze(batch(3, 3)).focus, "Drift and impact speed")
        self.assertEqual(insights.analyze(batch(1, 1, 5)).focus, "Drift and impact speed")

    def test_profile_and_warnings(self):
        frame = batch(6)
        frame["wind_factor"] = range(10)
        frame.loc[0, "warnings"] = "One | Two"
        tips = " ".join(insights.analyze(frame).suggestions)
        self.assertIn("1 of 10 trials flagged", tips)
        self.assertIn("Wind speed scale", tips)
        frame["wind_factor"] = 1.
        self.assertNotIn("Spearman", " ".join(insights.analyze(frame).suggestions))

    def test_small_batch(self):
        tips = " ".join(insights.analyze(batch(1, n=1)).suggestions)
        self.assertIn("more trials", tips)
        self.assertNotIn("Spearman", tips)


if __name__ == "__main__":
    unittest.main()
