"""Scoring per gene, not pooled over all genes.

A correlation pooled across genes mostly measures how well the model separates
always-essential genes from the rest, which is not the question.
"""

import pandas as pd


def per_gene_correlation(observed: pd.DataFrame, predicted: pd.DataFrame) -> pd.Series:
    """Pearson correlation across cell lines, one value per gene."""
    aligned_observed, aligned_predicted = observed.align(predicted, join="inner")
    return aligned_observed.corrwith(aligned_predicted)


def improvement_over_baseline(
    observed: pd.DataFrame, predicted: pd.DataFrame, baseline: pd.DataFrame
) -> pd.DataFrame:
    """Per-gene correlation of model and baseline, and the difference.

    Sorted by improvement. Most genes are expected not to improve.
    """
    table = pd.DataFrame(
        {
            "model": per_gene_correlation(observed, predicted),
            "baseline": per_gene_correlation(observed, baseline),
        }
    )
    table["improvement"] = table["model"] - table["baseline"]
    return table.sort_values("improvement", ascending=False)


def confounder_association(predictions: pd.DataFrame, confounders: pd.DataFrame) -> pd.DataFrame:
    """Correlate each gene's predictions with each numeric confounder.

    A gene that improves over the baseline but tracks screen quality, library or
    growth pattern is a finding about the screen, not about biology.
    """
    numeric = confounders.select_dtypes("number")
    aligned_predictions, aligned_confounders = predictions.align(numeric, join="inner", axis=0)
    return pd.DataFrame(
        {name: aligned_predictions.corrwith(column) for name, column in aligned_confounders.items()}
    )
