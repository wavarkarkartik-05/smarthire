"""Central place for settings. Change a value here and the whole app follows."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "smarthire.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"

# How many jobs to recommend.
TOP_N_JOBS = 5

# Final match score = SKILL_WEIGHT * skill coverage + TEXT_WEIGHT * TF-IDF similarity.
# The two weights must add up to 1.0.
SKILL_WEIGHT = 0.7
TEXT_WEIGHT = 0.3
