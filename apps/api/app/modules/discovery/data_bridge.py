from pathlib import Path

import pandas as pd

from app.modules.discovery import demo_data

try:
    from app.modules.data.public import get_clean_dataset as data_get_clean_dataset
except ImportError:
    data_get_clean_dataset = None

try:
    from app.modules.data.public import get_summary as data_get_summary
except ImportError:
    data_get_summary = None

DEMO_FILES = {"A": demo_data.DEMO_A_FILE, "C": demo_data.DEMO_C_FILE}


class LoadedDataset:
    def __init__(self, frame, source, path):
        self.frame = frame
        self.source = source
        self.path = path


def read_table(path):
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path)
    return pd.read_csv(path, encoding="utf-8-sig")


def data_module_path(project_id):
    if data_get_clean_dataset is None:
        return None
    try:
        path = data_get_clean_dataset(project_id)
    except Exception:
        return None
    if path is None or not Path(path).exists():
        return None
    return Path(path)


def is_demo_a_fallback(path):
    return path.name == "er_visits_model_ready.csv" and path.parent.name == "demo_a"


def own_data_path(project_id, demo=None):
    path = data_module_path(project_id)
    if path is not None and is_demo_a_fallback(path) and demo != "A":
        return None
    return path


def load_dataset(project_id, demo=None):
    path = own_data_path(project_id, demo)
    if path is not None:
        return LoadedDataset(read_table(path), "data_module", path)
    fixture = DEMO_FILES.get(demo or "")
    if fixture is not None and fixture.exists():
        return LoadedDataset(read_table(fixture), "stand_in", fixture)
    return None


def has_data_module():
    return data_get_clean_dataset is not None


def get_data_summary(project_id, demo=None):
    if data_get_summary is None:
        return None
    path = data_module_path(project_id)
    if path is not None and is_demo_a_fallback(path) and demo != "A":
        return None
    try:
        return data_get_summary(project_id)
    except Exception:
        return None
