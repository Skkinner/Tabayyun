# Discovery RAG

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/rag/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 2.6.0 RAG index over data-governance documents (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Sat 5 Dec 2026 (Day 5)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

How the governance RAG is built and evaluated.

## Responsibilities

- Corpus list with sources and licences.
- Pipeline: ingest → chunk → embed (e5) → FAISS → retrieve.
- Evaluation: 10 AR+EN questions, top-3 relevance.
- The idea file (lesson 8-7) also mentions answering from the client's own documents; WBS 2.6.0 covers governance documents only — see docs/open-questions.md before adding client documents.

## Implementation Steps

1. Document chunk size/overlap decisions and eval results.

## Required Technologies

- sentence-transformers
- faiss-cpu

## Expected Interfaces

- —

## Dependencies

- [WBS 2.6.0 depends on] 1.1.2

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- sdaia.gov.sa blocks scripts — download manually.

## Acceptance Criteria

- [WBS 2.6.0] Top-3 results relevant for 10 test questions (AR + EN); every chunk keeps its source.

## Testing Instructions

- [WBS 2.6.0] Retrieval test set.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
