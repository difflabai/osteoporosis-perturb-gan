import pandas as pd


def read_trial(path):
    d = pd.read_excel(path, header=25)
    baseline = (
        100
        * d["Max MVT F baseline (N)"]
        / d["Max MVT NF baseline (N)"].where(d["Max MVT NF baseline (N)"] > 0)
    )
    outcome = (
        100
        * d["Max MVT F Follow-up (N)"]
        / d["Max MVT NF Follow-up (N)"].where(d["Max MVT NF Follow-up (N)"] > 0)
    )
    return pd.DataFrame(
        dict(
            arm=d.Group.map({1: "Usual PT", 2: "Strength plus usual PT"}),
            baseline=baseline,
            companion=d["NMS baseline"],
            outcome=outcome,
        )
    )
