"""Load backend/.env and repo-root/.env before code that reads os.environ (e.g. pykrx KRX_ID)."""

from __future__ import annotations

from pathlib import Path


def load_repo_dotenv() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    backend_dir = Path(__file__).resolve().parent
    repo_dir = backend_dir.parent
    load_dotenv(backend_dir / ".env", override=False)
    root_env = repo_dir / ".env"
    if root_env.is_file():
        load_dotenv(root_env, override=False)
