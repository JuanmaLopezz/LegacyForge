"""Opt-in real browser exercise. Set LEGACYFORGE_BROWSER to a local Chromium executable."""

import os
import secrets
import socket
import threading
import time

import pytest

pytestmark = pytest.mark.skipif(
    not os.environ.get("LEGACYFORGE_BROWSER"), reason="local Chromium required"
)


def test_browser_workflow(tmp_path):
    import uvicorn
    from playwright.sync_api import expect, sync_playwright

    from legacyforge.knowledge import Knowledge
    from legacyforge.web import create_app
    from legacyforge.workspace import Workspace

    writer, reader = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    server = uvicorn.Server(
        uvicorn.Config(
            create_app(Knowledge(Workspace(tmp_path, "demo")), writer, reader),
            log_level="error",
            access_log=False,
        )
    )
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            with sync_playwright() as driver:
                browser = driver.chromium.launch(
                    executable_path=os.environ["LEGACYFORGE_BROWSER"], headless=True
                )
                page = browser.new_page(viewport={"width": 390, "height": 844})
                errors, external = [], []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on(
                    "request",
                    lambda req: (
                        external.append(req.url) if not req.url.startswith(url + "/") else None
                    ),
                )
                page.goto(url)
                page.get_by_label("Clave de acceso al proyecto").fill(writer)
                page.get_by_role("button", name="Conectar", exact=True).click()
                page.get_by_role("button", name="Documentos", exact=True).click()
                sample = "Manual de liquidación: <em>texto literal</em>"
                page.get_by_label("Indexar un documento").set_input_files(
                    {"name": "demo.md", "mimeType": "text/markdown", "buffer": sample.encode()}
                )
                page.get_by_role("button", name="Indexar", exact=True).click()
                expect(page.get_by_role("status")).to_contain_text("Indexado")
                page.get_by_role("button", name="Buscar", exact=True).click()
                page.get_by_label("Buscar en el proyecto").fill("liquidación")
                page.get_by_role("button", name="Buscar fuentes").click()
                page.get_by_role("button", name="Abrir cita").click()
                expect(page.get_by_role("dialog")).to_contain_text(sample)
                assert page.locator("#excerpt em").count() == 0
                page.get_by_role("button", name="Cerrar detalle").click()
                page.locator("summary").click()
                page.get_by_role("button", name="liquidación", exact=True).click()
                expect(page.locator("article")).to_have_count(1)
                page.get_by_role("button", name="Desconectar").click()
                page.get_by_label("Clave de acceso al proyecto").fill(reader)
                page.get_by_role("button", name="Conectar", exact=True).click()
                expect(page.locator("#history")).to_be_hidden()
                page.get_by_role("button", name="Documentos", exact=True).click()
                expect(page.locator("#documents li")).to_have_count(1)
                expect(page.locator("#upload")).to_be_hidden()
                assert page.get_by_role("button", name="Borrar").count() == 0
                page.get_by_role("button", name="Desconectar").click()
                page.set_viewport_size({"width": 1200, "height": 800})
                page.get_by_label("Clave de acceso al proyecto").fill(writer)
                page.get_by_role("button", name="Conectar", exact=True).click()
                page.get_by_role("button", name="Documentos", exact=True).click()
                page.get_by_role("button", name="Borrar", exact=True).click()
                page.get_by_role("button", name="Confirmar borrado").click()
                expect(page.get_by_role("status")).to_contain_text("eliminado")
                expect(page.locator("#documents li")).to_have_count(0)
                assert not errors and not external
                browser.close()
        finally:
            server.should_exit = True
            thread.join(10)
