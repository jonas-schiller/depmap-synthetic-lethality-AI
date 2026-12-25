"""Baselines that use no molecular data, only which group a cell line belongs to.

A model is only interesting if it beats these, because dependency is largely
determined by tissue of origin.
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


def lineage_of(model_metadata: pd.DataFrame) -> pd.Series:
    """Tissue of origin per cell line, the weaker of the two baselines."""
    return model_metadata["OncotreeLineage"]


def subtype_of(subtypes: pd.DataFrame) -> pd.Series:
    """Finest subtype per cell line from the one-hot matrix, a stronger baseline."""
    return subtypes.astype(bool).apply(
        lambda row: "|".join(sorted(subtypes.columns[row])) or "none", axis=1
    )
