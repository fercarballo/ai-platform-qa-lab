"""Modelos de datos (Pydantic v2).

Los esquemas son el contrato de la API: FastAPI los usa para validar la entrada,
serializar la salida y documentar OpenAPI. Al testear, afirmamos contra estos
tipos, no contra dicts sueltos.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class Category(StrEnum):
    FACTURACION = "facturacion"
    TECNICO = "tecnico"
    CUENTA = "cuenta"
    FRAUDE = "fraude"
    OTRO = "otro"


class Priority(StrEnum):
    ALTA = "alta"
    MEDIA = "media"
    BAJA = "baja"


class TriageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000, description="Mensaje del cliente")


class TriageResult(BaseModel):
    category: Category
    priority: Priority
    summary: str
    confidence: float = Field(ge=0.0, le=1.0)
    provider: str = Field(description="Qué clasificador produjo el resultado")


class TransactionIn(BaseModel):
    amount: float
    currency: str
    type: str


class TransactionOut(BaseModel):
    amount: float
    currency: str
    type: str
    amount_ars: float
    signed_amount_ars: float
    is_high_value: bool
