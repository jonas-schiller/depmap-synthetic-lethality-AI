"""The baseline a real model has to beat: mean dependency within the cell line's lineage.

No molecular data is used. Dependency is largely determined by tissue of origin,
so this bar is high.

Lineage is `metadata["OncotreeLineage"]` and stays in the notebook; only the
group-mean logic lives here. Finer groupings were measured on held-out lines on
2026-12-25 and all scored worse, because fewer lines per group costs more
variance than the finer biology gains:

    lineage (30 groups)          median per-gene r 0.085
    primary disease (86)                           0.068
    oncotree subtype (171)                         0.064
    smallest subtype >= 20 lines (100)             0.063
    all subtype labels joined (705)                0.040

Subtype membership is better used as model features (TP53_LoF, KRAS, ...) than
as groups for a baseline mean.
"""

import pandas as pd


def group_mean_baseline(
    y_train: pd.DataFrame, groups_train: pd.Series, groups_test: pd.Series
) -> pd.DataFrame:
    """Predict each gene's mean dependency within the cell line's group.

    The means come from the training lines only. A test line whose group is
    unseen falls back to the overall training mean of that gene.
    """
    group_means = y_train.groupby(groups_train.reindex(y_train.index)).mean()
    overall = y_train.mean()
    predictions = group_means.reindex(groups_test.values)
    predictions.index = groups_test.index
    return predictions.fillna(overall)
