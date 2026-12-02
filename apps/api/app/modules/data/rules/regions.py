"""Rule map_region (WBS 3.2.1 · Member 3).

Region names → one of the 13 official regions (ISO 3166-2:SA codes), from rules/reference:
  regions.csv          code, name_en, name_ar          (13 rows)
  region_aliases.csv   alias, code, kind               kind = region | place

How a value is matched (after normalize_arabic, so "مكه المكرمه" = "مكة المكرمة"):
  1. a region alias       "Makka", "Mecca", "مكه المكرمه", "The Holy Capital"   → score 100, changed
  2. a place in a region  "Jeddah", "Mena", "Arafat and Mozdalifah", "Al Ahsa"   → score 80, ASKED
     (a city or holy site is more precise than a region: mapping it loses detail, so the user decides)
  3. a close spelling     "Makah", "Madinna"                                       → fuzzy score
Scores ≥ 90 become Changes; 70–89 become Findings with a suggestion (ambiguous); < 70 unknown.
The output value is the English region name used in Demo A ("Makkah"); the code is in the match.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import pandas as pd

from . import fuzzy
from .arabic_normalization import normalize_arabic
from .types import Change, Finding, RuleResult, is_blank

RULE_ID = "map_region"
REFERENCE = Path(__file__).parent / "reference"
AUTO = 90.0   # score at or above which the change is made
ASK = 70.0    # score at or above which the user is asked (with a suggestion)
PLACE_SCORE = 80.0


@dataclass(frozen=True)
class Region:
    code: str
    name_en: str
    name_ar: str


@dataclass(frozen=True)
class RegionMatch:
    region: Region | None
    score: float
    method: str  # region | place | fuzzy | none


def region_key(text: str) -> str:
    """Matching key: Arabic normalization, punctuation as spaces."""
    t = normalize_arabic(text)
    t = re.sub(r"[-_'’`./]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


@lru_cache(maxsize=1)
def load_regions() -> dict[str, Region]:
    with (REFERENCE / "regions.csv").open(encoding="utf-8") as f:
        return {r["code"]: Region(r["code"], r["name_en"], r["name_ar"]) for r in csv.DictReader(f)}


@lru_cache(maxsize=1)
def _aliases() -> dict[str, tuple[str, str]]:
    """key → (code, kind). Official names are aliases too."""
    out: dict[str, tuple[str, str]] = {}
    for r in load_regions().values():
        out[region_key(r.name_en)] = (r.code, "region")
        out[region_key(r.name_ar)] = (r.code, "region")
    with (REFERENCE / "region_aliases.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.setdefault(region_key(row["alias"]), (row["code"], row["kind"]))
    return out


@lru_cache(maxsize=4096)
def match_region(value: str) -> RegionMatch:
    regions, aliases = load_regions(), _aliases()
    key = region_key(value)
    if not key:
        return RegionMatch(None, 0.0, "none")
    if key in aliases:
        code, kind = aliases[key]
        return RegionMatch(regions[code], 100.0 if kind == "region" else PLACE_SCORE, kind)
    choices = {k: k for k, (_, kind) in aliases.items() if kind == "region"}
    best, score = fuzzy.best_match(key, choices)
    if best is None or score < ASK:
        return RegionMatch(None, score, "none")
    return RegionMatch(regions[aliases[best][0]], score, "fuzzy")


def canonicalize_region(value: str) -> tuple[str | None, float]:
    """(canonical English region name or None, score 0–100)."""
    m = match_region(value)
    return (m.region.name_en if m.region else None, m.score)


# Five-sector split used by some agencies (e.g. Saudi Red Crescent): not the 13 regions.
SECTORS = {region_key(s) for s in ("الوسطى", "الغربية", "الشمالية", "الجنوبية", "المنطقة الوسطى", "المنطقة الغربية",
                                    "المنطقة الشمالية", "المنطقة الجنوبية", "Central", "Western", "Northern", "Southern",
                                    "Central Region", "Western Region", "Northern Region", "Southern Region")}


def uses_sectors(values) -> bool:
    """True when the column names sectors (الوسطى, الغربية …). Then "الشرقية" is a sector too, not the region."""
    return any(region_key(str(v)) in SECTORS for v in values if not is_blank(v))


def check_regions(df: pd.DataFrame, column: str) -> RuleResult:
    result = RuleResult()
    if uses_sectors(df[column]):
        for idx, value in df[column].items():
            if not is_blank(value):
                result.findings.append(Finding(int(idx), column, str(value), "sector_not_region"))
        return result
    for idx, value in df[column].items():
        if is_blank(value):
            continue
        text = str(value)
        m = match_region(text)
        if m.region is None:
            result.findings.append(Finding(int(idx), column, text, "unknown_region"))
        elif m.score >= AUTO:
            if text != m.region.name_en:
                result.changes.append(Change(int(idx), column, text, m.region.name_en, RULE_ID))
        else:
            reason = "place_in_region" if m.method == "place" else "ambiguous_region"
            result.findings.append(Finding(int(idx), column, text, reason, suggestion=m.region.name_en))
    return result


def map_regions(df: pd.DataFrame, column: str) -> list[Change]:
    """Changes for confident matches only. `df` is not modified."""
    return check_regions(df, column).changes


def find_region_questions(df: pd.DataFrame, column: str) -> list[Finding]:
    """Values the user must confirm (places, close spellings) or that matched nothing."""
    return check_regions(df, column).findings


def region_conflicts(df: pd.DataFrame, region_column: str, place_column: str) -> list[Finding]:
    """Rows whose place belongs to another region than the one written next to it.

    Real MEWA dams file: "حفر الباطن" is under "الرياض" in 2026, but under "الشرقية" in 2025
    (it is in the Eastern Province). Only places listed in region_aliases.csv can be checked.
    """
    findings: list[Finding] = []
    for idx, row in df.iterrows():
        if is_blank(row[region_column]) or is_blank(row[place_column]):
            continue
        place, region = match_region(str(row[place_column])), match_region(str(row[region_column]))
        if place.method == "place" and region.region and region.method == "region" and place.region != region.region:
            findings.append(Finding(int(idx), region_column, str(row[region_column]), "place_in_other_region",
                                    suggestion=place.region.name_en))
    return findings
