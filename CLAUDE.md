# Project instructions

## Goal
Predict how much a given gene's knockout harms a given cancer cell line (CRISPR gene effect),
from that line's molecular profile alone (expression, damaging mutations). Data: DepMap Public
26Q3, downloaded into `data/external/`, never committed.

The point is to beat the project's own baseline, because the obvious signal swamps the
interesting one:
1. Common essential genes are dropped from the targets; they are trivially predictable.
2. The baseline is the mean dependency within the line's `OncotreeLineage`. Finer groupings
   (primary disease, Oncotree subtype, subtype matrix with a minimum group size) were all
   measured and score worse; do not reintroduce them as baselines. Subtype membership is a
   feature, not a grouping.
3. Success is **per-gene improvement over that baseline**, never a correlation pooled across
   genes. Most genes will not improve, and saying so is the honest result.
4. Genes that improve are regressed against `CRISPRConfounders` (screen quality, library,
   growth pattern) to check the signal is not an artefact of the screen.

The deliverable is a short, defensible list of genes with real improvement and the features
driving each, not a high aggregate score.

## Working with the user
- The user knows R best and is learning agentic coding. Explain important Python and design choices briefly.
- For anything larger than a small fix, propose a plan and wait for approval before editing.
- Work in small steps, each reviewable as one diff.
- Commit or push only when asked.

## Structure
- `data/external/`: downloaded public data, never edited. Not committed.
- `data/internal/`: data made by our code; trained models go in `data/internal/models/`. Not committed.
- `scripts/`: numbered Jupyter notebooks (`NN_name.ipynb`), run cell by cell. They call
  reusable functions from `src/depmap_synthetic_lethality_ai/`; logic worth testing moves into
  the package, so notebooks stay thin and the tests stay meaningful.
- `plots/`: figures made by scripts. Committed, so keep files small.
- Data flows one way: external -> scripts -> internal -> plots.

## Commands
- Set up: `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`
- Test: `.venv/bin/pytest`
- Lint: `.venv/bin/ruff check .`
- Notebooks: open `scripts/01_inspect_data.ipynb` or `scripts/02_baseline.ipynb` in VS Code
  and pick the `.venv` kernel.
- Run a notebook headlessly (needs `JUPYTER_DATA_DIR` set to a writable path in this sandbox):
  `.venv/bin/jupytext --to py:percent --output - scripts/02_baseline.ipynb | .venv/bin/python -`

Run tests and lint before calling a change done, and report the real output.

## Modelling rules
- Always compare against a trivial baseline.
- Fit all preprocessing inside a scikit-learn `Pipeline` to avoid data leakage.
- Choose models by cross-validation on training data. Use the test set once, at the end.
- **Split by whole cell line, never by gene-line pair.** A line in both train and test leaks.
- Fix random seeds. Never invent or hand-edit results.

## Data
- Never commit datasets or trained models. Trained models go in `data/internal/models/`.
- Expression and mutation matrices have one row per sequencing profile. Keep only
  `IsDefaultEntryForModel == "Yes"` (strings, never `astype(bool)`) and index by `ModelID`.
- Parse the `SYMBOL (entrez)` column format before matching genes across files.
- The data is CC BY 4.0 and the code is MIT. Keep them separate; see `DATA_LICENSE.md`, and
  keep its attribution, changes statement and disclaimers accurate when the analysis changes.
- Do not state a DOI, citation or licence detail that has not been read from the source.
