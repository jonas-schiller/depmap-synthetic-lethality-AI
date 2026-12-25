"""Report what is in data/external/, before any modelling: python scripts/inspect_data.py

Prints each file's size, shape and first few row and column labels, so the
loaders in src/depmap_synthetic_lethality_ai/data.py can be checked against the real files.
"""

import pandas as pd

from depmap_synthetic_lethality_ai import paths

FILES = [
    paths.GENE_EFFECT,
    paths.EXPRESSION,
    paths.MUTATIONS,
    paths.MODEL_METADATA,
    paths.COMMON_ESSENTIALS,
    paths.CONFOUNDERS,
    paths.SUBTYPES,
]


def main() -> None:
    for path in FILES:
        if not path.exists():
            print(f"{path.name}: MISSING")
            continue
        header = pd.read_csv(path, nrows=5)
        with path.open(encoding="utf-8") as handle:
            n_rows = sum(1 for _ in handle) - 1
        print(
            f"{path.name}: {path.stat().st_size / 1e6:.1f} MB, "
            f"{n_rows} rows x {len(header.columns)} columns"
        )
        print(f"  first columns: {list(header.columns[:4])}")
        print(f"  first row labels: {list(header.iloc[:3, 0])}")


if __name__ == "__main__":
    main()
