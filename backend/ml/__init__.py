"""Shared paths and defaults for backend ML pipeline."""

from __future__ import annotations

from pathlib import Path

ML_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = ML_DIR / "data_lake.db"


def resolve_ml_data_db_path(db_path: str | Path | None) -> Path:
    """
    Resolve SQLite paths under backend/ml regardless of process cwd.
    - None / empty -> backend/ml/data_lake_v2.db
    - Absolute -> unchanged
    - Relative starting with ml/ -> strip that prefix and join under ML_DIR
    - Other relative names -> ML_DIR / name
    """
    if db_path is None:
        return (ML_DIR / "data_lake_v2.db").resolve()
    s = str(db_path).strip()
    if not s:
        return (ML_DIR / "data_lake_v2.db").resolve()
    p = Path(s)
    if p.is_absolute():
        return p.resolve()
    posix = p.as_posix()
    if posix.startswith("ml/"):
        return (ML_DIR / posix[len("ml/") :]).resolve()
    return (ML_DIR / p).resolve()


__all__ = ["ML_DIR", "DEFAULT_DB_PATH", "resolve_ml_data_db_path"]
