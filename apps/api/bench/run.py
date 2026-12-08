"""Benchmark: error injection and scoring (WBS 3.6.1 · Member 3).

For each seed:
  1. inject  generate a Demo A set with that seed: clean ground truth + a messy copy with Saudi-style
             errors, and one line per injected error (data/demo_a/generate_demo_a.py, same generator).
  2. run     our pipeline on the messy copy: profiling (detection), cleaning engine with every
             operation approved (repair), matching service (hospital names → directory).
  3. score   per error type:
               detection precision / recall  rows flagged by the profiler vs rows with that error
               repair accuracy               injected cells whose cleaned value equals the clean value
                                              (row-level types: the row is dropped)
             false repairs: cells with no injected error that the pipeline changed anyway
             matching: precision / recall / F1 of automatic links, and accuracy after review
  4. baseline the same steps without the Saudi rules library: generic pandas
             (to_numeric, to_datetime, drop_duplicates, empty-cell checks). ydata-profiling alerts
             when the library is installed, otherwise reported as not run.

  5. unseen  the same scoring on variants the rules were never written for (typos, other date
             formats, Persian digits, other missing words): the honest part of the benchmark.

Everything is deterministic for a seed. Results are averaged over the seeds (min / max kept).
"""
from __future__ import annotations

import importlib.util
import tempfile
import warnings
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import pandas as pd

from app.modules.data.rules import hospitals
from app.modules.data.rules.types import is_blank
from app.modules.data.services import cleaning, matching, profiling

API = Path(__file__).resolve().parents[1]
GENERATOR = API / "data" / "demo_a" / "generate_demo_a.py"
DEFAULT_SEEDS = (1445, 2024, 7)

ROW_TYPES = {"duplicate", "aggregate_row"}
RAW_TO_CLEAN = {"hospital": "hospital_id"}          # the engine writes hospital_id into the hospital column
TYPES = ["mixed_calendar", "arabic_indic_digits", "region_name_variant", "hospital_name_variant",
         "arabic_normalization", "aggregate_row", "missing_as_text", "pii", "duplicate", "type_mismatch"]
NUMBER_COLUMNS = ("er_visits", "admitted", "staff_on_shift")
DATE_COLUMNS = ("visit_date",)


@dataclass
class DemoSet:
    raw: pd.DataFrame          # index = row_id (1-based)
    clean: pd.DataFrame        # index = row_id
    errors: pd.DataFrame
    directory: pd.DataFrame


def _generator():
    import sys

    if "generate_demo_a" not in sys.modules:   # dataclasses need the module registered while it loads
        spec = importlib.util.spec_from_file_location("generate_demo_a", GENERATOR)
        module = importlib.util.module_from_spec(spec)
        sys.modules["generate_demo_a"] = module
        spec.loader.exec_module(module)
    return sys.modules["generate_demo_a"]


def inject(seed: int, folder: Path) -> DemoSet:
    """A Demo A set for this seed (seed 1445 = the committed Demo A files)."""
    _generator().main(seed=seed, out=folder)

    def read(name: str) -> pd.DataFrame:
        return pd.read_csv(folder / name, dtype=str, keep_default_na=False, encoding="utf-8-sig")

    raw = read("er_visits_raw.csv")
    raw.index = range(1, len(raw) + 1)
    clean = read("er_visits_clean.csv").set_index("row_id")
    clean.index = clean.index.astype(int)
    errors = read("er_visits_errors.csv")
    errors["row_id"] = errors["row_id"].astype(int)
    return DemoSet(raw, clean, errors, hospitals.load_directory(folder / "hospital_directory.csv"))


# ------------------------------------------------------------------ scoring helpers

def _prf(predicted: set, truth: set) -> dict:
    tp = len(predicted & truth)
    p = tp / len(predicted) if predicted else (1.0 if not truth else 0.0)
    r = tp / len(truth) if truth else 1.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f1, 4)}


def _truth_rows(errors: pd.DataFrame) -> dict[str, set[int]]:
    out: dict[str, set[int]] = defaultdict(set)
    for r in errors.itertuples():
        out[r.error_type].add(r.row_id)
    return out


