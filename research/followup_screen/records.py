import pandas as pd


def read(path, action):
    d = (
        pd.read_excel(
            path,
            usecols=["Participant code", "Intervention", "FAC_T1", "FAC_T3", "POMA_T1"],
        )
        .dropna(subset=["Participant code"])
        .set_index("Participant code")
    )
    if d[["FAC_T1", "FAC_T3"]].stack().isin(range(6)).all() == False:
        raise ValueError("FAC outside its scale")
    first = d.FAC_T1
    late = d.FAC_T3
    y = late.lt(5).astype(float).where(late.notna())
    if action == "inputs":
        return pd.DataFrame(
            dict(
                first=first,
                companion=d.POMA_T1,
                flag=first.lt(5).astype(float).where(first.notna()),
                outcome=y,
            )
        )
    return pd.DataFrame(dict(outcome=y, value=late, arm=d.Intervention))
