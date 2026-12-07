"""Root pytest guard for every test (core and modules): never read apps/api/.env, never go live.

A developer's .env may hold a real ANTHROPIC_API_KEY; without this guard a test could make paid
calls or behave differently on one laptop than in CI. Tests that need live-mode behaviour set the
variables themselves (with fake clients).
"""

import os
import tempfile
from pathlib import Path

import pytest

# Watch Me Work reads these at import time: tests never touch a developer's workflows or files.
_wmw = Path(tempfile.mkdtemp(prefix="talia-wmw-tests-"))
os.environ["WMW_DB_URL"] = f"sqlite:///{(_wmw / 'wmw.db').as_posix()}"
os.environ["WMW_STORAGE_DIR"] = str(_wmw / "files")


@pytest.fixture(autouse=True)
def _isolate_from_local_env(monkeypatch):
    from app.core.config import Settings, get_settings

    monkeypatch.setitem(Settings.model_config, "env_file", None)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("E2B_API_KEY", raising=False)
    monkeypatch.setenv("LLM_MODE", "mock")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
