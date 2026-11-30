# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/agents/report.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.6.1 Report writer agent (backend) (P0, 3 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Reporting Agent: grounded writer that produces the DiagnosticReport (AR and EN) only
#   from stage JSON plus retrieved governance snippets, with evidence ids on every claim.
#
# Responsibilities:
#   - Collect stage JSON: problem, quality, cleaning, integration, feasibility, models (via
#     data.public and own services).
#   - Retrieve governance snippets via rag/retrieve.py for context/risk sections.
#   - Generate 11 sections (executive_summary … evidence) with evidenceRefs.
#   - Run the automatic grounding check: no number absent from the inputs; failure blocks
#     approval.
#   - Every number links to the computation that produced it (idea: "every number in the report
#     links to the query that produced it"): each evidence id resolves to a stage output + field
#     path (e.g. quality report score, model evaluation MAE) shown via EvidenceRef.
#   - Include the data-quality score in every report (idea pitch: "every report shows its NDMO
#     data-quality score", labelled prototype).
#   - Store DiagnosticReport per locale.
#
# Implementation Steps:
#   1. Build the evidence bundle with stable ids per input fact.
#   2. Prompt discovery/report.v1 (effort high) section by section or whole report with schema.
#   3. Validate with Pydantic.
#   4. Run grounding check (extract numbers from text; compare with bundle).
#   5. Persist and emit events.
#   6. Test grounding with deliberately injected numbers.
#
# Required Technologies:
#   - Claude via core.llm
#   - rag/ (multilingual-e5-small + FAISS)
#   - Pydantic v2
#
# Expected Interfaces:
#   - generate_report(project_id: str, locale: "ar"|"en") -> DiagnosticReport
#   - check_grounding(report, evidence) -> list of ungrounded numbers
#
# Dependencies:
#   - [WBS 2.6.1 depends on] 2.5.1, 2.6.0
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Integration skipped → integration section states that.
#   - No-Go decision → report centres on rule alternative and data-collection plan.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Write the 3–5 page diagnostic report the FDE approves and sends.
#   - Inputs → outputs: Stage JSON + RAG snippets → DiagnosticReport sections with evidenceRefs.
#   - Prompting strategy: prompts/report.v1.md: write only from provided evidence, cite ids, state
#     missing information (e.g. staffing rules for Demo A) explicitly, no recommendations without
#     evidence.
#   - Structured output: Section list model with keys from the contract enum.
#   - Model / algorithm selection (from WBS): claude-opus-5-5 high effort.
#   - Evaluation metrics: % grounded numbers (target 100%).
#   - Human approval: Report approval by the user on /report; blocked if grounding fails.
#   - Failure and fallback: Generation failure → retry; grounding failure → show ungrounded
#     numbers, block approval.
#   - Mock-mode behaviour: report.en.json / report.ar.json fixtures.
#   - LLM gateway integration: core.llm.complete_structured().
#   - Privacy and security: Only aggregated stage outputs, never raw rows with PII.
#
# Acceptance Criteria:
#   - [WBS 2.6.1] No number appears that is not in the input JSON (automatic check); both
#     languages generated.
#
# Testing Instructions:
#   - [WBS 2.6.1] Grounding check test.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
