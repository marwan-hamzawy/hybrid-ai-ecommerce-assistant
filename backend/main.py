from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.chat import router as chat_router
from backend.services.notebook_pipeline import initialize_pipeline


logging.basicConfig(level=logging.INFO)

app = FastAPI(title="E-commerce Assistant Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)


@app.on_event("startup")
def startup() -> None:
    initialize_pipeline()


@app.get("/api/health")
def health() -> dict[str, bool | str]:
    initialize_pipeline()
    return {"ready": True, "service": "customed"}
