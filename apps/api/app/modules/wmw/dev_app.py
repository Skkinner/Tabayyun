"""Run Watch Me Work on its own until M1's app/main.py lands. Owner: Member 4. Delete after Day 6.

    cd apps/api
    uvicorn app.modules.wmw.dev_app:app --reload --port 8004

Seeds the Demo B + 3 sample workflows on first start (LLM_MODE=mock by default).
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session

from app.core import db as core_db
from app.routers import events as core_events_router

from . import stubs
from .router import router
from .services import workflows


@asynccontextmanager
async def lifespan(_: FastAPI):
    stubs.create_all()
    core_db.create_all()  # agent_events, for the platform event stream below
    with Session(stubs.engine) as s:
        workflows.seed_demo(s)
    yield


app = FastAPI(title="Tali'a · Watch Me Work (dev)", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"]
)
app.include_router(router)
# The platform's event stream (GET /api/events/stream), so the analysis page can show progress.
app.include_router(core_events_router.router)


@app.get("/health")
def health():
    return {"ok": True, "module": "wmw", "llmMode": stubs.llm_mode()}
