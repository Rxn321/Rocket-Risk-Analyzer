import pandas as pd
from rocket_risk.sensitivity import rankings

def test_rankings():
    df = pd.DataFrame(dict(wind=[1,2,2,4], structure_kg=[4,3,3,1],
                           parachute_cd=[None]*4, drift=[2,3,3,9]))
    scores = rankings(df, "drift")
    assert len(scores) == 2
    assert abs(scores["Mean wind"] - 1) < 1e-10
    assert abs(scores["Structural mass"] + 1) < 1e-10
    df["drift"] = 2
    assert rankings(df, "drift").empty

if __name__ == "__main__":
    test_rankings()
