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
        mp.setenv("TALIA_DATA_STATE", "off")   # saved decisions off: every test starts clean
        get_settings.cache_clear()
        get_engine.cache_clear()
        yield
        get_engine().dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()


@pytest.fixture()
def core_db(tmp_path):
    """A real core database (SQLite file, every table created) for one test. Yields a function that
    adds a project: add_project(id, demo=None). Restores the empty database afterwards."""
    from sqlmodel import Session

    from app.core.config import get_settings
    from app.core.db import ProjectRow, create_all, get_engine

    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'talia.db').as_posix()}")
        mp.setenv("STORAGE_DIR", str(tmp_path / "storage"))
        get_settings.cache_clear()
        get_engine.cache_clear()
        create_all()

        def add_project(project_id: str, demo: str | None = None) -> str:
            with Session(get_engine()) as s:
                stages = dict.fromkeys(("interview", "problem", "data", "quality", "cleaning", "integration",
                                        "feasibility", "report"), "not_started")
                stages.update(interview="done", problem="done")
                s.add(ProjectRow(id=project_id, name=project_id, organization="MoH", industry="health",
                                 initial_problem="p", desired_outcome="o", status="data_preparation",
                                 current_stage="data", stages=stages, demo=demo))
                s.commit()
            return project_id

        yield add_project
        get_engine().dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()
