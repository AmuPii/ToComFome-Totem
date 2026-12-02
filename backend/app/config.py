"""Configuração da aplicação, lida de variáveis de ambiente.

Todos os caminhos são resolvidos de forma compatível tanto com execução via
código-fonte quanto empacotada em `.exe` (PyInstaller), garantindo que o
Totem e o Gerenciador compartilhem o mesmo banco SQLite e pasta de uploads.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent


def _default_data_dir() -> Path:
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        # Se o .exe estiver dentro do repositório (ex.: dist/ ou manager/dist/),
        # reutiliza backend/data para compartilhar o banco em desenvolvimento/demo.
        for base in (exe_dir, exe_dir.parent, exe_dir.parent.parent):
            candidate = base / "backend" / "data"
            if candidate.exists() or (base / "backend" / "app").exists():
                return candidate
        return exe_dir / "data"
    return BACKEND_DIR / "data"


def _default_frontend_dist() -> Path:
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        meipass = Path(getattr(sys, "_MEIPASS", exe_dir))
        for candidate in (
            exe_dir / "frontend_dist",
            meipass / "frontend_dist",
            exe_dir / "pizza-burger-totem" / "dist",
            exe_dir.parent / "pizza-burger-totem" / "dist",
            exe_dir.parent.parent / "pizza-burger-totem" / "dist",
        ):
            if (candidate / "index.html").is_file():
                return candidate
        return exe_dir / "frontend_dist"
    return PROJECT_ROOT / "pizza-burger-totem" / "dist"


@dataclass(frozen=True)
class Settings:
    database_url: str
    uploads_dir: Path
    frontend_dist: Path
    admin_token: str
    cors_origins: tuple[str, ...]
    auto_seed: bool = True


def load_settings() -> Settings:
    data_dir = Path(os.getenv("TOTEM_DATA_DIR", _default_data_dir()))
    default_db = f"sqlite:///{(data_dir / 'totem.db').as_posix()}"
    origins = os.getenv("TOTEM_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return Settings(
        database_url=os.getenv("TOTEM_DATABASE_URL", default_db),
        uploads_dir=Path(os.getenv("TOTEM_UPLOADS_DIR", data_dir / "uploads")),
        frontend_dist=Path(os.getenv("TOTEM_FRONTEND_DIST", _default_frontend_dist())),
        admin_token=os.getenv("TOTEM_ADMIN_TOKEN", "troque-este-token"),
        cors_origins=tuple(o.strip() for o in origins.split(",") if o.strip()),
        auto_seed=os.getenv("TOTEM_AUTO_SEED", "1") != "0",
    )
