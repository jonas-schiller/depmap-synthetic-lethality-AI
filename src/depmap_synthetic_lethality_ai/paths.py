"""Where files live. Nothing outside these folders is read or written."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXTERNAL = ROOT / "data" / "external"
INTERNAL = ROOT / "data" / "internal"
MODELS = INTERNAL / "models"
PLOTS = ROOT / "plots"

# DepMap Public 26Q3 files, as downloaded.
GENE_EFFECT = EXTERNAL / "CRISPRGeneEffect.csv"
EXPRESSION = EXTERNAL / "OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv"
MUTATIONS = EXTERNAL / "OmicsSomaticMutationsMatrixDamaging.csv"
MODEL_METADATA = EXTERNAL / "Model.csv"
COMMON_ESSENTIALS = EXTERNAL / "CRISPRInferredCommonEssentials.csv"
CONFOUNDERS = EXTERNAL / "CRISPRConfounders.csv"
SUBTYPES = EXTERNAL / "SubtypeMatrix.csv"


def require(path: Path) -> Path:
    """Fail with a clear message instead of a confusing pandas error."""
    if not path.exists():
        raise FileNotFoundError(
            f"{path.name} not found in {path.parent}. "
            "Download the DepMap Public 26Q3 files into data/external/ (see README)."
        )
    return path
