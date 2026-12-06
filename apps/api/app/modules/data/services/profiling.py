"""Profiling Agent: profile a dataset → QualityReport (WBS 3.2.2 · Member 3).

Deterministic Python, no LLM (plan section 13.3). Steps:
  1. infer a ColumnType per column (number, date, hijri_date, mixed_date, category, id, string)
  2. set aside total rows and repeated rows, so every other count is about real data rows
  3. run the rules library's detectors and turn their results into DataQualityIssue rows
  4. score the dataset with quality_score.score (prototype formula, not NDMO certification)

Counts in each issue are AFFECTED ROWS (contract field affectedRows); the score uses cells.
Demo A is the acceptance test: every issue type and count equals the answer key
(data/demo_a/er_visits_errors.csv). Schema checks (pandera) are in services/validation.py and the
downloadable HTML report in services/report_html.py (ydata-profiling when installed).
Profiling Agent events go through stubs.emit until core.events (shared release 0.3).
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from .. import stubs
from ..rules import aggregate_rows, duplicates, hospitals, missing_values, pii, regions
from ..rules.arabic_normalization import normalize_column
from ..rules.digits import has_arabic_digits, parse_number, parse_percent, to_western_digits
from ..rules.hijri import split_date
from ..rules.types import is_blank
from ..schemas import DataQualityIssue, QualityReport
from . import quality_score

DATA = Path(__file__).resolve().parents[4] / "data"
DATASET_FILES = {"ds_er_visits": DATA / "demo_a" / "er_visits_raw.csv"}

# Q09 (module README): the 8 Saudi types; duplicate and type_mismatch are generic.
SAUDI_ISSUE_TYPES = ("mixed_calendar", "arabic_indic_digits", "region_name_variant", "hospital_name_variant",
                     "arabic_normalization", "aggregate_row", "missing_as_text", "pii")

ISSUE_INFO = {  # type: (severity, dimension, recommended fix)
    "mixed_calendar": ("high", "validity", "Convert Hijri and day-first dates to ISO (Umm al-Qura)."),
    "arabic_indic_digits": ("medium", "validity", "Convert Arabic-Indic digits to Western digits."),
    "region_name_variant": ("medium", "consistency", "Map region spellings to the 13 official regions."),
    "hospital_name_variant": ("high", "consistency", "Map hospital names to hospital_id from the directory."),
    "arabic_normalization": ("low", "consistency", "Normalize أ/إ/ا, ة/ه, ى/ي before matching."),
    "aggregate_row": ("critical", "validity", "Remove total rows (المجموع / Total / الإجمالي)."),
    "missing_as_text": ("high", "completeness", "Convert '-', 'لا يوجد', 'N/A' to null; ask about 0."),
    "pii": ("critical", "validity", "Mask names and mobile numbers before any LLM call."),
    "duplicate": ("medium", "uniqueness", "Remove exact duplicate rows."),
    "type_mismatch": ("low", "validity", "Remove thousands separators and % signs before casting to numbers."),
}

MIN_ROWS = 30
MAX_STATS_COLUMNS = 50
MATCH_SHARE = 0.8   # share of values that must match regions / hospitals for the column to be one
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_ARABIC = re.compile("[\u0600-\u06FF]")


@dataclass
class DetectedIssue:
    type: str
    rows: set[int] = field(default_factory=set)
    cells: int = 0
    examples: list[str] = field(default_factory=list)
    columns: Counter = field(default_factory=Counter)

    def add(self, row: int, column: str | None, value: str) -> None:
        self.rows.add(row)
        self.cells += 1
        if column is not None:
            self.columns[column] += 1
        if value and value not in self.examples and len(self.examples) < 3:
            self.examples.append(value)

    @property
    def column(self) -> str | None:
        return self.columns.most_common(1)[0][0] if self.columns else None


# ------------------------------------------------------------------ column types

def infer_column_type(series: pd.Series, name: str = "") -> str:
    """ColumnType of a column, from its non-blank values."""
    values = [str(v) for v in series if not is_blank(v)]
    if not values:
        return "string"
    n = len(values)
    dates = [split_date(to_western_digits(v)) for v in values]
    dated = [d for d in dates if d is not None]
    if len(dated) >= 0.8 * n:
        iso = sum(bool(_ISO.match(to_western_digits(v))) for v in values)
        hijri = sum(1300 <= d[0] <= 1500 for d in dated)
        if iso == n:
            return "date"
        if hijri == len(dated):
            return "hijri_date"
        return "mixed_date"
    numbers = sum(parse_number(v) is not None or parse_percent(v) is not None or missing_values.is_missing_token(v)
                  for v in values)
    if numbers >= 0.8 * n:
        return "number"
    distinct = len(set(values))
    if re.search(r"(^|_)id$", name.lower()) and distinct == n:
        return "id"
    if distinct <= max(50, 0.05 * n):
        return "category"
    return "string"


def column_types(df: pd.DataFrame) -> dict[str, str]:
    """ColumnType per column. Personal-data columns are "string": a mobile is not a number to sum."""
    personal = pii.pii_columns(df)
    return {c: "string" if c in personal else infer_column_type(df[c], str(c)) for c in df.columns}


# ------------------------------------------------------------------ detection

def _suspicious_zero_columns(df: pd.DataFrame, types: dict[str, str]) -> list[str]:
    """Number columns where 0 looks like 'missing': rare (< 5%) and far below the other values."""
    out = []
    for col, t in types.items():
        if t != "number":
            continue
        nums = [parse_number(v) for v in df[col]]
        nums = [x for x in nums if x is not None]
        zeros = sum(x == 0 for x in nums)
        positive = sorted(x for x in nums if x > 0)
        if zeros and positive and zeros / len(nums) < 0.05 and positive[len(positive) // 100] >= 3:
            out.append(col)
    return out


def _match_share(values: list[str], match) -> float:
    return sum(match(v) for v in values) / len(values) if values else 0.0


def detect_issues(df: pd.DataFrame, directory: pd.DataFrame | None = None,
                  types: dict[str, str] | None = None) -> list[DetectedIssue]:
    """All issues in a table, with affected rows, cells and examples. `df` is not modified."""
    found: dict[str, DetectedIssue] = {}

    def issue(t: str) -> DetectedIssue:
        if t not in found:
            found[t] = DetectedIssue(t)
        return found[t]

    agg_rows = aggregate_rows.detect_aggregate_rows(df)
    for i in agg_rows:
        label = next(str(v) for v in df.loc[i] if aggregate_rows.is_total_label(v))
        issue("aggregate_row").add(i, None, label)
    no_totals = df.drop(index=agg_rows)
    dup_rows = [i for g in duplicates.detect_duplicates(no_totals) for i in g[1:]]
    for i in dup_rows:
        issue("duplicate").add(i, None, "")
    body = no_totals.drop(index=dup_rows)
    types = types or column_types(body)
    personal = set(pii.pii_columns(body))

    for col in body.columns:
        t = types.get(col, "string")
        values = [(int(i), str(v)) for i, v in body[col].items() if not is_blank(v)]
        for i, v in values:
            shown = "•••" if col in personal else v   # examples never quote personal data
            if has_arabic_digits(v):
                issue("arabic_indic_digits").add(i, col, shown)
            if missing_values.is_missing_token(v):
                issue("missing_as_text").add(i, col, shown)
            w = to_western_digits(v).strip()
            if t in ("hijri_date", "mixed_date") and not _ISO.match(w) and split_date(w) is not None:
                issue("mixed_calendar").add(i, col, shown)
            if t == "number" and (("," in w and parse_number(w) is not None) or parse_percent(w) is not None):
                issue("type_mismatch").add(i, col, shown)
        if t not in ("category", "string") or col in personal:
            continue
        texts = [v for _, v in values]
        if t == "string":   # free text with many distinct values: only spelling variants are checked
            for c in normalize_column(body, col):
                issue("arabic_normalization").add(c.row, col, c.before)
            continue
        if regions.uses_sectors(texts):
            continue
        if _match_share(texts, lambda v: regions.match_region(v).score >= regions.AUTO) >= MATCH_SHARE:
            # The official name in the column's main language is correct; anything else is a variant.
            arabic = sum(bool(_ARABIC.search(v)) for v in texts) > len(texts) / 2
            for i, v in values:
                m = regions.match_region(v)
                official = (m.region.name_ar if arabic else m.region.name_en) if m.region else None
                if m.region and m.score >= regions.AUTO and v != official:
                    issue("region_name_variant").add(i, col, v)
                elif m.region and m.score < regions.AUTO:   # a city or a close spelling in a region column
                    issue("region_name_variant").add(i, col, v)
        elif _hospital_column(texts, directory):
            _hospital_issues(values, col, directory, issue)
        else:
            for c in normalize_column(body, col):
                issue("arabic_normalization").add(c.row, col, c.before)

    for col in _suspicious_zero_columns(body, types):
        for i in missing_values.ambiguous_zeros(body, col):
            issue("missing_as_text").add(i, col, str(body.at[i, col]))

    for f in pii.detect_pii(body):
        it = issue("pii")
        it.add(f.row, f.column, "")
    if "pii" in found:
        found["pii"].examples = ["•••"]
    return list(found.values())


def _hospital_column(texts: list[str], directory: pd.DataFrame | None) -> bool:
    index = hospitals._Index(directory if directory is not None else hospitals.default_directory())
    distinct = Counter(texts)
    hits = sum(n for v, n in distinct.items() if hospitals.match_hospital(v, _index=index).hospital_id is not None)
    return hits / len(texts) >= MATCH_SHARE if texts else False


def _hospital_issues(values, col, directory, issue) -> None:
    """Spelling variants of a directory name → arabic_normalization.
    Other ways of naming a hospital (codes, the other language) than this file's usual one →
    hospital_name_variant."""
    index = hospitals._Index(directory if directory is not None else hospitals.default_directory())
    names = {r["hospital_id"]: {r.get("name_en", ""), r.get("name_ar", ""), r["hospital_id"]}
             for _, r in index.rows.iterrows()}
    cache = {v: hospitals.match_hospital(v, _index=index) for v in {v for _, v in values}}
    matched = [(i, v, cache[v]) for i, v in values]
    usual: dict[str, Counter] = defaultdict(Counter)
    for _, v, m in matched:
        if m.hospital_id:
            usual[m.hospital_id][v] += 1
    for i, v, m in matched:
        if not m.hospital_id:
            continue
        if m.method == "exact" and v not in names.get(m.hospital_id, set()):
            issue("arabic_normalization").add(i, col, v)
        elif v != usual[m.hospital_id].most_common(1)[0][0]:
            issue("hospital_name_variant").add(i, col, v)


# ------------------------------------------------------------------ report

def profile_warnings(df: pd.DataFrame) -> list[str]:
    """INSUFFICIENT_DATA when there is too little to profile reliably."""
    return ["INSUFFICIENT_DATA"] if len(df) < MIN_ROWS or df.shape[1] < 2 else []


def profile_frame(df: pd.DataFrame, dataset_id: str, directory: pd.DataFrame | None = None,
                  origin: str = "computed", detected: list[DetectedIssue] | None = None,
                  project_id: str | None = None) -> QualityReport:
    """QualityReport for a table. ValueError("EMPTY_DATASET") when there is nothing to score.

    `detected`: issues already found by detect_issues (the cleaning engine passes them, so the
    table is scanned once).
    `project_id`: the project the Profiling Agent events belong to (the activity drawer is per
    project). None = an internal re-score (quality after cleaning, report): no events.
    """
    if df.empty or df.shape[1] == 0:
        raise ValueError("EMPTY_DATASET")
    if project_id:
        stubs.emit(project_id, "profiling", "profiling started", dataset=dataset_id, rows=len(df),
                   columns=df.shape[1])
    types = column_types(df)
    if detected is None:
        detected = detect_issues(df, directory, types)
    empty = int(sum(is_blank(v) for col in df.columns for v in df[col]))
    total, dims, weights = quality_score.score(len(df), df.shape[1], detected, types, empty_cells=empty)
    order = list(ISSUE_INFO)
    issues = []
    for n, d in enumerate(sorted(detected, key=lambda x: order.index(x.type)), start=1):
        severity, dimension, fix = ISSUE_INFO[d.type]
        column = None if d.type in ("aggregate_row", "duplicate") else d.column
        issues.append(DataQualityIssue(
            id=f"iss_{n:02d}", dataset_id=dataset_id, column=column, type=d.type, severity=severity,
            dimension=dimension, affected_rows=len(d.rows), examples=d.examples or ["(whole row)"],
            recommended_fix=fix, origin=origin))
    missing = empty + sum(d.cells for d in detected if d.type == "missing_as_text")
    invalid = sum(d.cells for d in detected if d.type in quality_score.VALIDITY)
    dup = sum(d.cells for d in detected if d.type == "duplicate")
    report = QualityReport(dataset_id=dataset_id, score=total, dimension_scores=dims, weights=weights,
                           rows=len(df), columns=df.shape[1], missing_cells=missing, duplicate_rows=dup,
                           invalid_values=invalid, issues=issues, origin=origin)
    if project_id:
        stubs.emit(project_id, "profiling", "profiling finished", dataset=dataset_id, score=total,
                   issues=len(issues))
    return report


def read_table(path: str | Path) -> pd.DataFrame:
    """CSV or Excel as text, rows numbered from 1 (row 1 = first data row, like Demo A's row_id)."""
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path, dtype=str, keep_default_na=False)
    else:
        df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.index = range(1, len(df) + 1)
    return df


