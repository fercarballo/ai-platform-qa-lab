"""Proveedores de clasificación (el componente "IA" de la plataforma).

Decisión de diseño central: la clasificación está detrás de un `Protocol`
(`Classifier`). La app usa un `StubClassifier` determinista por defecto, para que
toda la pirámide de testing sea **hermética y sin API keys**. Cambiar a un LLM real
es implementar el mismo Protocol — sin tocar la app ni los tests de las otras capas.

Por qué un stub y no un LLM real en el repo:
- La pirámide (unit/integración/e2e) exige determinismo; un LLM rompería eso.
- Las **evals** son justamente el lugar donde se evalúa un componente no determinista,
  y el harness es agnóstico del proveedor: apuntalo a un LLM y funciona igual.
"""

from __future__ import annotations

import re
from typing import Protocol

from .schemas import Category, Priority, TriageResult

# Léxico por categoría. En un LLM esto sería el modelo; acá es explícito y auditable.
_KEYWORDS: dict[Category, set[str]] = {
    Category.FRAUDE: {
        "fraude", "robo", "robaron", "estafa", "no reconozco", "hackearon", "desconocido",
    },
    Category.FACTURACION: {
        "factura", "cobro", "cobraron", "reembolso", "pago", "debito", "tarjeta",
    },
    Category.TECNICO: {"error", "falla", "no funciona", "bug", "app", "carga", "pantalla", "login"},
    Category.CUENTA: {"cuenta", "contraseña", "clave", "usuario", "perfil", "datos", "bloqueada"},
}

# Palabras que elevan la prioridad sin importar la categoría.
_URGENT = {"urgente", "fraude", "robo", "robaron", "estafa", "hackearon", "no puedo operar"}


def _first_sentence(text: str, max_len: int = 120) -> str:
    """Resumen barato: primera oración, recortada. Determinista y testeable."""
    sentence = re.split(r"(?<=[.!?])\s", text.strip(), maxsplit=1)[0]
    sentence = sentence.strip()
    return sentence if len(sentence) <= max_len else sentence[: max_len - 1].rstrip() + "…"


class Classifier(Protocol):
    """Contrato que cualquier proveedor (stub o LLM) debe cumplir."""

    name: str

    def classify(self, message: str) -> TriageResult: ...


class StubClassifier:
    """Clasificador determinista por palabras clave. Sustituto de un LLM."""

    name = "stub-keyword-v1"

    def classify(self, message: str) -> TriageResult:
        text = message.lower()

        # Puntaje por categoría = cantidad de keywords presentes.
        scores: dict[Category, int] = {}
        for category, words in _KEYWORDS.items():
            hits = sum(1 for w in words if w in text)
            if hits:
                scores[category] = hits

        if not scores:
            category, confidence = Category.OTRO, 0.3
        else:
            category = max(scores, key=lambda c: scores[c])
            total = sum(scores.values())
            # Confianza = proporción del ganador sobre el total de señales (0.5..1.0).
            confidence = round(0.5 + 0.5 * (scores[category] / total), 2)

        # Prioridad: fraude o palabras urgentes → alta; media si hay señal; baja si no.
        if category is Category.FRAUDE or any(u in text for u in _URGENT):
            priority = Priority.ALTA
        elif scores:
            priority = Priority.MEDIA
        else:
            priority = Priority.BAJA

        return TriageResult(
            category=category,
            priority=priority,
            summary=_first_sentence(message),
            confidence=confidence,
            provider=self.name,
        )
