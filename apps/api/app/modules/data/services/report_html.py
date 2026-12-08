"""Downloadable HTML quality report (WBS 3.2.2 · Member 3).

Two engines:
  ydata      the full ydata-profiling report (plan section 13), when the library is installed
  tali'a     our own one-file report: score, dimensions, Saudi issues, pandera schema checks and
             EDA tables. Always available, Arabic and English, works offline.

The file is self-contained (inline CSS, no scripts), so it can be saved and sent by e-mail.
"""
from __future__ import annotations

import html
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from . import profiling, validation

DIMENSIONS_AR = {"completeness": "الاكتمال", "validity": "الصحة", "consistency": "الاتساق",
                 "uniqueness": "عدم التكرار", "timeliness": "الحداثة"}
SEVERITY_AR = {"critical": "حرج", "high": "عالٍ", "medium": "متوسط", "low": "منخفض"}

CSS = """
body{font-family:Tahoma,Arial,sans-serif;margin:24px;color:#1b1f23;background:#fff;line-height:1.5}
h1{margin:0 0 4px;font-size:24px} h2{margin:28px 0 8px;font-size:18px;border-bottom:1px solid #ddd;padding-bottom:4px}
.muted{color:#666;font-size:13px} .score{font-size:44px;font-weight:bold;color:#0f766e}
table{border-collapse:collapse;width:100%;margin:8px 0;font-size:14px}
th,td{border:1px solid #ddd;padding:6px 8px;text-align:start;vertical-align:top} th{background:#f3f4f6}
.bar{background:#e5e7eb;height:10px;border-radius:5px;min-width:120px}
.fill{background:#0f766e;height:10px;border-radius:5px}
.ok{color:#15803d;font-weight:bold} .bad{color:#b91c1c;font-weight:bold}
code{background:#f3f4f6;padding:0 4px;border-radius:3px}
"""


def _e(value: object) -> str:
    return html.escape("" if value is None else str(value))


def _table(head: list[str], rows: list[list[object]]) -> str:
    th = "".join(f"<th>{_e(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td dir=\"auto\">{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"


def build_html(df: pd.DataFrame, dataset_id: str, title: str | None = None) -> str:
    """Our one-file report for a table. `df` is not modified."""
    report = profiling.profile_frame(df, dataset_id)
    stats = profiling.eda(df)
    schema = validation.validate(df)
    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    parts = [
        f"<h1>{_e(title or dataset_id)}</h1>",
        f"<p class=\"muted\">تقرير جودة البيانات · Data quality report · {when} · "
        f"{report.rows} rows × {report.columns} columns</p>",
        f"<div class=\"score\">{report.score if report.score is not None else '—'}</div>",
        "<p class=\"muted\">درجة الجودة من 100 (معادلة أولية، ليست شهادة NDMO) · "
        "Quality score out of 100 (prototype formula, not NDMO certification)</p>",
    ]

    rows = []
    for dim, value in report.dimension_scores.items():
        width = max(0.0, min(100.0, float(value)))
        bar = f"<div class=\"bar\"><div class=\"fill\" style=\"width:{width:.0f}%\"></div></div>"
        rows.append([f"{_e(DIMENSIONS_AR.get(dim, dim))} · {_e(dim)}", f"{value:.1f}",
                     f"{report.weights.get(dim, 0) * 100:.0f}%", bar])
    parts += ["<h2>الأبعاد · Dimensions</h2>", _table(["البعد · Dimension", "Score", "Weight", ""], rows)]

    rows = [[_e(i.type), f"{_e(SEVERITY_AR.get(i.severity, i.severity))} · {_e(i.severity)}", _e(i.column or "—"),
             i.affected_rows, _e(", ".join(i.examples)), _e(i.recommended_fix)] for i in report.issues]
    parts += ["<h2>المشاكل · Issues</h2>",
              _table(["Type", "الخطورة · Severity", "Column", "Rows", "Examples", "Fix"], rows)
              if rows else "<p class=\"ok\">لا توجد مشاكل · No issues found</p>"]

    status = ("<span class=\"ok\">✓ passed</span>" if schema.passed
              else f"<span class=\"bad\">✗ {schema.failed_cells} cells fail</span>")
    rows = [[_e(r.column), f"<code>{_e(r.check)}</code>", _e(r.description), r.failures, _e(", ".join(r.examples))]
            for r in schema.results]
    parts += [f"<h2>فحوصات المخطط · Schema checks ({_e(schema.engine)})</h2><p>{status}</p>",
              _table(["Column", "Check", "Rule", "Failures", "Examples"], rows) if rows else ""]
    rows = [[_e(c.column), _e(c.type), ", ".join(f"<code>{_e(k.name)}</code>" for k in c.checks)]
            for c in schema.columns]
    parts += [_table(["Column", "Type", "Checks"], rows)]

    rows = [[_e(col), n, f"{n / max(1, report.rows) * 100:.1f}%"] for col, n in stats["missing_by_column"].items()]
    parts += ["<h2>القيم الناقصة · Missing values</h2>", _table(["Column", "Missing", "Share"], rows)]

    if stats["numbers"]:
        keys = ["count", "mean", "std", "min", "25%", "50%", "75%", "max"]
        rows = [[_e(col)] + [d.get(k, "") for k in keys] for col, d in stats["numbers"].items()]
        parts += ["<h2>الأعمدة الرقمية · Numeric columns</h2>", _table(["Column"] + keys, rows)]
    for col, counts in stats["categories"].items():
        rows = [[_e(v), n] for v, n in counts.items()]
        parts += [f"<h2>القيم الأكثر · Top values: {_e(col)}</h2>", _table(["Value", "Rows"], rows)]

    body = "\n".join(parts)
    return (f"<!DOCTYPE html>\n<html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\">"
            f"<title>{_e(title or dataset_id)} · Tali'a</title><style>{CSS}</style></head>"
            f"<body>\n{body}\n<p class=\"muted\">Generated by Tali'a (WBS 3.2.2). "
            f"Personal data is never shown.</p></body></html>\n")


def ydata_html(df: pd.DataFrame, title: str) -> str | None:
    """The full ydata-profiling report as text, or None when the library is not installed."""
    with tempfile.TemporaryDirectory() as tmp:
        path = profiling.html_report(df, Path(tmp) / "report.html")
        return path.read_text(encoding="utf-8") if path else None


def dataset_report(dataset_id: str, engine: str = "talia") -> tuple[str, str]:
    """(html, engine used) for a dataset with a file. engine: "talia" or "ydata" (falls back to talia)."""
    path = profiling.DATASET_FILES[dataset_id]
    df = profiling.read_table(path)
    if engine == "ydata":
        text = ydata_html(df, Path(path).name)
        if text is not None:
            return text, "ydata"
    return build_html(df, dataset_id, Path(path).name), "talia"
