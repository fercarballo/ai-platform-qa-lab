"""Unit: los scorers de las evals. Testear al que mide es parte del trabajo."""

from evals.scorers import CaseResult, accuracy, calibration_gap, mean_confidence


def _r(expected, predicted, confidence=0.9):
    return CaseResult(id="x", expected=expected, predicted=predicted, confidence=confidence)


class TestAccuracy:
    def test_todo_correcto_es_1(self):
        rs = [_r("a", "a"), _r("b", "b")]
        assert accuracy(rs) == 1.0

    def test_mitad_es_0_5(self):
        rs = [_r("a", "a"), _r("b", "x")]
        assert accuracy(rs) == 0.5

    def test_lista_vacia_es_0(self):
        assert accuracy([]) == 0.0


class TestCalibracion:
    def test_sobreconfianza_da_gap_positivo(self):
        # Predice todo mal pero con confianza alta → gap positivo (sobreconfiado).
        rs = [_r("a", "x", 0.9), _r("b", "y", 0.9)]
        assert calibration_gap(rs) > 0

    def test_bien_calibrado_gap_cercano_a_cero(self):
        rs = [_r("a", "a", 1.0), _r("b", "b", 1.0)]
        assert calibration_gap(rs) == 0.0


class TestConfianzaMedia:
    def test_promedia_confianzas(self):
        assert mean_confidence([_r("a", "a", 0.8), _r("b", "b", 1.0)]) == 0.9
