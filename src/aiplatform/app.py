"""Aplicación FastAPI: la capa HTTP delgada sobre la lógica de negocio.

Endpoints:
- GET  /            → UI mínima (para los tests E2E con Playwright)
- GET  /health      → liveness
- POST /api/triage  → clasifica un mensaje de soporte (el componente "IA")
- POST /api/transform → normaliza/enriquece una transacción

La app no contiene reglas de negocio: solo valida (vía Pydantic), delega en los
servicios y traduce errores de dominio a códigos HTTP.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from .schemas import TransactionIn, TransactionOut, TriageRequest, TriageResult
from .services import TriageService, transform_transaction

app = FastAPI(title="AI Platform QA Lab", version="1.0.0")
_triage_service = TriageService()

_STATIC = Path(__file__).parent / "static"


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return (_STATIC / "index.html").read_text(encoding="utf-8")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/triage", response_model=TriageResult)
def triage(request: TriageRequest) -> TriageResult:
    return _triage_service.triage(request)


@app.post("/api/transform", response_model=TransactionOut)
def transform(tx: TransactionIn) -> TransactionOut:
    try:
        return transform_transaction(tx)
    except ValueError as exc:
        # Regla de dominio violada → 422 (entidad no procesable).
        raise HTTPException(status_code=422, detail=str(exc)) from exc
