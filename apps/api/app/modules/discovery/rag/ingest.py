# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/rag/ingest.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.6.0 RAG index over data-governance documents (P0, 2 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec 2026 (Day 5)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Document ingestion: extract text per page from the governance PDFs keeping source +
#   page.
#
# Responsibilities:
#   - Read PDFs from apps/api/data/docs.
#   - Keep source file and page number for every text block.
#
# Implementation Steps:
#   1. Extract text with pdfplumber.
#   2. Normalize Arabic text (shared normalization approach).
#   3. Write chunks to the index builder.
#
# Required Technologies:
#   - pdfplumber
#
# Expected Interfaces:
#   - load_documents(dir) -> list of (text, source, page)
#
# Dependencies:
#   - [WBS 2.6.0 depends on] 1.1.2
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Scanned pages without text layer → skip and log.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Ground report context and risk sections in NDMO / MOH governance
#     documents.
#   - Data preparation: NDMO data management standards PDF (downloaded manually from sdaia.gov.sa
#     in a browser), MOH data-governance policy, Deloitte NDMO summary — stored in
#     apps/api/data/docs.
#   - Evaluation metrics: Top-3 relevance on 10 test questions (AR + EN).
#   - Failure and fallback: Index missing → report sections omit governance context with a note.
#   - Mock-mode behaviour: Fixed snippets in fixtures.
#   - Privacy and security: Public documents only.
#   - Pipeline (preprocess → train → evaluate → validate → compare): ingest → chunk → embed →
#     index → retrieve.
#
# Acceptance Criteria:
#   - [WBS 2.6.0] Top-3 results relevant for 10 test questions (AR + EN); every chunk keeps its
#     source.
#
# Testing Instructions:
#   - [WBS 2.6.0] Retrieval test set.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
