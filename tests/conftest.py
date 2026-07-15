"""Fixtures compartidas para toda la pirámide.

- `client`      → TestClient in-process para tests de integración (sin red real).
- `live_server` → levanta uvicorn en un thread para los tests E2E con Playwright,
                  que necesitan un servidor HTTP de verdad y un navegador real.
"""

from __future__ import annotations

import socket
import threading
import time

import pytest
import uvicorn
from fastapi.testclient import TestClient

from aiplatform import app


# --------------------------------------------------------------------------- #
# Integración (in-process)
# --------------------------------------------------------------------------- #
@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


# --------------------------------------------------------------------------- #
# E2E (servidor real + navegador real)
# --------------------------------------------------------------------------- #
def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class _ThreadedServer(uvicorn.Server):
    """uvicorn en un thread daemon, con arranque/parada controlados desde el test."""

    def install_signal_handlers(self) -> None:  # no tocar señales fuera del main thread
        pass


@pytest.fixture(scope="session")
def live_server():
    port = _free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = _ThreadedServer(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    # Esperar a que el servidor esté aceptando conexiones (hasta 5s).
    deadline = time.monotonic() + 5
    while not server.started and time.monotonic() < deadline:
        time.sleep(0.05)
    if not server.started:
        raise RuntimeError("el servidor de prueba no arrancó a tiempo")

    yield f"http://127.0.0.1:{port}"

    server.should_exit = True
    thread.join(timeout=5)


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "unit: herméticos, lógica pura")
    config.addinivalue_line("markers", "integration: API in-process con TestClient")
    config.addinivalue_line("markers", "e2e: navegador real contra servidor real")
    config.addinivalue_line("markers", "evals: calidad del componente de IA")
