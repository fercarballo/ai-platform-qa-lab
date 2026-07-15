"""E2E: navegador real (Playwright) contra servidor real (uvicorn).

Es la cima de la pirámide: pocos, lentos, pero prueban el sistema entero como lo
vive un usuario — HTML + JS + fetch + API + lógica. Playwright en Python, con
`pytest-playwright`, para demostrar automatización E2E en el mismo lenguaje que
el resto de la suite.

Se marcan `e2e` para poder excluirlos del run rápido. En CI corren en su propio job
(requieren instalar el navegador).
"""

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.e2e
class TestTriageUI:
    def test_clasificar_un_fraude_de_punta_a_punta(self, page: Page, live_server: str):
        page.goto(live_server)

        page.get_by_test_id("message").fill("No reconozco un cobro en mi tarjeta, me robaron")
        page.get_by_test_id("submit").click()

        # El resultado aparece (auto-waiting de Playwright, sin sleeps).
        expect(page.get_by_test_id("result")).to_be_visible()
        expect(page.get_by_test_id("category")).to_have_text("fraude")
        expect(page.get_by_test_id("priority")).to_have_text("alta")

    def test_clasificar_un_caso_tecnico(self, page: Page, live_server: str):
        page.goto(live_server)
        page.get_by_test_id("message").fill("La app no funciona, tira error al hacer login")
        page.get_by_test_id("submit").click()
        expect(page.get_by_test_id("category")).to_have_text("tecnico")

    def test_no_muestra_resultado_sin_input(self, page: Page, live_server: str):
        page.goto(live_server)
        page.get_by_test_id("submit").click()
        # Sin mensaje, el panel de resultado no debe volverse visible.
        expect(page.get_by_test_id("result")).not_to_be_visible()
