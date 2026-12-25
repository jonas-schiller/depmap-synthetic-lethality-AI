"""Read the DepMap tables.

The column layout of each file is confirmed against the real files by
`scripts/inspect_data.py`; adjust these loaders if a file differs.
"""

import re

import pandas as pd

from depmap_synthetic_lethality_ai import paths

GENE_COLUMN = re.compile(r"^(?P<symbol>[^ ]+) \((?P<entrez>\d+)\)$")


def parse_gene_column(column: str) -> str:
    """Turn DepMap's 'SYMBOL (entrez)' column name into the bare symbol.

    A name in another format is returned unchanged, so a stray metadata column
    does not silently become a gene.
    """
    match = GENE_COLUMN.match(column)
    return match.group("symbol") if match else column


def read_gene_matrix(path, index_name: str = "ModelID") -> pd.DataFrame:
    """Read a wide cell-line x gene matrix and rename gene columns to symbols."""
    frame = pd.read_csv(paths.require(path), index_col=0)
    frame.index.name = index_name
    frame.columns = [parse_gene_column(c) for c in frame.columns]
    return frame


def load_gene_effect() -> pd.DataFrame:
    """CRISPR gene effect: lower means the knockout hurt the cell line more."""
    return read_gene_matrix(paths.GENE_EFFECT)


def load_mutations() -> pd.DataFrame:
    """Damaging mutation calls per gene (0, 1 or 2)."""
    return read_gene_matrix(paths.MUTATIONS)


def load_expression(default_entries_only: bool = True) -> pd.DataFrame:
    """Log-TPM expression.

    DepMap can list several profiles per cell line. Only the default entry may
    be joined to the other tables, otherwise a line appears more than once.
    """
    frame = pd.read_csv(paths.require(paths.EXPRESSION), index_col=0)
    if default_entries_only and "is_default_entry" in frame.columns:
        frame = frame[frame["is_default_entry"].astype(bool)]
        frame = frame.drop(columns="is_default_entry")
    frame.index.name = "ModelID"
    frame.columns = [parse_gene_column(c) for c in frame.columns]
    return frame


def load_model_metadata() -> pd.DataFrame:
    """Cell line metadata, including OncotreeLineage."""
    return pd.read_csv(paths.require(paths.MODEL_METADATA), index_col="ModelID")


def load_common_essentials() -> list[str]:
    """Genes essential in every cell line. These are excluded from the targets."""
    frame = pd.read_csv(paths.require(paths.COMMON_ESSENTIALS))
    return [parse_gene_column(g) for g in frame.iloc[:, 0]]


def load_confounders() -> pd.DataFrame:
    """Screen quality, library and growth pattern, for checking what a model learnt."""
    return pd.read_csv(paths.require(paths.CONFOUNDERS), index_col=0)


def load_subtypes() -> pd.DataFrame:
    """One-hot subtype membership per cell line."""
    return pd.read_csv(paths.require(paths.SUBTYPES), index_col=0)


def drop_common_essentials(gene_effect: pd.DataFrame, essentials: list[str]) -> pd.DataFrame:
    """Remove always-essential genes: they are predictable and uninformative."""
    return gene_effect.drop(columns=[g for g in essentials if g in gene_effect.columns])
