# depmap-synthetic-lethality-AI

Predicting cancer cell line gene dependency from molecular profiles, with Python and
scikit-learn. Developed with Claude Code.

**Status:** scaffold. The code is in place and tested; the DepMap files are not yet downloaded,
so no results exist yet.

## The question

Given a cancer cell line's expression and damaging mutations, how much does knocking out a
given gene harm it? Gene–cell-line pairs with a reliable dependency are candidate drug targets
for tumours carrying that profile, the logic behind PARP inhibitors in BRCA-mutant cancer.

The difficulty is that the obvious signal swamps the interesting one. Dependency is largely set
by tissue of origin, and a few thousand genes are essential in every line, so a model that has
learnt no biology can still show an impressive pooled correlation. This project is therefore
built around defeating its own baseline:

1. Drop inferred common essential genes from the targets.
2. Baseline: mean dependency within the line's lineage, then within its subtype.
3. Train on expression and mutations, holding out **whole cell lines**.
4. Report **per-gene** improvement over the baseline. Most genes will not improve.
5. Regress improving genes against `CRISPRConfounders` to rule out screen quality, library and
   growth pattern.

The result is a short list of genes with real improvement and the features driving each.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Use

The scripts are in the `# %%` cell format: open one in VS Code and press Shift+Enter to run
a chunk at a time, or run it top to bottom as a plain script.

```bash
.venv/bin/python scripts/01_inspect_data.py   # check what was downloaded
.venv/bin/python scripts/02_baseline.py       # lineage and subtype baselines
.venv/bin/pytest                           # tests (run without the data)
```

## Structure

| Folder | Contents | In git |
|---|---|---|
| `data/external/` | Downloaded public data, never edited | No |
| `data/internal/` | Data made by our code, and trained models in `models/` | No |
| `scripts/` | Steps to run | Yes |
| `src/depmap_synthetic_lethality_ai/` | Reusable functions | Yes |
| `plots/` | Figures | Yes |
| `tests/` | Automated checks | Yes |

## Data

DepMap Public 26Q3, CC BY 4.0. Download these into `data/external/` from
[depmap.org](https://depmap.org/portal/data_page/?tab=allData):

| File | Role |
|---|---|
| `CRISPRGeneEffect.csv` | Prediction target; lower means the knockout hurt the line more |
| `OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv` | Main features (log-TPM) |
| `OmicsSomaticMutationsMatrixDamaging.csv` | Damaging mutation calls (0/1/2) |
| `Model.csv` | Cell line metadata, including `OncotreeLineage` |
| `CRISPRInferredCommonEssentials.csv` | Genes to exclude from the targets |
| `CRISPRConfounders.csv` | Screen quality, library, growth pattern |
| `SubtypeMatrix.csv` | One-hot subtypes, for the stronger baseline |

## Licences

The code is MIT (`LICENSE`). The DepMap data is CC BY 4.0 and is **not** covered by that
licence; see [`DATA_LICENSE.md`](DATA_LICENSE.md) for attribution, the changes made to the data,
and the retained disclaimers.

**Nothing here is clinical guidance.** All predictions are unvalidated computational output.
