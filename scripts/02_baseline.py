# %% [markdown]
# # The baseline to beat
#
# No molecular data is used here: dependency is predicted from the cell line's
# lineage, then from its subtype. Any real model has to clear this bar, because
# dependency is largely determined by tissue of origin.
#
# Run cell by cell (Shift+Enter in VS Code).

# %%
import pandas as pd

from depmap_synthetic_lethality_ai import baseline, data, evaluation, paths, splits

pd.set_option("display.width", 120)

# %% [markdown]
# ## Targets and groupings

# %%
gene_effect = data.drop_common_essentials(data.load_gene_effect(), data.load_common_essentials())
metadata = data.load_model_metadata()
subtypes = data.load_subtypes()
print(f"targets: {gene_effect.shape[0]} cell lines x {gene_effect.shape[1]} genes")

# %%
groupings = {
    "lineage": baseline.lineage_of(metadata),
    "subtype": baseline.subtype_of(subtypes),
}
for name, groups in groupings.items():
    print(f"{name}: {groups.reindex(gene_effect.index).nunique()} distinct groups")

# %% [markdown]
# ## Split by whole cell line
#
# Every gene of a line stays on one side. Splitting gene-line pairs would let
# the model see the line it is tested on.

# %%
train_lines, held_out_lines = splits.split_cell_lines(gene_effect.index)
print(f"{len(train_lines)} training lines, {len(held_out_lines)} held out")
y_train = gene_effect.loc[train_lines]
y_held_out = gene_effect.loc[held_out_lines]

# %% [markdown]
# ## Score each baseline per gene
#
# The group means come from the training lines only.

# %%
scores = {}
for name, groups in groupings.items():
    predictions = baseline.group_mean_baseline(
        y_train, groups.reindex(train_lines), groups.reindex(held_out_lines)
    )
    scores[name] = evaluation.per_gene_correlation(y_held_out, predictions)
    print(f"{name}: median per-gene correlation {scores[name].median():.3f}")

baseline_scores = pd.DataFrame(scores)
baseline_scores.describe()

# %% [markdown]
# ## What the distribution looks like
#
# A long right tail of genes the baseline already predicts well is expected.
# Those are the genes a model will struggle to improve on.

# %%
baseline_scores.quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.99])

# %%
print("genes where the subtype baseline beats the lineage baseline:")
print((baseline_scores["subtype"] > baseline_scores["lineage"]).sum(), "of", len(baseline_scores))
baseline_scores.sort_values("subtype", ascending=False).head(15)

# %% [markdown]
# ## Save, so the model step can compare against it

# %%
paths.INTERNAL.mkdir(parents=True, exist_ok=True)
output = paths.INTERNAL / "baseline_per_gene.csv"
baseline_scores.to_csv(output)
print(f"Wrote {output}")
