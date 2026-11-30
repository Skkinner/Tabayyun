# deploy/

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `deploy/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 5.5.1 Deploy (staging Sun, production Mon) (P0, 2.5 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec – Mon 7 Dec 2026 (Days 6–7)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Deployment assets for one Linux VM (2 vCPU, 4–8 GB RAM) with Docker Compose behind Caddy. Full procedure in docs/deployment.md.

## Responsibilities

- Caddyfile.
- Server .env location and permissions.

## Implementation Steps

1. See docs/deployment.md and docs/runbook.md.

## Required Technologies

- Docker Compose
- Caddy

## Expected Interfaces

- —

## Dependencies

- [WBS 5.5.1 depends on] 5.1.2

## Independent Development Strategy

Member 1 is the upstream for shared services, so this file is built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00). Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each module already ships; never block on module code — integration with modules happens on Day 6 through their public.py / index.ts only.

## Edge Cases

- —

## Acceptance Criteria

- [WBS 5.5.1] Staging up by Sunday 20:00; production smoke of Demos A–C by Monday 16:00; API key absent from client bundle.

## Testing Instructions

- [WBS 5.5.1] Production smoke checklist.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Shared file owned by Member 1 (feature/platform-foundation). Other members never edit it directly: they open an integration request (a PR to M1, labelled "integration-request", or "contracts" for contract changes) as described in docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic; modules plug in through their own routers, features and public APIs.
