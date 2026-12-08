"""Automation scripts: storage, sample inputs and the test run with one repair (WBS 4.6.1).

Owner: Member 4 (feature/watch-me-work).

``run_test`` is what ``POST /scripts/{id}/test`` does when the sandbox is available:

    1. run the script in the Docker sandbox on the workflow's sample files;
    2. compare its Excel with the expected Excel (when one was uploaded);
    3. if it failed and is still version 1, ask the Automation Agent for one repair, store
       version 2 and run that; a failed repaired script is reported with its logs and never
       retried again (plan: "second failure → show logs, no further retries").

Sample inputs are the workflow's supporting files. A supporting .xlsx/.csv whose name starts
with "expected" is the expected output, not an input. The Demo B workflow falls back to the
bundled synthetic invoices (apps/api/data/demo_b) when nothing was uploaded.
"""

from __future__ import annotations

import csv
import os
import shutil
import tempfile
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import JSON, Column
from sqlmodel import Field, Session, SQLModel

from .. import stubs
from ..schemas import AutomationScript, AutomationTestResult, LogLine
from . import inputs as inputs_service
from . import sandbox
from . import workflows as wf

DEMO_B = Path(__file__).resolve().parents[4] / "data" / "demo_b"
EXPECTED_SUFFIXES = (".xlsx", ".csv")
MAX_REPAIRS = 1
_DOCKER_OK_UNTIL = 0.0  # cache a positive Docker check for a minute


class ScriptRow(SQLModel, table=True):
    __tablename__ = "wmw_script"

    id: str = Field(primary_key=True)
    workflow_id: str = Field(index=True)
    version: int
    repaired_from: str | None = None
    data: dict = Field(sa_column=Column(JSON, nullable=False))
    last_run: dict | None = Field(default=None, sa_column=Column(JSON, nullable=True))
    created_at: str


# ------------------------------------------------------------------ storage


def save(
    session: Session, script: AutomationScript, workflow_id: str, *, repaired_from: str | None = None
) -> AutomationScript:
    session.add(
        ScriptRow(
            id=script.id,
            workflow_id=workflow_id,
            version=script.version,
            repaired_from=repaired_from,
            data=script.dump(),
            # Microseconds so two versions saved in the same second still sort (latest = newest).
            created_at=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        )
    )
    session.commit()
    return script


def get_row(session: Session, script_id: str) -> ScriptRow:
    row = session.get(ScriptRow, script_id)
    if not row:
        raise stubs.AppError("NOT_FOUND", "Script not found", status=404)
    return row


def get(session: Session, script_id: str) -> AutomationScript:
    return AutomationScript.model_validate(get_row(session, script_id).data)


def _record_run(session: Session, script_id: str, result: AutomationTestResult) -> None:
    row = get_row(session, script_id)
    row.last_run = result.dump()
    session.add(row)
    session.commit()


# ------------------------------------------------------------------ sandbox switch


def sandbox_enabled() -> bool:
    """WMW_SANDBOX=off forces the simulated fixtures (tests, hosts without Docker)."""
    global _DOCKER_OK_UNTIL
    if os.environ.get("WMW_SANDBOX", "auto").lower() == "off":
        return False
    if time.monotonic() < _DOCKER_OK_UNTIL:
        return True
    ok = sandbox.docker_available()
    if ok:
        _DOCKER_OK_UNTIL = time.monotonic() + 60
    return ok


# ------------------------------------------------------------------ sample inputs


@dataclass
class Samples:
    input_dir: Path
    expected: Path | None
    key: str | None
    names: list[str]
    note: str
    cleanup: Path | None = None  # temp folder to delete after the run

    def close(self) -> None:
        if self.cleanup:
            shutil.rmtree(self.cleanup, ignore_errors=True)


def _is_expected(name: str) -> bool:
    lower = name.lower()
    return lower.startswith("expected") and lower.endswith(EXPECTED_SUFFIXES)


def sample_names(session: Session, workflow_id: str) -> list[str]:
    names = sorted(inputs_service.files_of(session, workflow_id).get("supporting", {}))
    if names:
        return [n for n in names if not _is_expected(n)]
    if wf.get(session, workflow_id).demo == "B":
        return sorted(p.name for p in (DEMO_B / "invoices").glob("*.pdf"))
    return []


def _rows_in(path: Path) -> int:
    """Data rows in one table file (header excluded); 1 for any other file (one invoice, one PDF)."""
    suffix = path.suffix.lower()
    try:
        if suffix == ".csv":
            with path.open(newline="", encoding="utf-8-sig", errors="replace") as fh:
                rows = [r for r in csv.reader(fh) if any(c.strip() for c in r)]
            return max(1, len(rows) - 1)
        if suffix in {".xlsx", ".xlsm"}:
            import openpyxl

            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            try:
                ws = wb.worksheets[0]
                rows = [r for r in ws.iter_rows(values_only=True) if any(v not in (None, "") for v in r)]
            finally:
                wb.close()
            return max(1, len(rows) - 1)
    except Exception:  # noqa: BLE001 — an unreadable table still counts as one item
        return 1
    return 1


