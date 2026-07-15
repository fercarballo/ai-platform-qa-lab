"""Lógica de negocio, independiente de FastAPI.

Separar la lógica del framework web permite testearla como funciones puras (unit),
sin levantar un servidor ni un cliente HTTP. La capa de API (`app.py`) solo orquesta.
"""

from __future__ import annotations

from .providers import Classifier, StubClassifier
from .schemas import TransactionIn, TransactionOut, TriageRequest, TriageResult

USD_TO_ARS = 1000.0
HIGH_VALUE_THRESHOLD_ARS = 1_000_000.0
_SUPPORTED_CURRENCIES = {"ARS", "USD"}
_SUPPORTED_TYPES = {"credit", "debit"}


class TriageService:
    """Envuelve al clasificador. Recibe el proveedor por inyección (testeable)."""

    def __init__(self, classifier: Classifier | None = None):
        self._classifier = classifier or StubClassifier()

    def triage(self, request: TriageRequest) -> TriageResult:
        return self._classifier.classify(request.message)


def transform_transaction(tx: TransactionIn) -> TransactionOut:
    """Normaliza y enriquece una transacción. Reglas de negocio puras."""
    if tx.currency not in _SUPPORTED_CURRENCIES:
        raise ValueError(f"moneda no soportada: {tx.currency}")
    if tx.type not in _SUPPORTED_TYPES:
        raise ValueError(f"tipo no soportado: {tx.type}")
    if tx.amount <= 0:
        raise ValueError("amount debe ser positivo")

    amount_ars = tx.amount if tx.currency == "ARS" else tx.amount * USD_TO_ARS
    signed = amount_ars if tx.type == "credit" else -amount_ars
    return TransactionOut(
        amount=tx.amount,
        currency=tx.currency,
        type=tx.type,
        amount_ars=amount_ars,
        signed_amount_ars=signed,
        is_high_value=amount_ars >= HIGH_VALUE_THRESHOLD_ARS,
    )
