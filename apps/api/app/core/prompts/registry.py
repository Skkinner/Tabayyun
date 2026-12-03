# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/prompts/registry.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.2 (Day 2)
#
# Purpose: Prompt registry: resolves versioned prompt files (e.g. "discovery/interview.v1") from
#   each module's prompts/ folder and returns text + version id stored with every LLM output.
#
# Responsibilities:
#   - Resolve prompt id → file path under app/modules/<module>/prompts/<name>.v<N>.md.
#   - Return (text, version) so the version is logged in llm_calls and stored with outputs.
#   - Simple template variable substitution (documented placeholders).
#
# Implementation Steps:
#   1. Define the lookup convention.
#   2. Cache loaded prompts.
#   3. Unit-test resolution and missing prompt errors.
#
# Required Technologies:
#   - Python
#
# Expected Interfaces:
#   - get_prompt(module: str, name: str, version: int | None = None) -> (text, version_id)
#
# Dependencies:
#   - [WBS 1.2.2 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Unknown prompt → AppError at startup check rather than at request time.
#
# Acceptance Criteria:
#   - [WBS 1.2.2] complete_structured(schema, prompt, images=[]) returns a validated model; cost
#     per call logged; with no key, calls return fixtures labeled simulated; the API key is never
#     sent to the browser. The same module code runs on claude and ollama by config only.
#
# Testing Instructions:
#   - [WBS 1.2.2] Unit tests with a fake client; one live smoke call (manual, approved budget).
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Versioned prompt files: ``app/modules/<module>/prompts/<name>.v<N>.md``.

``get_prompt("discovery", "interview")`` returns the highest version; pass ``version=1`` to pin.
The returned ``Prompt.version_id`` ("discovery/interview.v1") is stored with every LLM output.
Placeholders are written ``{{name}}`` and filled by ``Prompt.render(name=...)``.
"""

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from app.core.errors import AppError

MODULES_DIR = Path(__file__).resolve().parents[2] / "modules"

_FILE_RE = re.compile(r"^(?P<name>[a-z0-9_]+)\.v(?P<version>[1-9][0-9]*)\.md$")
_NAME_RE = re.compile(r"^[a-z0-9_]+$")
_PLACEHOLDER_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")


@dataclass(frozen=True)
class Prompt:
    module: str
    name: str
    version: int
    text: str

    @property
    def version_id(self) -> str:
        return f"{self.module}/{self.name}.v{self.version}"

    @property
    def placeholders(self) -> set[str]:
        return set(_PLACEHOLDER_RE.findall(self.text))

    def render(self, **values: object) -> str:
        """Fill every ``{{name}}``. A missing or unknown value is a bug in the caller, so it fails."""
        missing = self.placeholders - values.keys()
        extra = values.keys() - self.placeholders
        if missing or extra:
            raise AppError(
                "UNKNOWN",
                f"Prompt {self.version_id} was rendered with the wrong values.",
                {"missing": sorted(missing), "unexpected": sorted(extra)},
            )
        return _PLACEHOLDER_RE.sub(lambda m: str(values[m.group(1)]), self.text)


def _versions(module: str, name: str, root: Path) -> dict[int, Path]:
    folder = root / module / "prompts"
    found: dict[int, Path] = {}
    if folder.is_dir():
        for path in folder.iterdir():
            match = _FILE_RE.match(path.name)
            if match and match["name"] == name:
                found[int(match["version"])] = path
    return found


@lru_cache(maxsize=256)
def _load(module: str, name: str, version: int | None, root: Path) -> Prompt:
    if not (_NAME_RE.match(module) and _NAME_RE.match(name)):
        raise AppError("UNKNOWN", "Invalid prompt id.", {"module": module, "name": name})
    versions = _versions(module, name, root)
    chosen = max(versions) if version is None and versions else version
    if chosen is None or chosen not in versions:
        raise AppError(
            "UNKNOWN",
            "Prompt not found.",
            {
                "prompt": f"{module}/{name}" + (f".v{version}" if version else ""),
                "available": sorted(versions),
            },
        )
    text = versions[chosen].read_text(encoding="utf-8").strip()
    return Prompt(module=module, name=name, version=chosen, text=text)


def get_prompt(module: str, name: str, version: int | None = None, *, root: Path | None = None) -> Prompt:
    """Resolve a prompt file (cached). ``root`` is for tests; modules use the default."""
    return _load(module, name, version, root or MODULES_DIR)


def parse_prompt_id(prompt_id: str) -> Prompt:
    """``"discovery/interview.v1"`` or ``"discovery/interview"`` (latest) → Prompt."""
    module, _, rest = prompt_id.partition("/")
    name, _, version = rest.partition(".v")
    return get_prompt(module, name, int(version) if version.isdigit() else None)


def clear_cache() -> None:
    _load.cache_clear()