def _repair_accuracy(cleaned: pd.DataFrame, demo: DemoSet) -> tuple[dict[str, float], int, int]:
    """Per type: share of injected errors repaired. Also (false repairs, untouched cells checked)."""
    ok: dict[str, list[bool]] = defaultdict(list)
    for r in demo.errors.itertuples():
        if r.error_type in ROW_TYPES:
            ok[r.error_type].append(r.row_id not in cleaned.index)
            continue
        if r.row_id not in cleaned.index or r.column not in cleaned.columns:
            ok[r.error_type].append(False)
            continue
        got = cleaned.at[r.row_id, r.column]
        got = "" if is_blank(got) else str(got)
        ok[r.error_type].append(got == r.clean_value)
    injected = {(r.row_id, r.column) for r in demo.errors.itertuples()}
    false_repairs = checked = 0
    keep = demo.clean.index[demo.clean["expected_action"] == "keep"]
    for col in demo.raw.columns:
        clean_col = RAW_TO_CLEAN.get(col, col)
        for row_id in keep:
            if (row_id, col) in injected or row_id not in cleaned.index:
                continue
            checked += 1
            before = demo.raw.at[row_id, col]
            after = cleaned.at[row_id, col]
            after = "" if is_blank(after) else str(after)
            expected = demo.clean.at[row_id, clean_col]
            if after != before and after != expected:
                false_repairs += 1
    return {t: round(mean(v), 4) for t, v in ok.items()}, false_repairs, checked


# ------------------------------------------------------------------ our pipeline

def run_pipeline(demo: DemoSet) -> dict:
    types = profiling.column_types(demo.raw)
    detected = profiling.detect_issues(demo.raw, demo.directory, types)
    predicted: dict[str, set[int]] = defaultdict(set)
    for d in detected:
        predicted[d.type] |= set(d.rows)
    truth = _truth_rows(demo.errors)
    detection = {t: _prf(predicted.get(t, set()), truth.get(t, set())) for t in TYPES}

    session = cleaning.plan_frame(demo.raw, "bench", demo.directory)
    for step in session.steps:
        step.decision = "approved"
    cleaned = cleaning.cleaned_frame(session)
    repair, false_repairs, checked = _repair_accuracy(cleaned, demo)

    match = matching.integrate_frames("bench", demo.raw, demo.directory, "hospital", "hospital_id", "name_en")
    spelling_truth = {}
    for row_id, value in demo.raw["hospital"].items():
        if not is_blank(value) and demo.clean.at[row_id, "hospital_id"]:
            spelling_truth.setdefault(value, demo.clean.at[row_id, "hospital_id"])
    auto = {(m.left_value, m.right_key) for m in match.matches if m.status == "auto"}
    gold = set(spelling_truth.items())
    reviewed = [m for m in match.matches if m.status == "needs_review"]
    matching_scores = {
        **_prf(auto, gold),
        "spellings": len(gold), "auto": len(auto), "needsReview": len(reviewed),
        "reviewCorrect": round(mean(spelling_truth.get(m.left_value) == m.right_key for m in reviewed), 4)
        if reviewed else 1.0,
    }
    return {"detection": detection, "repair": repair, "falseRepairs": false_repairs, "cellsChecked": checked,
            "matching": matching_scores}


# ------------------------------------------------------------------ unseen variants (held out)
# Demo A's own errors come from the same generator the rules were written against, so they are
# "seen" variants. These are variants the rules were never tuned on: typos, other separators,
# Persian digits, other missing words. They show where the library stops working.

UNSEEN = ("mixed_calendar", "arabic_indic_digits", "region_name_variant", "hospital_name_variant",
          "missing_as_text")
_PERSIAN = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_ARABIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
UNSEEN_MISSING = ("NULL", "غير متوفر", "؟", "N.A.", "لا ينطبق", "#N/A", "غ/م", "(blank)")


def _typo(text: str, rng) -> str:
    """One keyboard-style slip inside a word: a dropped, doubled or swapped letter."""
    letters = [i for i, ch in enumerate(text) if ch.isalpha()]
    if len(letters) < 4:
        return text
    i = rng.choice(letters[1:-1])
    kind = rng.choice(("drop", "double", "swap"))
    if kind == "swap" and (i + 1 >= len(text) or text[i] == text[i + 1]):
        kind = "drop"   # swapping "kk" would change nothing
    if kind == "drop":
        return text[:i] + text[i + 1:]
    if kind == "double":
        return text[:i] + text[i] + text[i:]
    return text[:i] + text[i + 1] + text[i] + text[i + 2:]


