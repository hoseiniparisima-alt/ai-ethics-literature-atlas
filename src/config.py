"""Settings shared by all steps. Change these, not the scripts."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_CLEAN = ROOT / "data" / "clean"
OUTPUTS = ROOT / "outputs"
FIGURES = ROOT / "outputs" / "figures"
for p in (DATA_RAW, DATA_CLEAN, OUTPUTS, FIGURES):
    p.mkdir(parents=True, exist_ok=True)

# Optional: set OPENALEX_MAILTO in your shell to join OpenAlex's "polite pool".
# Kept out of the code so no personal address is committed.
MAILTO = os.environ.get("OPENALEX_MAILTO")

# Which papers to collect
SEARCH_FILTER = (
    'title_and_abstract.search:"AI ethics"|"ethics of artificial intelligence"'
    '|"responsible AI"|"AI fairness"|"algorithmic fairness"'
)
YEAR_FROM, YEAR_TO = 2010, 2025   # complete years only
MAX_PAPERS = None          # None = every matching paper (about 12k); set a number to cap it

# Topic model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
MIN_TOPIC_SIZE = 20
SEED = 42
