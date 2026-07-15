"""Unit: el clasificador (el componente "IA"). Herméticos y deterministas."""

import pytest

from aiplatform.providers import StubClassifier
from aiplatform.schemas import Category, Priority


@pytest.fixture
def clf() -> StubClassifier:
    return StubClassifier()


class TestCategoria:
    @pytest.mark.parametrize(
        "message, expected",
        [
            ("No reconozco un cobro, me robaron la tarjeta", Category.FRAUDE),
            ("Quiero un reembolso de una factura duplicada", Category.FACTURACION),
            ("La app tira error al hacer login", Category.TECNICO),
            ("Necesito cambiar la contraseña de mi cuenta", Category.CUENTA),
            ("Hola, buenas tardes", Category.OTRO),
        ],
    )
    def test_clasifica_categoria(self, clf, message, expected):
        assert clf.classify(message).category is expected


class TestPrioridad:
    def test_fraude_es_alta(self, clf):
        assert clf.classify("me robaron, es un fraude").priority is Priority.ALTA

    def test_urgente_eleva_prioridad(self, clf):
        assert clf.classify("es urgente, la factura está mal").priority is Priority.ALTA

    def test_sin_senal_es_baja(self, clf):
        assert clf.classify("hola qué tal").priority is Priority.BAJA


class TestConfianza:
    def test_confianza_en_rango(self, clf):
        assert 0.0 <= clf.classify("error en la app").confidence <= 1.0

    def test_sin_senal_confianza_baja(self, clf):
        assert clf.classify("buenas").confidence < 0.5


class TestResumen:
    def test_resumen_es_primera_oracion(self, clf):
        r = clf.classify("Me robaron la tarjeta. Además la app no anda.")
        assert r.summary == "Me robaron la tarjeta."

    def test_resumen_se_recorta(self, clf):
        largo = "palabra " * 40 + "fraude."
        assert len(clf.classify(largo).summary) <= 120


class TestContrato:
    def test_provider_queda_registrado(self, clf):
        assert clf.classify("hola").provider == "stub-keyword-v1"
