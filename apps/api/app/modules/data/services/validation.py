"""Column schemas and their checks (WBS 3.2.2 · Member 3).

The profiler infers a type for every column. From the types this module builds a SCHEMA: what a
clean value of each column must look like. The same schema is checked on the raw file (it shows
what is wrong) and on the cleaned file (it should pass).

  number                 plain Western number ("1243", "4.5"), not negative
  date / hijri / mixed   ISO Gregorian date "2024-06-15"
  region column          one of the 13 official region names
  hospital column        a hospital_id from the directory ("H-0117")
  id                     unique
  personal data          masked ("[MASKED]") or empty
  every column           no text that means "missing" ("-", "لا يوجد", "N/A")

Engine: pandera when it is installed (plan section 13), otherwise the same checks in plain pandas.
Both use the same check functions, so both give the same failures (tested when pandera is there).
pandera is not in apps/api/pyproject.toml yet: Member 1 adds it (shared file).
"""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date

import pandas as pd

from ..rules import hospitals, missing_values, pii, regions
from ..rules.types import is_blank
from . import profiling

CheckFn = Callable[[pd.Series], pd.Series]   # series → True where the value is fine

_NUMBER = re.compile(r"^-?\d+(\.\d+)?$")
_ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
MASK = "[MASKED]"
MAX_EXAMPLES = 3


@dataclass(frozen=True)
class Check:
    name: str
    description: str
    fn: CheckFn


@dataclass
class ColumnSchema:
    column: str
    type: str
    checks: list[Check] = field(default_factory=list)


@dataclass
class CheckResult:
    column: str
    check: str
    description: str
    failures: int
    examples: list[str]


@dataclass
class SchemaReport:
    engine: str                     # pandera | pandas
    columns: list[ColumnSchema]
    results: list[CheckResult]

    @property
    def failed_cells(self) -> int:
        return sum(r.failures for r in self.results)

    @property
    def passed(self) -> bool:
        return self.failed_cells == 0

    def to_dict(self) -> dict:
        return {
            "engine": self.engine,
            "passed": self.passed,
            "failedCells": self.failed_cells,
            "columns": [{"column": c.column, "type": c.type, "checks": [k.name for k in c.checks]}
                        for c in self.columns],
            "results": [{"column": r.column, "check": r.check, "description": r.description,
                         "failures": r.failures, "examples": r.examples} for r in self.results],
        }


# ------------------------------------------------------------------ check functions

def _each(test: Callable[[str], bool]) -> CheckFn:
    """Element check; empty cells always pass (completeness is scored elsewhere)."""
    return lambda s: s.map(lambda v: True if is_blank(v) else bool(test(str(v).strip())))


def _is_number(v: str) -> bool:
    return bool(_NUMBER.match(v))


def _not_negative(v: str) -> bool:
    return not _NUMBER.match(v) or float(v) >= 0


def _is_iso_date(v: str) -> bool:
    m = _ISO.match(v)
    if not m:
        return False
    try:
        date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return False
    return True


def _official_regions() -> set[str]:
    return {name for r in regions.load_regions().values() for name in (r.name_en, r.name_ar)}


def _directory_ids() -> set[str]:
    return set(hospitals.default_directory()["hospital_id"].astype(str))


def _unique(s: pd.Series) -> pd.Series:
    blank = s.map(is_blank)
    return blank | ~s.where(~blank).duplicated(keep=False)


NO_MISSING_TOKEN = Check("no_missing_token", "no text that means missing ('-', 'لا يوجد', 'N/A')",
                         _each(lambda v: not missing_values.is_missing_token(v)))
IS_NUMBER = Check("is_number", "plain Western number", _each(_is_number))
NOT_NEGATIVE = Check("not_negative", "not negative", _each(_not_negative))
IS_ISO_DATE = Check("is_iso_date", "ISO Gregorian date (YYYY-MM-DD)", _each(_is_iso_date))
UNIQUE = Check("unique", "no repeated value", _unique)
MASKED = Check("is_masked", f"personal data masked ({MASK}) or empty", _each(lambda v: v == MASK))


def _in(name: str, description: str, allowed: Callable[[], set[str]]) -> Check:
    cache: dict[str, set[str]] = {}

    def test(v: str) -> bool:
        if "set" not in cache:
            cache["set"] = allowed()
        return v in cache["set"]
    return Check(name, description, _each(test))


IS_REGION = _in("is_official_region", "one of the 13 official region names", _official_regions)
IS_HOSPITAL_ID = _in("is_hospital_id", "hospital_id from the directory", _directory_ids)


# ------------------------------------------------------------------ schema

def _region_column(values: list[str]) -> bool:
    if not values or regions.uses_sectors(values):
        return False
    hits = sum(regions.match_region(v).score >= regions.AUTO for v in values)
    return hits / len(values) >= profiling.MATCH_SHARE


