import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Vercel's deployed code directory is read-only. Runtime state belongs in /tmp.
RUNTIME_ROOT = Path("/tmp/ml-sentiment-lab") if os.getenv("VERCEL") else ROOT
DATA_DIR = RUNTIME_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
DEMO_DIR = DATA_DIR / "demo"
MODELS_DIR = RUNTIME_ROOT / "models"
VERSIONS_DIR = MODELS_DIR / "versions"
RUNTIME_DIR = RUNTIME_ROOT / "runtime"
LOG_DIR = RUNTIME_ROOT / "logs"
FRONTEND_DIR = ROOT / "frontend"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
RANDOM_STATE = 42

def ensure_directories() -> None:
    for directory in (RAW_DIR, DEMO_DIR, MODELS_DIR, VERSIONS_DIR, RUNTIME_DIR, LOG_DIR, RUNTIME_ROOT / "reports" / "metrics"):
        directory.mkdir(parents=True, exist_ok=True)
