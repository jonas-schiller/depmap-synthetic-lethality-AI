"""Build the lineage and subtype baselines: python scripts/baseline.py

Writes per-gene baseline correlations to data/internal/. No molecular features
are used here; this is the bar a real model has to clear.
"""

import pandas as pd

from depmap_synthetic_lethality_ai import baseline, data, evaluation, paths, splits


def main() -> None:
    gene_effect = data.drop_common_essentials(data.load_gene_effect(), data.load_common_essentials())
    metadata = data.load_model_metadata()

    train_lines, test_lines = splits.split_cell_lines(gene_effect.index)
    y_train = gene_effect.loc[train_lines]
    y_valid = gene_effect.loc[test_lines]

    groupings = {"lineage": baseline.lineage_of(metadata)}
    try:
        groupings["subtype"] = baseline.subtype_of(data.load_subtypes())
    except FileNotFoundError as error:
        print(f"Skipping the subtype baseline: {error}")

    scores = {}
    for name, groups in groupings.items():
        predictions = baseline.group_mean_baseline(
            y_train, groups.reindex(train_lines), groups.reindex(test_lines)
        )
        correlations = evaluation.per_gene_correlation(y_valid, predictions)
        scores[name] = correlations
        print(f"{name}: median per-gene correlation {correlations.median():.3f}")

    paths.INTERNAL.mkdir(parents=True, exist_ok=True)
    output = paths.INTERNAL / "baseline_per_gene.csv"
    pd.DataFrame(scores).to_csv(output)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
