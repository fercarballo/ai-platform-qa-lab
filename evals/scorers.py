"""Scorers: cómo se puntúa la calidad del clasificador sobre el golden dataset.

Cada scorer toma (esperado, obtenido) y devuelve un puntaje 0..1. Separarlos del
runner permite testear cada scorer de forma unitaria y componer varios.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CaseResult:
    id: str
    expected: str
    predicted: str
    confidence: float

    @property
    def correct(self) -> bool:
        return self.expected == self.predicted


def accuracy(results: list[CaseResult]) -> float:
    """Proporción de categorías correctas. La métrica principal."""
    if not results:
        return 0.0
    return sum(1 for r in results if r.correct) / len(results)


def mean_confidence(results: list[CaseResult]) -> float:
    if not results:
        return 0.0
    return sum(r.confidence for r in results) / len(results)


def calibration_gap(results: list[CaseResult]) -> float:
    """Diferencia entre confianza media y accuracy real.

    Un modelo bien calibrado no debería estar mucho más "seguro" de lo que acierta.
    Un gap alto y positivo es una señal de sobreconfianza — algo que solo se ve
    midiendo, no mirando respuestas sueltas.
    """
    return round(mean_confidence(results) - accuracy(results), 4)
