import os
from pathlib import Path

STORAGE_DIR = Path(os.getenv("STORAGE_DIR", "./storage")).resolve()
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

UPLOADS_DIR = STORAGE_DIR / "uploads"
GEN_DIR = STORAGE_DIR / "generated"
for d in (UPLOADS_DIR, GEN_DIR):
    d.mkdir(parents=True, exist_ok=True)
