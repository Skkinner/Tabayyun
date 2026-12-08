"""Rule map_hospital (WBS 3.2.1 · Member 3).

Hospital names → hospital_id from the hospital directory (columns hospital_id, name_en, name_ar,
region_code, and an optional `aliases` column with "|"-separated names).

How a value is matched:
  1. exact, after normalize_arabic     "مستشفي الملك فهد ", "King Fahd Hospital", "H-0117"   → 100, changed
  2. short code + city                 "KAH - Makkah", "MQT - Madinah"                       → ≤ 85, ASKED
     The city limits the candidates to one region; the code is compared with the initials of the
     English name ("King Abdulaziz Hospital" → KAH) or found inside it ("MiQaT" → MQT).
  3. close spelling                    "Al Noor Hospital", "مستشفى الملك عبد العزيز"          → fuzzy score
Scores ≥ 90 become Changes; 70–89 become Findings with a suggestion; < 70 unknown.
Same name in two regions: pass `region_column` so only that region's hospitals are compared.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

from . import fuzzy
from .arabic_normalization import normalize_arabic
from .regions import match_region
from .types import Change, Finding, RuleResult, is_blank

RULE_ID = "map_hospital"
AUTO = 90.0
ASK = 70.0
DEFAULT_DIRECTORY = Path(__file__).resolve().parents[4] / "data" / "demo_a" / "hospital_directory.csv"

_CODE = re.compile(r"^\s*([A-Za-z]{2,6})\s*[-–—]\s*(.+?)\s*$")
_SKIP = {"al", "and", "the", "of", "makkah", "madinah", "mecca", "medina"}


@dataclass(frozen=True)
class HospitalMatch:
    hospital_id: str | None
    score: float
    method: str  # exact | code | fuzzy | none


def load_directory(path: str | Path | None = None) -> pd.DataFrame:
    return pd.read_csv(path or DEFAULT_DIRECTORY, dtype=str, encoding="utf-8-sig").fillna("")


@lru_cache(maxsize=1)
def default_directory() -> pd.DataFrame:
    return load_directory()


def _initials(name_en: str) -> str:
    words = [w for w in re.split(r"[\s\-']+", name_en.lower()) if w and w not in _SKIP]
    return "".join(w[0] for w in words).upper()


def _is_subsequence(code: str, text: str) -> bool:
    it = iter(text)
    return all(ch in it for ch in code)


def _code_score(code: str, name_en: str) -> float:
    code = code.upper()
    initials = _initials(name_en)
    if code == initials:
        return 85.0
    letters = "".join(w for w in re.split(r"[\s\-']+", name_en.upper()) if w.lower() not in _SKIP)
    if initials and code[0] == initials[0] and _is_subsequence(code, letters):
        return 80.0
    return 0.85 * fuzzy.ratio(code, initials)


class _Index:
    def __init__(self, directory: pd.DataFrame):
        self.exact: dict[str, str] = {}
        self.names: dict[str, dict[str, str]] = {}   # region_code → {hospital_id: key text}
        self.rows = directory
        for _, r in directory.iterrows():
            hid = r["hospital_id"]
            names = [r.get("name_en", ""), r.get("name_ar", ""), hid]
            names += [a for a in str(r.get("aliases", "")).split("|") if a]
            for n in names:
                if n:
                    self.exact.setdefault(normalize_arabic(n), hid)
            region = r.get("region_code", "")
            self.names.setdefault(region, {})[hid + "/en"] = normalize_arabic(r.get("name_en", ""))
            self.names[region][hid + "/ar"] = normalize_arabic(r.get("name_ar", ""))

    def candidates(self, region_code: str | None) -> pd.DataFrame:
        if region_code and "region_code" in self.rows:
            return self.rows[self.rows["region_code"] == region_code]
        return self.rows

    def fuzzy_choices(self, region_code: str | None) -> dict[str, str]:
        if region_code:
            return self.names.get(region_code, {})
        return {k: v for d in self.names.values() for k, v in d.items()}


def match_hospital(value: str, directory: pd.DataFrame | None = None, region_code: str | None = None,
                   _index: _Index | None = None) -> HospitalMatch:
    idx = _index or _Index(directory if directory is not None else default_directory())
    key = normalize_arabic(value)
    if not key:
        return HospitalMatch(None, 0.0, "none")
    if key in idx.exact:
        return HospitalMatch(idx.exact[key], 100.0, "exact")
    m = _CODE.match(value)
    if m:
        code, city = m.group(1), m.group(2)
        region = match_region(city).region
        cands = idx.candidates(region.code if region else region_code)
        scored = sorted(((_code_score(code, r["name_en"]), r["hospital_id"]) for _, r in cands.iterrows()),
                        reverse=True)
        if scored and scored[0][0] >= ASK and (len(scored) == 1 or scored[0][0] > scored[1][0]):
            return HospitalMatch(scored[0][1], scored[0][0], "code")
        return HospitalMatch(None, scored[0][0] if scored else 0.0, "none")
    best, score = fuzzy.best_match(key, idx.fuzzy_choices(region_code))
    if best is None or score < ASK:
        return HospitalMatch(None, score, "none")
    return HospitalMatch(best.split("/")[0], score, "fuzzy")


def check_hospitals(df: pd.DataFrame, column: str, directory: pd.DataFrame | None = None,
                    region_column: str | None = None) -> RuleResult:
    index = _Index(directory if directory is not None else default_directory())
    result = RuleResult()
    for i, value in df[column].items():
        if is_blank(value):
            continue
        text = str(value)
        region_code = None
        if region_column and not is_blank(df.at[i, region_column]):
            r = match_region(str(df.at[i, region_column])).region
            region_code = r.code if r else None
        m = match_hospital(text, region_code=region_code, _index=index)
        if m.hospital_id is None:
            result.findings.append(Finding(int(i), column, text, "unknown_hospital"))
        elif m.score >= AUTO:
            if text != m.hospital_id:
                result.changes.append(Change(int(i), column, text, m.hospital_id, RULE_ID))
        else:
            result.findings.append(Finding(int(i), column, text, "ambiguous_hospital", suggestion=m.hospital_id))
    return result


def map_hospitals(df: pd.DataFrame, column: str, directory: pd.DataFrame | None = None,
                  region_column: str | None = None) -> list[Change]:
    """Changes (name → hospital_id) for confident matches only. `df` is not modified."""
    return check_hospitals(df, column, directory, region_column).changes


def find_hospital_questions(df: pd.DataFrame, column: str, directory: pd.DataFrame | None = None,
                            region_column: str | None = None) -> list[Finding]:
    return check_hospitals(df, column, directory, region_column).findings
