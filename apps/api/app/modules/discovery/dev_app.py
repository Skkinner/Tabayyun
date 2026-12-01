import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.modules.discovery.router import router

app = FastAPI(title="Tali'a discovery module (local development app)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health")
def health():
    return {"ok": True, "llmMode": os.getenv("LLM_MODE", "mock")}
