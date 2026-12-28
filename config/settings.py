"""Application settings."""

from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "database" / "evaluation.db"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
