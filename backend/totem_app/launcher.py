"""Sobe o FastAPI em segundo plano e abre o frontend React em janela pywebview.

Uso:
    python totem.py              # abre em tela cheia (modo totem)
    python totem.py --windowed   # abre em janela 520x920 (útil para testes/portfólio)
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import threading
import time
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Sequence

import httpx
import uvicorn
import webview

from app.config import Settings, load_settings
from app.main import create_app


def pick_port(host: str = "127.0.0.1", preferred: int = 8000) -> int:
    """Usa a porta preferida (8000, detectada automaticamente pelo Gerenciador)
    ou escolhe uma porta livre caso a 8000 já esteja em uso."""
    if preferred > 0:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex((host, preferred)) != 0:
                return preferred

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


class EmbeddedServer(AbstractContextManager["EmbeddedServer"]):
    """Executa o Uvicorn numa thread daemon com inicialização e parada limpas."""

    def __init__(
        self,
        settings: Settings | None = None,
        host: str = "127.0.0.1",
        port: int | None = None,
    ) -> None:
        self.settings = settings or load_settings()
        self.host = host
        self.port = port or pick_port(host, preferred=8000)
        self.app = create_app(self.settings)

        # `log_config=None` evita falha do formatter padrão em executáveis `--noconsole`
        config = uvicorn.Config(
            app=self.app,
            host=self.host,
            port=self.port,
            log_level="warning",
            log_config=None,
        )
        self._server = uvicorn.Server(config)
        # Evita captura de sinais fora da main thread
        self._server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
        self._thread: threading.Thread | None = None

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    def start(self, timeout: float = 10.0) -> str:
        self._thread = threading.Thread(target=self._server.run, name="totem-uvicorn", daemon=True)
        self._thread.start()

        deadline = time.monotonic() + timeout
        health_url = f"{self.base_url}/api/health"
        while time.monotonic() < deadline:
            if not self._thread.is_alive():
                raise RuntimeError("O servidor interno do Totem encerrou inesperadamente.")
            try:
                resp = httpx.get(health_url, timeout=0.5)
                if resp.status_code == 200:
                    return self.base_url
            except httpx.HTTPError:
                time.sleep(0.08)

        self.stop()
        raise TimeoutError("Tempo esgotado aguardando o servidor FastAPI iniciar.")

    def stop(self, timeout: float = 5.0) -> None:
        self._server.should_exit = True
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=timeout)

    def __enter__(self) -> EmbeddedServer:
        self.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.stop()


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inicia o ToComFome Totem (FastAPI + pywebview).")
    parser.add_argument(
        "--windowed",
        action="store_true",
        default=os.getenv("TOTEM_WINDOWED", "0") == "1",
        help="Abre em janela vertical (520x920) em vez de tela cheia.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Porta local do servidor FastAPI (padrão: 8000 ou próxima livre).",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=520,
        help="Largura da janela no modo --windowed.",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=920,
        help="Altura da janela no modo --windowed.",
    )
    parser.add_argument(
        "--smoke-out",
        type=str,
        default=None,
        help=argparse.SUPPRESS,
    )
    return parser.parse_args(argv)


def run_totem(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    settings = load_settings()
    index_file = settings.frontend_dist / "index.html"
    if not index_file.is_file():
        raise FileNotFoundError(
            f"Build do React não encontrado em '{settings.frontend_dist}'. "
            "Execute 'npm --prefix pizza-burger-totem run build' antes de abrir o Totem."
        )

    with EmbeddedServer(settings=settings, port=args.port) as server:
        if args.smoke_out:
            spa = httpx.get(f"{server.base_url}/principal", timeout=3.0)
            menu = httpx.get(f"{server.base_url}/api/menu", timeout=3.0)
            Path(args.smoke_out).write_text(
                json.dumps(
                    {
                        "ok": spa.status_code == 200 and menu.status_code == 200,
                        "spa_status": spa.status_code,
                        "categories": len(menu.json().get("categories", [])),
                        "webview_loaded": hasattr(webview, "create_window"),
                    }
                ),
                encoding="utf-8",
            )
            return

        webview.create_window(
            title="ToComFome Totem",
            url=server.base_url,
            width=args.width,
            height=args.height,
            fullscreen=not args.windowed,
            resizable=args.windowed,
            background_color="#FFF7ED",
        )
        webview.start(debug=False)