def inject_unseen(demo: DemoSet, seed: int, rate: float = 0.08) -> DemoSet:
    """A copy of the clean rows with variants the rules were not written for."""
    import random

    rng = random.Random(seed * 31 + 7)
    gen = _generator()
    keep = demo.clean[demo.clean["expected_action"] == "keep"]
    names = dict(zip(demo.directory["hospital_id"], demo.directory["name_en"], strict=True))
    raw = pd.DataFrame({
        "visit_date": keep["visit_date"], "region": keep["region"],
        "hospital": keep["hospital_id"].map(names), "shift": keep["shift"],
        "er_visits": keep["er_visits"], "admitted": keep["admitted"],
        "staff_on_shift": keep["staff_on_shift"],
        "supervisor_name": demo.raw.loc[keep.index, "supervisor_name"],
        "supervisor_mobile": demo.raw.loc[keep.index, "supervisor_mobile"],
    })
    errors = []
    start = {d.isoformat(): (y, d) for y, d in gen.DHUL_HIJJAH_1.items()}

    def log(row_id, column, kind, value, clean):
        raw.at[row_id, column] = value
        errors.append({"row_id": row_id, "column": column, "error_type": kind, "raw_value": value,
                       "clean_value": clean})

    from datetime import date
    for row_id in raw.index:
        if rng.random() < rate and keep.at[row_id, "visit_date"]:
            g = date.fromisoformat(keep.at[row_id, "visit_date"])
            year, first = max(((y, d) for y, d in start.values() if d <= g), key=lambda t: t[1])
            day = (g - first).days + 1
            formats = (f"{year}-12-{day:02d}", f"{day:02d}/12/{year}هـ", f"{day} ذو الحجة {year}")
            text = rng.choice(formats)
            log(row_id, "visit_date", "mixed_calendar", text, keep.at[row_id, "visit_date"])
        if rng.random() < rate and keep.at[row_id, "er_visits"]:
            n = keep.at[row_id, "er_visits"]
            text = rng.choice((n.translate(_PERSIAN), f"{int(n):,}".replace(",", "٬").translate(_ARABIC)))
            log(row_id, "er_visits", "arabic_indic_digits", text, n)
        if rng.random() < rate and keep.at[row_id, "region"]:
            region = keep.at[row_id, "region"]
            log(row_id, "region", "region_name_variant", _typo(region, rng), region)
        if rng.random() < rate and keep.at[row_id, "hospital_id"]:
            name = names[keep.at[row_id, "hospital_id"]]
            text = rng.choice((_typo(name, rng), name.lower().replace(" hospital", ""), name.upper()))
            log(row_id, "hospital", "hospital_name_variant", text, keep.at[row_id, "hospital_id"])
        if rng.random() < rate / 2 and keep.at[row_id, "admitted"] == "":
            log(row_id, "admitted", "missing_as_text", rng.choice(UNSEEN_MISSING), "")
    clean = keep.copy()
    return DemoSet(raw, clean, pd.DataFrame(errors), demo.directory)


def run_unseen(demo: DemoSet, seed: int) -> dict:
    """Detection recall and repair accuracy on the held-out variants (PII and row types left out)."""
    held = inject_unseen(demo, seed)
    ours = run_pipeline(held)
    counts = held.errors["error_type"].value_counts().to_dict()
    scores = {t: {"injected": counts.get(t, 0), "recall": ours["detection"][t]["recall"],
                  "repair": ours["repair"].get(t, 0.0)} for t in UNSEEN}
    return scores | {"falseRepairs": ours["falseRepairs"]}


# ------------------------------------------------------------------ baseline: no Saudi rules

def run_no_rules(demo: DemoSet) -> dict:
    """Generic pandas: what a team would write without the Saudi rules library."""
    df = demo.raw.copy()
    flagged_rows: set[int] = set()
    for col in df.columns:
        blank = df[col].map(is_blank)
        flagged_rows |= set(df.index[blank])
    for col in NUMBER_COLUMNS:
        parsed = pd.to_numeric(df[col], errors="coerce")
        flagged_rows |= set(df.index[parsed.isna() & ~df[col].map(is_blank)])
    for col in DATE_COLUMNS:
        parsed = pd.to_datetime(df[col], errors="coerce", format="%Y-%m-%d")
        flagged_rows |= set(df.index[parsed.isna() & ~df[col].map(is_blank)])
    dup = df.duplicated(keep="first")
    flagged_rows |= set(df.index[dup])
    truth = _truth_rows(demo.errors)
    # A generic check cannot name a Saudi error type: score recall of "any flag" per type.
    detection = {}
    for t in TYPES:
        rows = truth.get(t, set())
        detection[t] = {"recall": round(len(flagged_rows & rows) / len(rows), 4) if rows else 1.0}

    cleaned = df.drop_duplicates(keep="first").copy()   # .copy(): the edits below must stick
    for col in NUMBER_COLUMNS:
        num = pd.to_numeric(cleaned[col], errors="coerce")
        cleaned[col] = num.map(_number_text)
    for col in DATE_COLUMNS:
        with warnings.catch_warnings():   # mixed formats on purpose: that is what a generic script does
            warnings.simplefilter("ignore")
            dates = pd.to_datetime(cleaned[col], errors="coerce", dayfirst=True, format="mixed")
        cleaned[col] = dates.map(lambda v: "" if pd.isna(v) else v.strftime("%Y-%m-%d"))
    repair, false_repairs, checked = _repair_accuracy(cleaned, demo)
    return {"detection": detection, "repair": repair, "falseRepairs": false_repairs, "cellsChecked": checked}


