import pandas as pd

from depmap_synthetic_lethality_ai.splits import cell_line_folds, split_cell_lines

LINES = pd.Index([f"ACH-{i:03d}" for i in range(20)])


def test_split_covers_every_line_exactly_once():
    train, test = split_cell_lines(LINES)
    assert set(train).isdisjoint(test)
    assert set(train) | set(test) == set(LINES)


def test_split_is_reproducible_but_seed_dependent():
    assert list(split_cell_lines(LINES)[1]) == list(split_cell_lines(LINES)[1])
    assert list(split_cell_lines(LINES, seed=1)[1]) != list(split_cell_lines(LINES, seed=2)[1])


def test_every_line_is_validated_once_across_folds():
    validated = [line for _, valid in cell_line_folds(LINES) for line in valid]
    assert sorted(validated) == sorted(LINES)


def test_folds_never_share_a_line_between_train_and_validation():
    for train, valid in cell_line_folds(LINES):
        assert set(train).isdisjoint(valid)
