"""Read the DepMap tables.

The column layout was confirmed against the DepMap Public 26Q3 files on 2026-12-25
with `scripts/inspect_data.py`. CRISPRGeneEffect, CRISPRConfounders and SubtypeMatrix
are indexed by ModelID; the expression and mutation matrices are not.
"""

import re
from pathlib import Path

import pandas as pd

from depmap_synthetic_lethality_ai import paths

# The id is usually an Entrez number, but DepMap also writes "(Unknown)" for some genes.
GENE_COLUMN = re.compile(r"^(?P<symbol>[^ ]+) \((?P<entrez>[^)]+)\)$")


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


def load_mutations(default_entries_only: bool = True) -> pd.DataFrame:
    """Damaging mutation calls per gene (0, 1 or 2), one row per cell line."""
    return read_profile_matrix(paths.MUTATIONS, default_entries_only)


PROFILE_METADATA_COLUMNS = (
    "SequencingID",
    "ModelConditionID",
    "ModelID",
    "IsDefaultEntryForModel",
    "IsDefaultEntryForMC",
)


def read_profile_matrix(path, default_entries_only: bool = True) -> pd.DataFrame:
    """Read an omics matrix that is indexed by sequencing profile, not by cell line.

    These files have one row per sequencing profile, so a cell line can appear
    several times. `IsDefaultEntryForModel` holds the strings "Yes"/"No", and is
    compared as such: `astype(bool)` would call every non-empty string True and
    silently keep every row.
    """
    frame = pd.read_csv(paths.require(path), index_col=0)
    if default_entries_only:
        if "IsDefaultEntryForModel" not in frame.columns:
            raise KeyError(
                f"{Path(path).name} has no IsDefaultEntryForModel column; "
                "check the release layout before joining it to other tables."
            )
        frame = frame[frame["IsDefaultEntryForModel"] == "Yes"]
    frame = frame.set_index("ModelID")
    duplicates = frame.index[frame.index.duplicated()]
    if len(duplicates):
        raise ValueError(
            f"{Path(path).name} has {len(duplicates)} repeated cell lines after filtering, "
            f"for example {list(duplicates[:3])}. Joining it would duplicate those lines."
        )
    frame = frame.drop(columns=[c for c in PROFILE_METADATA_COLUMNS if c in frame.columns])
    unexpected = [c for c in frame.columns if not GENE_COLUMN.match(c)]
    if unexpected:
        raise ValueError(
            f"{Path(path).name} has columns that are neither genes nor known metadata: "
            f"{unexpected[:5]}. Add them to PROFILE_METADATA_COLUMNS if they belong there."
        )
    frame.columns = [parse_gene_column(c) for c in frame.columns]
    return frame


def load_expression(default_entries_only: bool = True) -> pd.DataFrame:
    """Log-TPM expression, one row per cell line."""
    return read_profile_matrix(paths.EXPRESSION, default_entries_only)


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
