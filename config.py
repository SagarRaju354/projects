import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("COGNIPLAN_DATA_DIR", BASE_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Database
DB_PATH = DATA_DIR / "study_planner.db"
DATABASE_URL = f"sqlite:///{DB_PATH}"

# AI Provider Settings
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
DEFAULT_AI_PROVIDER = os.environ.get("DEFAULT_AI_PROVIDER", "auto")  # "gemini", "openai", "offline", or "auto"

# Planner Defaults
DEFAULT_DAILY_STUDY_HOURS = 3.0
MAX_DAILY_STUDY_HOURS = 8.0
MIN_SESSION_MINUTES = 25
MAX_SESSION_MINUTES = 90
DEFAULT_POMODORO_WORK_MIN = 25
DEFAULT_POMODORO_BREAK_MIN = 5
DEFAULT_POMODORO_LONG_BREAK_MIN = 15

# Spaced Repetition Default Parameters (SM-2 Algorithm)
SM2_INITIAL_EASE_FACTOR = 2.5
SM2_MIN_EASE_FACTOR = 1.3
