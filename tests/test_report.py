import pandas as pd

from rocket_risk import comparison, failures, report


def test_pdf():
    for speeds in ([1], [8, 9], [1, 8, 4]):
        df = pd.DataFrame({"speed": speeds, "x": 0., "y": 0., "drift": 0.,
                           "warnings": "", "apogee": 100.})
        df["reason"] = failures.classify(df.drift > 25, df.speed > 6)
        summary = {
            **comparison.summarize(df, 25, 6),
            "Design": "Example" * 50, "File": "demo.ork", "Simulation": "A",
            "Min wind (m/s)": 1, "Max wind (m/s)": 3, "Seed": 42,
            "Mass ± (%)": 0, "Cd ± (%)": 0,
        }
        data = report.build_pdf(df, summary, mass_g=200, diameter_cm=None, cd=None)
        assert data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF")


if __name__ == "__main__":
    test_pdf()