def profile(dataset_id: str, project_id: str | None = None) -> QualityReport:
    """Interface from the plan: profile(dataset_id) -> QualityReport (events go to project_id)."""
    if dataset_id not in DATASET_FILES:
        raise KeyError(dataset_id)
    return profile_frame(read_table(DATASET_FILES[dataset_id]), dataset_id, project_id=project_id)


def eda(df: pd.DataFrame) -> dict:
    """EDA numbers for /quality: missing by column, describe for numbers, top values for categories."""
    types = column_types(df)
    out: dict = {"missing_by_column": {}, "numbers": {}, "categories": {}}
    for col in list(df.columns)[:MAX_STATS_COLUMNS]:
        values = df[col]
        out["missing_by_column"][col] = int(sum(is_blank(v) or missing_values.is_missing_token(v) for v in values))
        if types[col] == "number":
            nums = pd.Series([parse_number(v) for v in values], dtype="float64").dropna()
            out["numbers"][col] = {k: round(float(x), 2) for k, x in nums.describe().items()}
        elif types[col] == "category":
            out["categories"][col] = {str(k): int(n) for k, n in values.value_counts().head(10).items()}
    return out


def html_report(df: pd.DataFrame, path: str | Path) -> Path | None:
    """ydata-profiling HTML report, or None when the library is not installed (report still works)."""
    try:
        from ydata_profiling import ProfileReport
    except ImportError:
        return None
    ProfileReport(df, minimal=True, title="Tali'a data profile").to_file(path)
    return Path(path)
