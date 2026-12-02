"""Testes do servidor embarcado e launcher do Totem."""

from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest

from manager.client import AdminClient
from totem_app.launcher import EmbeddedServer, parse_args, pick_port, run_totem


def test_pick_port_returns_valid_port():
    port = pick_port("127.0.0.1", preferred=0)
    assert isinstance(port, int) and port > 0


def test_parse_args_flags():
    ns = parse_args(["--windowed", "--width", "600", "--height", "900"])
    assert ns.windowed is True
    assert ns.width == 600 and ns.height == 900


def test_embedded_server_serves_spa_and_connects_with_live_manager(settings):
    settings.frontend_dist.mkdir(parents=True, exist_ok=True)
    (settings.frontend_dist / "index.html").write_text("<!doctype html><div id='root'></div>")

    free_port = pick_port("127.0.0.1", preferred=18951)
    with EmbeddedServer(settings=settings, port=free_port) as server:
        r_spa = httpx.get(f"{server.base_url}/principal")
        assert r_spa.status_code == 200 and "id='root'" in r_spa.text

        api = AdminClient(settings=settings, api_url=server.base_url)
        try:
            assert api.mode == "http"
            assert server.base_url in api.status_label
            api.put_setting("brand.tagline", "Ao Vivo!")
            live_settings = httpx.get(f"{server.base_url}/api/settings").json()
            assert live_settings["brand.tagline"] == "Ao Vivo!"
        finally:
            api.close()


def test_run_totem_raises_if_dist_missing(settings, monkeypatch):
    monkeypatch.setattr("totem_app.launcher.load_settings", lambda: settings)
    with pytest.raises(FileNotFoundError, match="Build do React"):
        run_totem(["--windowed"])


def test_run_totem_opens_pywebview_with_fullscreen_or_windowed(settings, monkeypatch):
    settings.frontend_dist.mkdir(parents=True, exist_ok=True)
    (settings.frontend_dist / "index.html").write_text("<html></html>")
    monkeypatch.setattr("totem_app.launcher.load_settings", lambda: settings)

    calls: dict = {}

    def fake_create_window(**kwargs):
        calls["window"] = kwargs

    def fake_start(**kwargs):
        calls["start"] = kwargs
        resp = httpx.get(f"{calls['window']['url']}/api/health")
        assert resp.status_code == 200

    with patch("totem_app.launcher.webview.create_window", side_effect=fake_create_window), patch(
        "totem_app.launcher.webview.start", side_effect=fake_start
    ):
        run_totem(["--windowed", "--port", str(pick_port("127.0.0.1", 18952))])

    assert calls["window"]["fullscreen"] is False
    assert calls["window"]["title"] == "ToComFome Totem"
