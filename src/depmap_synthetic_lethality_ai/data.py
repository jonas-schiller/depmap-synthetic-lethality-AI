"""The two DepMap reads that are easy to get silently wrong.

Everything else (`Model.csv`, `CRISPRConfounders.csv`, `SubtypeMatrix.csv`) is a
plain `pd.read_csv(..., index_col=0)` and belongs in the notebook that uses it.

Confirmed against the DepMap Public 26Q3 files on 2026-12-25: CRISPRGeneEffect is
indexed by ModelID, the expression and mutation matrices are not.
"""

import re
from pathlib import Path

import pandas as pd

from depmap_synthetic_lethality_ai import paths

# The id is usually an Entrez number, but DepMap also writes "(Unknown)" for some genes.
GENE_COLUMN = re.compile(r"^(?P<symbol>[^ ]+) \((?P<entrez>[^)]+)\)$")

PROFILE_METADATA_COLUMNS = (
    "SequencingID",
    "ModelConditionID",
    "ModelID",
    "IsDefaultEntryForModel",
    "IsDefaultEntryForMC",
)


def parse_gene_column(column: str) -> str:
    """Turn DepMap's 'SYMBOL (entrez)' column name into the bare symbol.

    A name in another format is returned unchanged, so a stray metadata column
    does not silently become a gene.
    """
    match = GENE_COLUMN.match(column)
    return match.group("symbol") if match else column


def load_gene_effect() -> pd.DataFrame:
    """CRISPR gene effect, cell lines x genes. Lower means the knockout hurt more."""
    frame = pd.read_csv(paths.require(paths.GENE_EFFECT), index_col=0)
    frame.index.name = "ModelID"
    frame.columns = [parse_gene_column(c) for c in frame.columns]
    return frame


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


def load_mutations(default_entries_only: bool = True) -> pd.DataFrame:
    """Damaging mutation calls per gene (0, 1 or 2), one row per cell line."""
    return read_profile_matrix(paths.MUTATIONS, default_entries_only)