def item_count(samples: Samples) -> int:
    """Items the run processes: one per document, one per data row in a CSV or Excel file.

    manual_seconds is per item, so one CSV with 8 orders is 8 items, not 1 file.
    """
    return max(1, sum(_rows_in(samples.input_dir / n) for n in samples.names))


def samples_for(session: Session, workflow_id: str) -> Samples:
    """Copy the workflow's sample files into a fresh folder that is mounted read-only at /in."""
    supporting: dict[str, str] = inputs_service.files_of(session, workflow_id).get("supporting", {})
    if supporting:
        root = Path(tempfile.mkdtemp(prefix="wmw-in-"))
        input_dir = root / "in"
        input_dir.mkdir()
        expected: Path | None = None
        names: list[str] = []
        for name, file_id in sorted(supporting.items()):
            src = stubs.open_for_module(file_id)
            if _is_expected(name) and expected is None:
                expected = root / name
                shutil.copyfile(src, expected)
            else:
                shutil.copyfile(src, input_dir / name)
                names.append(name)
        if not names:
            shutil.rmtree(root, ignore_errors=True)
            raise stubs.AppError(
                "MISSING_TARGET", "Upload at least one sample input file to test the script."
            )
        note = f"Using {len(names)} uploaded sample file(s)" + (
            f"; comparing with {expected.name}" if expected else "; no expected file to compare with"
        )
        return Samples(input_dir, expected, None, names, note, cleanup=root)

    if wf.get(session, workflow_id).demo == "B" and (DEMO_B / "invoices").is_dir():
        names = sorted(p.name for p in (DEMO_B / "invoices").glob("*.pdf"))
        return Samples(
            DEMO_B / "invoices",
            DEMO_B / "expected.xlsx",
            "invoice_number",
            names,
            f"Using the {len(names)} synthetic Demo B invoices; comparing with expected.xlsx",
        )
    raise stubs.AppError(
        "MISSING_TARGET",
        "Upload sample input files (and an Excel named expected….xlsx) before testing the script.",
    )


def manual_seconds(session: Session, workflow_id: str) -> float:
    """Seconds to do one item by hand: the user's figure, else the sum of the step estimates."""
    inp = inputs_service.get(session, workflow_id)
    if inp and inp.manual_seconds_per_run:
        return float(inp.manual_seconds_per_run)
    return float(sum(s.estimated_seconds or 0 for s in wf.get(session, workflow_id).steps))


# ------------------------------------------------------------------ test run + repair


def _log(level: str, message: str) -> LogLine:
    return LogLine(at=stubs.now_iso(), level=level, message=message)  # type: ignore[arg-type]


def run_test(session: Session, script_id: str, *, repair=None) -> AutomationTestResult:
    """Run the script in the sandbox; on failure repair once and run the new version.

    ``repair`` defaults to agents.scriptgen.repair_script (injected in tests).
    """
    row = get_row(session, script_id)
    script = AutomationScript.model_validate(row.data)
    workflow_id = row.workflow_id
    samples = samples_for(session, workflow_id)
    # The run processes the whole sample batch, so compare with doing every file by hand
    # (manual_seconds is per item: one invoice, one row).
    manual = manual_seconds(session, workflow_id) * item_count(samples)
    try:
        result = _run_once(script, samples, manual)
        _record_run(session, script.id, result)
        can_repair = result.status == "failed" and script.version <= MAX_REPAIRS and not row.repaired_from
        if not can_repair:
            if result.status == "failed" and (script.version > MAX_REPAIRS or row.repaired_from):
                result.logs.append(_log("warn", "Already repaired once: no further automatic retries."))
            return result

        if repair is None:
            from ..agents.scriptgen import repair_script as repair

        first_logs = list(result.logs)
        fixed = repair(script, result.error, result.logs, workflow_name=wf.get(session, workflow_id).name)
        save(session, fixed, workflow_id, repaired_from=script.id)
        stubs.emit(
            {
                "agent": "automation",
                "scope": {"workflowId": workflow_id, "scriptId": fixed.id},
                "action": f"Repaired the script after a failed test (v{script.version} → v{fixed.version})",
                "status": "succeeded",
            }
        )
        second = _run_once(fixed, samples, manual)
        _record_run(session, fixed.id, second)
        divider = [
            _log("warn", f"Run 1 failed: {result.error or 'see log'}"),
            _log("info", f"Automatic repair: wrote script v{fixed.version} and ran it again"),
        ]
        if second.status == "failed":
            second.logs.append(
                _log("error", "The repaired script also failed: no further automatic retries.")
            )
        second.logs = first_logs + divider + second.logs
        return second
    finally:
        samples.close()


def _run_once(script: AutomationScript, samples: Samples, manual: float) -> AutomationTestResult:
    result = sandbox.test_script(
        script,
        samples.input_dir,
        samples.expected,
        key=samples.key,
        manual_duration_sec=manual,
    )
    result.logs.insert(0, _log("info", samples.note))
    if samples.expected is None and result.status == "passed":
        result.logs.append(_log("warn", "No expected file: the run finished but the output was not checked."))
    return result
