"""Data module tests never touch the developer's database or storage folder.

The router and stubs call core storage, events and approvals. Here they get an empty in-memory
SQLite database (no tables) and a temporary STORAGE_DIR, so the core calls fail and the module
falls back to its in-memory behaviour, the same as the tests had before the core swap.
Session-scoped, because module-scoped fixtures (e.g. the planned Demo A session) emit events too.
"""
import pytest


@pytest.fixture(scope="session", autouse=True)
def _isolated_core(tmp_path_factory):
    from app.core.config import get_settings
    from app.core.db import get_engine

    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DATABASE_URL", "sqlite://")
        mp.setenv("STORAGE_DIR", str(tmp_path_factory.mktemp("storage")))
        get_settings.cache_clear()
        get_engine.cache_clear()
        yield
        get_engine().dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()
