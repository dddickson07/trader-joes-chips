"""FastAPI app entrypoint."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import chips, combos, dips, products, search

app = FastAPI(title="Trader Joe's Chips & Dips Ranker", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(chips.router)
app.include_router(dips.router)
app.include_router(combos.router)
app.include_router(products.router)
app.include_router(search.router)
