"""Tests for the trap that the real files sprang: one row per sequencing profile,
and a Yes/No flag that must never be read as a boolean.
"""

import pandas as pd
import pytest

from depmap_synthetic_lethality_ai.data import read_profile_matrix

ROWS = [
    # SequencingID, ModelID, IsDefaultEntryForModel, BRCA1 (672), TP53 (7157)
    ("CDS-1", "ACH-000001", "Yes", 1.0, 0.0),
    ("CDS-2", "ACH-000001", "No", 9.9, 9.9),
    ("CDS-3", "ACH-000002", "Yes", 2.0, 0.5),
]
COLUMNS = ["SequencingID", "ModelID", "IsDefaultEntryForModel", "BRCA1 (672)", "TP53 (7157)"]


@pytest.fixture
def matrix_file(tmp_path):
    path = tmp_path / "OmicsLike.csv"
    pd.DataFrame(ROWS, columns=COLUMNS).to_csv(path, index=True)
    return path


def test_only_default_rows_are_kept(matrix_file):
    frame = read_profile_matrix(matrix_file)
    assert list(frame.index) == ["ACH-000001", "ACH-000002"]
    assert frame.loc["ACH-000001", "BRCA1"] == 1.0  # the "No" row would give 9.9


def test_metadata_columns_do_not_survive_as_genes(matrix_file):
    frame = read_profile_matrix(matrix_file)
    assert list(frame.columns) == ["BRCA1", "TP53"]


def test_unfiltered_read_still_exposes_the_duplicate(matrix_file):
    with pytest.raises(ValueError, match="repeated cell lines"):
        read_profile_matrix(matrix_file, default_entries_only=False)


def test_missing_flag_column_fails_loudly(tmp_path):
    path = tmp_path / "NoFlag.csv"
    pd.DataFrame(
        [("ACH-000001", 1.0)], columns=["ModelID", "BRCA1 (672)"]
    ).to_csv(path, index=True)
    with pytest.raises(KeyError, match="IsDefaultEntryForModel"):
        read_profile_matrix(path)


def test_unknown_non_gene_column_fails_loudly(tmp_path):
    path = tmp_path / "Extra.csv"
    pd.DataFrame(
        [("ACH-000001", "Yes", 1.0, "surprise")],
        columns=["ModelID", "IsDefaultEntryForModel", "BRCA1 (672)", "NewColumn"],
    ).to_csv(path, index=True)
    with pytest.raises(ValueError, match="neither genes nor known metadata"):
        read_profile_matrix(path)