def infer_schema(df: pd.DataFrame) -> list[ColumnSchema]:
    """A schema for the clean version of `df`, from the column types of `df` (usually the raw file)."""
    types = profiling.column_types(df)
    personal = set(pii.pii_columns(df))
    out: list[ColumnSchema] = []
    for col in df.columns:
        t = types[col]
        checks = [NO_MISSING_TOKEN]
        values = [str(v) for v in df[col] if not is_blank(v)]
        if col in personal:
            checks.append(MASKED)
        elif t == "number":
            checks += [IS_NUMBER, NOT_NEGATIVE]
        elif t in ("date", "hijri_date", "mixed_date"):
            checks.append(IS_ISO_DATE)
        elif t == "id":
            checks.append(UNIQUE)
        elif t == "category" and _region_column(values):
            checks.append(IS_REGION)
        elif t in ("category", "string") and profiling._hospital_column(values, None):
            checks.append(IS_HOSPITAL_ID)
        out.append(ColumnSchema(str(col), t, checks))
    return out


# ------------------------------------------------------------------ validate

def _examples(series: pd.Series, ok: pd.Series) -> list[str]:
    seen: list[str] = []
    for v in series[~ok]:
        text = str(v)
        if text not in seen:
            seen.append(text)
        if len(seen) == MAX_EXAMPLES:
            break
    return seen


def _validate_pandas(df: pd.DataFrame, schema: list[ColumnSchema]) -> list[CheckResult]:
    results = []
    for cs in schema:
        if cs.column not in df.columns:
            continue
        series = df[cs.column]
        for check in cs.checks:
            ok = check.fn(series).astype(bool)
            bad = int((~ok).sum())
            if bad:
                examples = ["•••"] if check is MASKED else _examples(series, ok)
                results.append(CheckResult(cs.column, check.name, check.description, bad, examples))
    return results


def _pandera():
    try:
        import pandera.pandas as pa   # pandera ≥ 0.24
    except ImportError:
        try:
            import pandera as pa
        except ImportError:
            return None
    return pa


def to_pandera(schema: list[ColumnSchema]):
    """The schema as a pandera DataFrameSchema (None when pandera is not installed)."""
    pa = _pandera()
    if pa is None:
        return None
    columns = {
        cs.column: pa.Column(None, checks=[pa.Check(c.fn, name=c.name, ignore_na=False)
                                           for c in cs.checks],
                             nullable=True, required=False)
        for cs in schema
    }
    return pa.DataFrameSchema(columns, strict=False)


def _validate_pandera(df: pd.DataFrame, schema: list[ColumnSchema]) -> list[CheckResult] | None:
    pa = _pandera()
    model = to_pandera(schema)
    if pa is None or model is None:
        return None
    try:
        model.validate(df, lazy=True)
        return []
    except pa.errors.SchemaErrors as exc:
        cases = exc.failure_cases
    # pandera names a failed check by its name (older versions: by its error text); accept both.
    described = {(cs.column, key): c for cs in schema for c in cs.checks for key in (c.name, c.description)}
    results = []
    for (column, check), group in cases.groupby(["column", "check"], sort=False):
        c = described.get((str(column), str(check)))
        if c is None:
            continue
        values = [str(v) for v in group["failure_case"]]
        examples = ["•••"] if c is MASKED else list(dict.fromkeys(values))[:MAX_EXAMPLES]
        results.append(CheckResult(str(column), c.name, c.description, len(group), examples))
    order = {(cs.column, c.name): i for i, (cs, c) in enumerate((cs, c) for cs in schema for c in cs.checks)}
    return sorted(results, key=lambda r: order[(r.column, r.check)])


def validate(df: pd.DataFrame, schema: list[ColumnSchema] | None = None, engine: str = "auto") -> SchemaReport:
    """Check `df` against `schema` (inferred from `df` when not given). `df` is not modified.

    engine: "auto" (pandera if installed), "pandera" or "pandas".
    """
    schema = schema if schema is not None else infer_schema(df)
    if engine in ("auto", "pandera"):
        results = _validate_pandera(df, schema)
        if results is not None:
            return SchemaReport("pandera", schema, results)
        if engine == "pandera":
            raise RuntimeError("pandera is not installed")
    return SchemaReport("pandas", schema, _validate_pandas(df, schema))


def dataset_schema_report(dataset_id: str, cleaned: bool = False,
                          project_id: str | None = None) -> SchemaReport:
    """Schema report of a dataset with a file: the raw file, or the cleaned copy (approved operations
    of that project's cleaning session; sessions are per project)."""
    raw = profiling.read_table(profiling.DATASET_FILES[dataset_id])
    schema = infer_schema(raw)
    if not cleaned:
        return validate(raw, schema)
    from . import cleaning
    session = cleaning.session_for(dataset_id, project_id or cleaning.DEFAULT_PROJECT)
    return validate(cleaning.cleaned_frame(session), schema)
