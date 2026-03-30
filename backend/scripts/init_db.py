#!/usr/bin/env python3
"""Create SQLite tables (same as app startup). Run from repo root: python backend/scripts/init_db.py"""

import sys
from pathlib import Path

# Allow `python backend/scripts/init_db.py` from repo root
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import ensure_data_dir  # noqa: E402
from app.database import Base, engine  # noqa: E402


def main() -> None:
    ensure_data_dir()
    Base.metadata.create_all(bind=engine)
    print("Database initialized:", engine.url)


if __name__ == "__main__":
    main()
