"""Test del runner de evals de punta a punta (incluida la CLI y la guardia de regresión)."""

import json

import pytest

from evals import run_evals


@pytest.mark.evals
class TestRunnerCLI:
    def test_main_pasa_contra_baseline_existente(self, capsys):
        # El baseline versionado en el repo debe estar al día → exit 0.
        assert run_evals.main([]) == 0
        assert "sin regresión" in capsys.readouterr().out

    def test_update_baseline_escribe_archivo(self, tmp_path, monkeypatch, capsys):
        baseline = tmp_path / "baseline.json"
        monkeypatch.setattr(run_evals, "BASELINE", baseline)
        assert run_evals.main(["--update-baseline"]) == 0
        assert json.loads(baseline.read_text())["accuracy"] == 1.0

    def test_detecta_regresion_con_baseline_inflado(self, tmp_path, monkeypatch):
        # Un baseline imposible (accuracy 1.0 exigida y tolerancia 0) fuerza el fallo
        # si la accuracy real bajara; acá validamos la mecánica de la guardia.
        baseline = tmp_path / "baseline.json"
        baseline.write_text(json.dumps({"accuracy": 2.0}))  # baseline irreal
        monkeypatch.setattr(run_evals, "BASELINE", baseline)
        assert run_evals.main([]) == 1  # accuracy real (1.0) < piso (2.0 - 0.05)
