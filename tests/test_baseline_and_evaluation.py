import pandas as pd

from depmap_synthetic_lethality_ai.baseline import group_mean_baseline, subtype_of
from depmap_synthetic_lethality_ai.evaluation import improvement_over_baseline, per_gene_correlation

Y_TRAIN = pd.DataFrame(
    {"GENE_A": [-1.0, -3.0, 0.0, 0.0], "GENE_B": [0.5, 0.5, 0.5, 0.5]},
    index=["L1", "L2", "L3", "L4"],
)
GROUPS_TRAIN = pd.Series(["lung", "lung", "skin", "skin"], index=Y_TRAIN.index)


def test_baseline_predicts_the_group_mean_of_the_training_lines():
    groups_test = pd.Series(["lung", "skin"], index=["T1", "T2"])
    predictions = group_mean_baseline(Y_TRAIN, GROUPS_TRAIN, groups_test)
    assert predictions.loc["T1", "GENE_A"] == -2.0
    assert predictions.loc["T2", "GENE_A"] == 0.0


def test_unseen_group_falls_back_to_the_overall_mean():
    predictions = group_mean_baseline(Y_TRAIN, GROUPS_TRAIN, pd.Series(["brain"], index=["T1"]))
    assert predictions.loc["T1", "GENE_A"] == -1.0
    assert not predictions.isna().any().any()


def test_subtype_label_is_built_from_the_one_hot_columns():
    subtypes = pd.DataFrame({"LUAD": [1, 0], "SKCM": [0, 0]}, index=["L1", "L2"])
    labels = subtype_of(subtypes)
    assert labels["L1"] == "LUAD"
    assert labels["L2"] == "none"


def test_per_gene_correlation_is_computed_across_cell_lines():
    observed = pd.DataFrame({"GENE_A": [-1.0, -2.0, -3.0]}, index=["L1", "L2", "L3"])
    assert per_gene_correlation(observed, observed)["GENE_A"] == 1.0
    assert per_gene_correlation(observed, -observed)["GENE_A"] == -1.0


def test_improvement_is_model_minus_baseline_and_sorted():
    observed = pd.DataFrame(
        {"GOOD": [-1.0, -2.0, -3.0], "FLAT": [-1.0, -2.0, -3.0]}, index=["L1", "L2", "L3"]
    )
    model = pd.DataFrame(
        {"GOOD": [-1.0, -2.0, -3.0], "FLAT": [-3.0, -2.0, -1.0]}, index=observed.index
    )
    constant_baseline = pd.DataFrame(
        {"GOOD": [-2.0, -2.1, -1.9], "FLAT": [-2.0, -2.1, -1.9]}, index=observed.index
    )
    table = improvement_over_baseline(observed, model, constant_baseline)
    assert list(table.index) == ["GOOD", "FLAT"]
    assert table.loc["GOOD", "improvement"] > 0
    assert table.loc["FLAT", "improvement"] < 0
