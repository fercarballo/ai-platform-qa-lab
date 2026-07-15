"""Integración: la API completa in-process (FastAPI TestClient).

Verifica el contrato HTTP real: status codes, forma de la respuesta, validación
de Pydantic. Una capa por encima del unit — acá importa el wiring, no la lógica.
"""

import pytest


@pytest.mark.integration
class TestHealth:
    def test_health_ok(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json() == {"status": "ok"}


@pytest.mark.integration
class TestTriageEndpoint:
    def test_triage_devuelve_contrato_completo(self, client):
        r = client.post("/api/triage", json={"message": "No reconozco un cobro, me robaron"})
        assert r.status_code == 200
        body = r.json()
        assert set(body) == {"category", "priority", "summary", "confidence", "provider"}
        assert body["category"] == "fraude"
        assert body["priority"] == "alta"

    def test_mensaje_vacio_es_422(self, client):
        # Pydantic rechaza min_length=1 antes de tocar la lógica.
        assert client.post("/api/triage", json={"message": ""}).status_code == 422

    def test_falta_campo_es_422(self, client):
        assert client.post("/api/triage", json={}).status_code == 422


@pytest.mark.integration
class TestTransformEndpoint:
    def test_transform_ok(self, client):
        r = client.post("/api/transform", json={"amount": 10, "currency": "USD", "type": "credit"})
        assert r.status_code == 200
        assert r.json()["amount_ars"] == 10000

    @pytest.mark.parametrize(
        "payload",
        [
            {"amount": -5, "currency": "USD", "type": "credit"},
            {"amount": 10, "currency": "BTC", "type": "credit"},
            {"amount": 10, "currency": "USD", "type": "transfer"},
        ],
    )
    def test_reglas_de_dominio_dan_422(self, client, payload):
        assert client.post("/api/transform", json=payload).status_code == 422


@pytest.mark.integration
class TestUI:
    def test_home_sirve_html(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert 'data-testid="submit"' in r.text
