"""WBS 4.6.1 / 5.4.2 — sandbox security: allow-list before running, isolation flags, no network,
30 s timeout, memory limit, read-only mounts, non-root user without pip.

Real-container tests need Docker and the image (``docker build -t talia-sandbox:dev sandbox``);
they skip otherwise, so CI without Docker stays green.
"""

import pytest

from app.modules.wmw.services import sandbox

needs_docker = pytest.mark.skipif(
    not sandbox.docker_available(), reason="Docker or talia-sandbox image missing"
)


# ------------------------------------------------------------------ no Docker needed


def test_forbidden_import_rejected_before_running(tmp_path, monkeypatch):
    def boom(*a, **k):  # Docker must never be called
        raise AssertionError("container started for a rejected script")

    monkeypatch.setattr(sandbox.subprocess, "run", boom)
    r = sandbox.execute("import subprocess\nsubprocess.run(['ls'])", tmp_path)
    assert r.status == "rejected"
    assert any("subprocess" in line.message for line in r.logs)


def test_command_has_isolation_flags(tmp_path):
    cmd = sandbox.build_command("n", tmp_path, tmp_path, tmp_path, sandbox.SandboxConfig(image="img"))
    joined = " ".join(cmd)
    for flag in [
        "--network none",
        "--memory 512m",
        "--memory-swap 512m",
        "--cpus 1",
        "--read-only",
        "--cap-drop ALL",
        "--security-opt no-new-privileges",
        "--pull never",
        "timeout img -s KILL 30 python -I /work/script.py",
    ]:
        assert flag in joined, flag
    assert "target=/in,readonly" in joined and "target=/work,readonly" in joined
    assert "target=/out,readonly" not in joined  # /out is the only writable mount


# ------------------------------------------------------------------ real containers


@needs_docker
def test_network_is_blocked(tmp_path):
    code = (
        "import urllib.request\n"
        "try:\n"
        "    urllib.request.urlopen('http://example.com', timeout=5)\n"
        "    print('NETWORK OPEN')\n"
        "except Exception as e:\n"
        "    print('blocked', type(e).__name__)\n"
    )
    r = sandbox.run_container(code, tmp_path)
    assert r.ok, r.stderr
    assert "blocked" in r.stdout and "NETWORK OPEN" not in r.stdout


@needs_docker
def test_infinite_loop_is_killed(tmp_path):
    r = sandbox.execute("while True:\n    pass\n", tmp_path, config=sandbox.SandboxConfig(timeout_sec=3))
    assert r.status == "timeout"
    assert r.duration_sec < 3 + sandbox.STARTUP_GRACE_SEC


@needs_docker
def test_inputs_read_only_and_root_filesystem_read_only(tmp_path):
    (tmp_path / "a.txt").write_text("x")
    code = (
        "from pathlib import Path\n"
        "for target in ['/in/new.txt', '/work/x.py', '/etc/x', '/out/ok.txt']:\n"
        "    try:\n"
        "        Path(target).write_text('x')\n"
        "        print('WROTE', target)\n"
        "    except OSError:\n"
        "        print('DENIED', target)\n"
    )
    r = sandbox.run_container(code, tmp_path)
    assert r.ok, r.stderr
    assert "DENIED /in/new.txt" in r.stdout
    assert "DENIED /work/x.py" in r.stdout
    assert "DENIED /etc/x" in r.stdout
    assert "WROTE /out/ok.txt" in r.stdout
    assert r.outputs == ["ok.txt"]
    assert not (tmp_path / "new.txt").exists()


@needs_docker
def test_runs_as_non_root_without_pip(tmp_path):
    code = "import os, importlib.util\nprint(os.getuid(), importlib.util.find_spec('pip') is None)\n"
    r = sandbox.run_container(code, tmp_path)
    assert r.stdout.strip() == "10001 True", r.stdout + r.stderr


@needs_docker
def test_memory_limit_stops_a_hungry_script(tmp_path):
    """512 MB cap (no swap): a 900 MB allocation never succeeds."""
    code = (
        "try:\n"
        "    block = b'x' * (900 * 1024 * 1024)\n"
        "    print('ALLOCATED')\n"
        "except MemoryError:\n"
        "    print('MemoryError')\n"
    )
    r = sandbox.run_container(code, tmp_path)
    assert "ALLOCATED" not in r.stdout, r.stdout
    assert r.status in {"failed", "timeout"} or "MemoryError" in r.stdout, (r.status, r.stdout, r.stderr)
