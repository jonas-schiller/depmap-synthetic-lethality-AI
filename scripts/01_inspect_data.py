# %% [markdown]
# # Inspect the downloaded DepMap files
#
# Run this cell by cell (Shift+Enter in VS Code). It checks what is actually in
# `data/external/` before any modelling, so a wrong assumption about the file
# layout surfaces here rather than inside a model.

# %%
import pandas as pd

from depmap_synthetic_lethality_ai import data, paths

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)

# %% [markdown]
# ## Which files are present, and how big

# %%
files = [
    paths.GENE_EFFECT,
    paths.EXPRESSION,
    paths.MUTATIONS,
    paths.MODEL_METADATA,
    paths.COMMON_ESSENTIALS,
    paths.CONFOUNDERS,
    paths.SUBTYPES,
]
present = pd.DataFrame(
    [
        {
            "file": f.name,
            "MB": round(f.stat().st_size / 1e6, 1) if f.exists() else None,
            "present": f.exists(),
        }
        for f in files
    ]
)
present

# %% [markdown]
# ## The prediction target
#
# Rows are cell lines, columns genes. More negative means the knockout hurt the
# cell line more.

# %%
gene_effect = data.load_gene_effect()
print(f"{gene_effect.shape[0]} cell lines x {gene_effect.shape[1]} genes")
print(f"missing values: {gene_effect.isna().mean().mean():.2%}")
gene_effect.iloc[:4, :4]

# %% [markdown]
# ## Common essential genes, which are dropped from the targets
#
# These are essential in every cell line: predictable, and uninformative.

# %%
essentials = data.load_common_essentials()
targets = data.drop_common_essentials(gene_effect, essentials)
print(f"{len(essentials)} common essentials, {gene_effect.shape[1] - targets.shape[1]} of them in the matrix")
print(f"{targets.shape[1]} target genes remain")

# %% [markdown]
# ## The features
#
# Both omics files have one row per sequencing profile, so the loaders keep only
# the default entry per cell line and index by `ModelID`. Loading these takes a
# minute and a few GB of memory.

# %%
expression = data.load_expression()
print(f"expression: {expression.shape[0]} cell lines x {expression.shape[1]} genes")
expression.iloc[:4, :4]

# %%
mutations = data.load_mutations()
print(f"mutations: {mutations.shape[0]} cell lines x {mutations.shape[1]} genes")
print("values:", sorted(pd.unique(mutations.to_numpy().ravel()))[:6])

# %% [markdown]
# ## Metadata, subtypes and confounders

# %%
metadata = data.load_model_metadata()
subtypes = data.load_subtypes()
confounders = data.load_confounders()
print(f"metadata {metadata.shape}, subtypes {subtypes.shape}, confounders {confounders.shape}")
print("confounder columns:", list(confounders.columns[:8]))

# %% [markdown]
# ## How many cell lines can actually be used
#
# Only lines with gene effect, expression and mutations can enter the model.

# %%
usable = gene_effect.index.intersection(expression.index).intersection(mutations.index)
print(f"usable cell lines: {len(usable)}")
for name, frame in [("metadata", metadata), ("subtypes", subtypes), ("confounders", confounders)]:
    print(f"  with {name}: {len(usable.intersection(frame.index))}")

# %%
lineages = metadata.loc[usable, "OncotreeLineage"].value_counts()
print(f"{len(lineages)} lineages")
lineages.head(10)
