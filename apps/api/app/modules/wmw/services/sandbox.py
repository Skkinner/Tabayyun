"""Docker sandbox runner (WBS 4.6.1). Owner: Member 4 (feature/watch-me-work).

Runs a generated automation script in the ``talia-sandbox`` image (sandbox/Dockerfile) and
never in the API process or the browser:

* static checks first (services/static_checks.py) — forbidden imports never reach Docker;
* one fresh container per run: ``--network none``, 512 MB (no swap), 1 CPU, 128 pids,
  read-only root filesystem, all capabilities dropped, ``no-new-privileges``;
* sample inputs mounted read-only at ``/in``, the script read-only at ``/work``, ``/out``
  writable; nothing else of the host is visible;
* hard 30 s limit inside the container (``timeout -s KILL``) plus a host-side backstop that
  force-removes the container.

``test_script`` turns a run into the AutomationTestResult contract and compares the
produced Excel with the expected one (services/compare.py). The Docker CLI is used (no extra
Python dependency); how the API container reaches Docker in Compose is settled with M1 (D3).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from .. import stubs
from ..schemas import AutomationScript, AutomationTestResult, LogLine
from .static_checks import Profile, check_script

DEFAULT_IMAGE = "talia-sandbox:dev"
TIMEOUT_SEC = 30
MEMORY = "512m"
CPUS = "1"
PIDS = "128"
LOG_LIMIT = 20_000  # characters kept from stdout / stderr
STARTUP_GRACE_SEC = 20  # host backstop on top of the in-container limit
KILLED_EXIT = 137  # SIGKILL from `timeout -s KILL`


@dataclass
class SandboxConfig:
    image: str = field(default_factory=lambda: os.environ.get("WMW_SANDBOX_IMAGE", DEFAULT_IMAGE))
    timeout_sec: int = TIMEOUT_SEC
    memory: str = MEMORY
    cpus: str = CPUS
    docker: str = field(default_factory=lambda: os.environ.get("WMW_DOCKER_BIN", "docker"))


@dataclass
class RunResult:
    status: Literal["succeeded", "failed", "timeout", "rejected"]
    exit_code: int | None
    duration_sec: float
    stdout: str = ""
    stderr: str = ""
    logs: list[LogLine] = field(default_factory=list)
    out_dir: Path | None = None
    outputs: list[str] = field(default_factory=list)  # file names written to /out

    @property
    def ok(self) -> bool:
        return self.status == "succeeded"


def _log(logs: list[LogLine], level: Literal["info", "warn", "error"], message: str) -> None:
    logs.append(LogLine(at=stubs.now_iso(), level=level, message=message))


def _clip(text: str) -> str:
    return text if len(text) <= LOG_LIMIT else text[:LOG_LIMIT] + "\n… (truncated)"


def docker_available(config: SandboxConfig | None = None) -> bool:
    """True when the Docker daemon answers and the sandbox image exists."""
    cfg = config or SandboxConfig()
    try:
        r = subprocess.run(
            [cfg.docker, "image", "inspect", cfg.image], capture_output=True, text=True, timeout=20
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0


def build_command(name: str, work: Path, inputs: Path, out: Path, cfg: SandboxConfig) -> list[str]:
    def mount(src: Path, dst: str, readonly: bool) -> list[str]:
        spec = f"type=bind,source={src.resolve()},target={dst}"
        return ["--mount", spec + (",readonly" if readonly else "")]

    return [
        cfg.docker,
        "run",
        "--rm",
        "--name",
        name,
        "--pull",
        "never",
        "--network",
        "none",
        "--memory",
        cfg.memory,
        "--memory-swap",
        cfg.memory,
        "--cpus",
        cfg.cpus,
        "--pids-limit",
        PIDS,
        "--read-only",
        "--tmpfs",
        "/tmp:rw,size=64m",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        *mount(inputs, "/in", True),
        *mount(work, "/work", True),
        *mount(out, "/out", False),
        "--entrypoint",
        "timeout",
        cfg.image,
        "-s",
        "KILL",
        str(cfg.timeout_sec),
        "python",
        "-I",
        "/work/script.py",
    ]


def execute(
    code: str,
    input_dir: Path,
    *,
    profile: Profile = "files",
    config: SandboxConfig | None = None,
    out_dir: Path | None = None,
) -> RunResult:
    """Static-check then run ``code`` once in a fresh container. Never raises for script errors."""
    cfg = config or SandboxConfig()
    logs: list[LogLine] = []

    violations = check_script(code, profile)
    if violations:
        for v in violations:
            _log(logs, "error", f"Static check failed (line {v.line}): {v.message}")
        return RunResult(status="rejected", exit_code=None, duration_sec=0.0, logs=logs)
    _log(logs, "info", "Static checks passed")
    return run_container(code, input_dir, config=cfg, out_dir=out_dir, logs=logs)


def run_container(
    code: str,
    input_dir: Path,
    *,
    config: SandboxConfig | None = None,
    out_dir: Path | None = None,
    logs: list[LogLine] | None = None,
) -> RunResult:
    """Run without static checks. Only ``execute`` and the isolation tests call this directly."""
    cfg = config or SandboxConfig()
    logs = logs if logs is not None else []
    if not input_dir.is_dir():
        raise stubs.AppError("MISSING_TARGET", "The sample input folder does not exist.")

    work = Path(tempfile.mkdtemp(prefix="wmw-work-"))
    out = out_dir or Path(tempfile.mkdtemp(prefix="wmw-out-"))
    out.mkdir(parents=True, exist_ok=True)
    os.chmod(out, 0o777)  # the container user (uid 10001) must be able to write on Linux hosts
    (work / "script.py").write_text(code, encoding="utf-8")
    name = f"talia-run-{stubs.new_id('r').split('_', 1)[-1]}"
    cmd = build_command(name, work, input_dir, out, cfg)

    _log(
        logs,
        "info",
        f"Container started: no network, {cfg.memory.upper()}B, {cfg.cpus} CPU, {cfg.timeout_sec} s limit",
    )
    started = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=cfg.timeout_sec + STARTUP_GRACE_SEC,
        )
    except FileNotFoundError as e:
        shutil.rmtree(work, ignore_errors=True)
        raise stubs.AppError("SANDBOX_FAILED", "Docker is not available on this server.", status=503) from e
    except subprocess.TimeoutExpired as e:
        subprocess.run([cfg.docker, "rm", "-f", name], capture_output=True, timeout=30)
        duration = round(time.monotonic() - started, 2)
        _log(logs, "error", f"Stopped after {cfg.timeout_sec} s (time limit)")
        shutil.rmtree(work, ignore_errors=True)
        stdout = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        return RunResult("timeout", None, duration, _clip(stdout), "", logs, out)
    duration = round(time.monotonic() - started, 2)
    shutil.rmtree(work, ignore_errors=True)

    stdout, stderr = _clip(proc.stdout or ""), _clip(proc.stderr or "")
    if proc.returncode == 125:  # docker itself failed: image missing, bad mount …
        raise stubs.AppError(
            "SANDBOX_FAILED",
            "The sandbox could not start. Is the talia-sandbox image built?",
            {"docker": stderr.strip()[:500]},
            status=503,
        )
    for line in stdout.splitlines()[-50:]:
        _log(logs, "info", line)
    if proc.returncode == KILLED_EXIT:
        _log(logs, "error", f"Stopped after {cfg.timeout_sec} s (time limit or memory limit)")
        return RunResult("timeout", proc.returncode, duration, stdout, stderr, logs, out)
    outputs = sorted(p.name for p in out.iterdir() if p.is_file())
    if proc.returncode != 0:
        last = (stderr.strip().splitlines() or ["(no error output)"])[-1]
        _log(logs, "error", f"Script failed: {last}")
        return RunResult("failed", proc.returncode, duration, stdout, stderr, logs, out, outputs)
    for name_ in outputs:
        _log(logs, "info", f"Wrote /out/{name_}")
    return RunResult("succeeded", 0, duration, stdout, stderr, logs, out, outputs)


def test_script(
    script: AutomationScript,
    input_dir: Path,
    expected: Path | None,
    *,
    key: str | None = None,
    manual_duration_sec: float = 0.0,
    pass_ratio: float = 0.9,
    profile: Profile = "files",
    config: SandboxConfig | None = None,
) -> AutomationTestResult:
    """Run ``script`` and compare its Excel output with ``expected`` (WBS 4.6.1 acceptance:
    the Demo B script must match at least 9 of the 10 expected rows)."""
    run = execute(script.code, input_dir, profile=profile, config=config)
    logs = list(run.logs)
    rows_compared = mismatches = 0
    error: str | None = None
    passed = run.ok

    if run.status == "rejected":
        error = "The script uses something outside the allow-list."
    elif run.status == "timeout":
        error = "The script did not finish within the time limit."
    elif run.status == "failed":
        error = logs[-1].message if logs else "The script failed."
    elif expected is not None:
        target = next((Path(o).name for o in script.outputs if Path(o).suffix == ".xlsx"), None)
        produced = run.out_dir / target if (run.out_dir and target) else None
        if not produced or not produced.exists():
            passed, error = False, f"The script did not write {target or 'an Excel file'}."
            _log(logs, "error", error)
        else:
            from .compare import compare_excel  # pandas lives in the "modules" extra

            cmp = compare_excel(produced, expected, key=key)
            rows_compared, mismatches = cmp.rowsCompared, cmp.mismatches
            matched = rows_compared - mismatches
            _log(logs, "info", f"Comparison: {matched} of {rows_compared} expected rows matched")
            passed = rows_compared > 0 and matched / rows_compared >= pass_ratio
            if not passed:
                error = f"Only {matched} of {rows_compared} rows matched the expected Excel."

    return AutomationTestResult(
        id=stubs.new_id("run"),
        script_id=script.id,
        status="passed" if passed else "failed",
        simulated=False,
        logs=logs,
        error=error,
        manual_duration_sec=manual_duration_sec,
        automated_duration_sec=run.duration_sec,
        rows_compared=rows_compared,
        mismatches=mismatches,
    )
