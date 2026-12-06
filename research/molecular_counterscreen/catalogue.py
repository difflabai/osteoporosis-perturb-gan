"""All model-ranked structures and the previously selected confirmation panel."""

import pandas as pd

STUDY = "osteo"


def catalogue(repo):
    root = repo / "results/catalog_screen"
    ranked = pd.read_csv(root / "ranking.csv").rename(columns={"overall_rank": "rank"})
    panel = pd.read_csv(root / "confirmation_ranking.csv")
    return ranked[["name", "id", "smiles", "rank"]].merge(
        panel[["id", "group", "qualifies"]], on="id", how="left", validate="one_to_one"
    )