def run_ydata(demo: DemoSet) -> dict | None:  # pragma: no cover - needs the ml extra
    """Columns with a ydata-profiling alert, scored as recall of 'any alert' per type. None when missing."""
    if importlib.util.find_spec("ydata_profiling") is None:
        return None
    import sys

    try:
        from ydata_profiling import ProfileReport

        report = ProfileReport(demo.raw, minimal=True, progress_bar=False)
        alerts = report.get_description().alerts
    except Exception as exc:  # a broken install must not stop the benchmark
        print(f"ydata-profiling failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return None
    alerted = {a.column_name for a in alerts if getattr(a, "column_name", None)}
    by_type: dict[str, list[bool]] = defaultdict(list)
    for r in demo.errors.itertuples():
        by_type[r.error_type].append(r.column in alerted)
    return {"detection": {t: {"recall": round(mean(v), 4)} for t, v in by_type.items()}}


# ------------------------------------------------------------------ all seeds

def _number_text(v: object) -> str:
    if pd.isna(v):
        return ""
    return str(int(v)) if float(v).is_integer() else str(v)


def _ydata_recall(per_seed: list[dict], error_type: str) -> dict | None:
    if not all(s["ydata"] for s in per_seed):
        return None
    return _avg([s["ydata"]["detection"].get(error_type, {"recall": 0.0})["recall"] for s in per_seed])


NOT_INSTALLED = "ydata-profiling is not installed (uv sync --extra ml)"
NO_NETWORK = ("the Raha datasets are downloaded from GitHub; this machine has no network access. "
              "Steps are in docs/benchmark.md.")


def _not_run(per_seed: list[dict]) -> list[dict]:
    out = [] if all(s["ydata"] for s in per_seed) else [{"name": "ydata_alerts", "reason": NOT_INSTALLED}]
    return [*out, {"name": "raha_hospital_flights", "reason": NO_NETWORK}]


def _avg(values: list[float]) -> dict:
    return {"mean": round(mean(values), 4), "min": round(min(values), 4), "max": round(max(values), 4)}


def run(seeds: tuple[int, ...] = DEFAULT_SEEDS) -> dict:
    per_seed = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed in seeds:
            demo = inject(seed, Path(tmp) / str(seed))
            counts = demo.errors["error_type"].value_counts().to_dict()
            per_seed.append({"seed": seed, "rows": len(demo.raw), "injected": counts,
                             "ours": run_pipeline(demo), "noRules": run_no_rules(demo),
                             "ydata": run_ydata(demo), "unseen": run_unseen(demo, seed)})

    rows = []
    for t in TYPES:
        ours_d = [s["ours"]["detection"][t] for s in per_seed]
        base_d = [s["noRules"]["detection"][t]["recall"] for s in per_seed]
        rows.append({
            "errorType": t,
            "injected": round(mean(s["injected"].get(t, 0) for s in per_seed)),
            "precision": _avg([d["precision"] for d in ours_d]),
            "recall": _avg([d["recall"] for d in ours_d]),
            "repair": _avg([s["ours"]["repair"].get(t, 0.0) for s in per_seed]),
            "noRulesRecall": _avg(base_d),
            "noRulesRepair": _avg([s["noRules"]["repair"].get(t, 0.0) for s in per_seed]),
            "ydataRecall": _ydata_recall(per_seed, t),
        })
    m = [s["ours"]["matching"] for s in per_seed]
    return {
        "status": "ok",
        "seed": seeds[0],
        "seeds": list(seeds),
        "rows": rows,
        "matching": {k: _avg([x[k] for x in m]) for k in ("precision", "recall", "f1", "reviewCorrect")}
        | {"spellings": round(mean(x["spellings"] for x in m)),
           "needsReview": round(mean(x["needsReview"] for x in m))},
        "falseRepairs": {"ours": _avg([s["ours"]["falseRepairs"] for s in per_seed]),
                         "noRules": _avg([s["noRules"]["falseRepairs"] for s in per_seed]),
                         "cellsChecked": round(mean(s["ours"]["cellsChecked"] for s in per_seed))},
        "unseen": [{"errorType": t,
                    "injected": round(mean(s["unseen"][t]["injected"] for s in per_seed)),
                    "recall": _avg([s["unseen"][t]["recall"] for s in per_seed]),
                    "repair": _avg([s["unseen"][t]["repair"] for s in per_seed])} for t in UNSEEN],
        "unseenFalseRepairs": _avg([s["unseen"]["falseRepairs"] for s in per_seed]),
        "baselines": ["no_rules", *(["ydata_alerts"] if all(s["ydata"] for s in per_seed) else [])],
        "notRun": _not_run(per_seed),
        "perSeed": per_seed,
    }
