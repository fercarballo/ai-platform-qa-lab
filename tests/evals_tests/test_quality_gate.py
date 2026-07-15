"""Evals como test: la calidad del clasificador es un gate, no un extra.

Corre el harness de evals dentro de pytest y afirma que la accuracy supera el
umbral. Así, una regresión en el componente "IA" rompe la suite igual que un bug
de código. Es la traducción de "evaluar un sistema no determinista" a un test.
"""

import pytest

from aiplatform.providers import StubClassifier
from evals.run_evals import report, run

MIN_ACCURACY = 0.9


@pytest.mark.evals
class TestEvalGate:
    def test_accuracy_supera_umbral(self):
        metrics = report(run(StubClassifier()))
        assert metrics["accuracy"] >= MIN_ACCURACY, (
            f"accuracy {metrics['accuracy']} por debajo del umbral {MIN_ACCURACY}"
        )

    def test_no_hay_sobreconfianza_grave(self):
        # El gap de calibración no debería ser muy positivo (modelo sobreconfiado).
        metrics = report(run(StubClassifier()))
        assert metrics["calibration_gap"] <= 0.15
