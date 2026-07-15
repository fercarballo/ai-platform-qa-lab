"""Runner de evals: corre el clasificador sobre el golden dataset y evalúa regresión.

Uso:
    python -m evals.run_evals            # evalúa contra el baseline guardado
    python -m evals.run_evals --update-baseline   # fija el baseline actual

Devuelve exit 0 si la calidad se mantiene, 1 si hay regresión respecto del baseline.
Pensado para correr como paso de CI: es el guardián de calidad del componente "IA".
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Permite ejecutarlo tanto como módulo (`python -m evals.run_evals`) como script.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from aiplatform.providers import Classifier, StubClassifier  # noqa: E402
from evals.scorers import CaseResult, accuracy, calibration_gap, mean_confidence  # noqa: E402

EVALS_DIR = Path(__file__).resolve().parent
DATASET = EVALS_DIR / "dataset.jsonl"
BASELINE = EVALS_DIR / "baseline.json"

# Cuánto puede caer la accuracy respecto del baseline antes de considerarlo regresión.
REGRESSION_TOLERANCE = 0.05


def load_dataset() -> list[dict]:
    return [json.loads(line) for line in DATASET.read_text().splitlines() if line.strip()]


def run(classifier: Classifier) -> list[CaseResult]:
    results = []
    for case in load_dataset():
        pred = classifier.classify(case["message"])
        results.append(
            CaseResult(
                id=case["id"],
                expected=case["expected_category"],
                predicted=pred.category.value,
                confidence=pred.confidence,
            )
        )
    return results


def report(results: list[CaseResult]) -> dict:
    return {
        "n": len(results),
        "accuracy": round(accuracy(results), 4),
        "mean_confidence": round(mean_confidence(results), 4),
        "calibration_gap": calibration_gap(results),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args(argv)

    results = run(StubClassifier())
    metrics = report(results)

    print("=== Eval report ===")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
    fallos = [r for r in results if not r.correct]
    if fallos:
        print("  casos incorrectos:")
        for r in fallos:
            print(f"    {r.id}: esperado={r.expected} predicho={r.predicted}")

    if args.update_baseline:
        BASELINE.write_text(json.dumps({"accuracy": metrics["accuracy"]}, indent=2) + "\n")
        print(f"\n✅ baseline actualizado: accuracy={metrics['accuracy']}")
        return 0

    if not BASELINE.exists():
        print("\n⚠️ no hay baseline. Corré con --update-baseline para fijarlo.")
        return 1

    baseline_acc = json.loads(BASELINE.read_text())["accuracy"]
    floor = baseline_acc - REGRESSION_TOLERANCE
    print(f"\n  baseline accuracy: {baseline_acc} | piso permitido: {round(floor, 4)}")

    if metrics["accuracy"] < floor:
        print(f"❌ REGRESIÓN: accuracy {metrics['accuracy']} < piso {round(floor, 4)}")
        return 1
    print("✅ sin regresión: la calidad se mantiene sobre el baseline")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
