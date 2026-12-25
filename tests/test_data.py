import pandas as pd

from depmap_synthetic_lethality_ai.data import drop_common_essentials, parse_gene_column


def test_gene_column_is_reduced_to_its_symbol():
    assert parse_gene_column("BRCA1 (672)") == "BRCA1"


def test_column_in_another_format_is_left_alone():
    assert parse_gene_column("ModelID") == "ModelID"
    assert parse_gene_column("BRCA1") == "BRCA1"


def test_common_essentials_are_dropped_and_others_kept():
    gene_effect = pd.DataFrame({"BRCA1": [-0.1], "RPL5": [-1.8]}, index=["ACH-1"])
    remaining = drop_common_essentials(gene_effect, ["RPL5", "NOT_SCREENED"])
    assert list(remaining.columns) == ["BRCA1"]


def test_gene_column_with_an_unknown_id_is_still_parsed():
    # DepMap writes "(Unknown)" instead of an Entrez id for some genes.
    assert parse_gene_column("RSC1A1 (Unknown)") == "RSC1A1"
