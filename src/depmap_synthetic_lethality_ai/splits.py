"""Splitting by cell line.

Every gene of a cell line must sit on the same side of a split. Splitting
gene-line pairs at random would let the model see the line it is tested on.
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import KFold

SEED = 42


def split_cell_lines(
    cell_lines: pd.Index, test_size: float = 0.2, seed: int = SEED
) -> tuple[pd.Index, pd.Index]:
    """Hold out whole cell lines. The test set is used once, at the very end."""
    shuffled = pd.Index(np.random.default_rng(seed).permutation(np.asarray(cell_lines)))
    n_test = max(1, round(len(shuffled) * test_size))
    return shuffled[n_test:], shuffled[:n_test]


def cell_line_folds(cell_lines: pd.Index, n_splits: int = 5, seed: int = SEED):
    """Yield (train lines, validation lines) for cross-validation over cell lines."""
    splitter = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
    lines = np.asarray(cell_lines)
    for train_index, test_index in splitter.split(lines):
        yield pd.Index(lines[train_index]), pd.Index(lines[test_index])
