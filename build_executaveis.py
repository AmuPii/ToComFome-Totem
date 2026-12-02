"""Gera os executáveis Windows (.exe) do projeto usando PyInstaller e Flet Pack:

1. `dist/GerenciadorTotem.exe` — Painel Administrativo Desktop em Flet
2. `dist/ToComFomeTotem.exe`   — Totem Cliente (FastAPI + React build em pywebview)

Uso:
    backend\.venv\Scripts\python build_executaveis.py          # gera ambos
    backend\.venv\Scripts\python build_executaveis.py --only manager
    backend\.venv\Scripts\python build_executaveis.py --only totem
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND_DIST = ROOT / "pizza-burger-totem" / "dist"
DIST_OUT = ROOT / "dist"


def _run(cmd: list[str]) -> None:
    print("\n>>>", " ".join(f'"{c}"' if " " in c else c for c in cmd))
    subprocess.run(cmd, cwd=ROOT, check=True)


def build_manager() -> Path:
    """Empacota o Painel Gerenciador Flet em `dist/GerenciadorTotem.exe`.

    Usa um diretório temporário como `--distpath` porque `flet pack -y` limpa
    a pasta de destino inteira, o que apagaria `ToComFomeTotem.exe`.
    """
    exe_name = "GerenciadorTotem.exe" if sys.platform == "win32" else "GerenciadorTotem"
    flet_exe = Path(sys.executable).parent / ("flet.exe" if sys.platform == "win32" else "flet")

    with tempfile.TemporaryDirectory() as tmp_dist:
        cmd = [
            str(flet_exe),
            "pack",
            str(ROOT / "gerenciador.py"),
            "-n",
            "GerenciadorTotem",
            "--distpath",
            tmp_dist,
            "--product-name",
            "ToComFome Gerenciador",
            "--file-description",
            "Painel Administrativo do ToComFome Totem",
            "-y",
            "--pyinstaller-build-args",
            f"--paths={BACKEND}",
            "--hidden-import=app.main",
        ]
        _run(cmd)
        DIST_OUT.mkdir(parents=True, exist_ok=True)
        target = DIST_OUT / exe_name
        shutil.copy2(Path(tmp_dist) / exe_name, target)

    print(f"[OK] Gerenciador gerado em: {target}")
    return target


def build_totem() -> Path:
    """Empacota o Launcher do Totem (FastAPI + React dist + pywebview) em `dist/ToComFomeTotem.exe`."""
    if not (FRONTEND_DIST / "index.html").is_file():
        raise FileNotFoundError(
            f"Build do React não encontrado em {FRONTEND_DIST}. "
            "Rode 'npm --prefix pizza-burger-totem run build' primeiro."
        )

    sep = ";" if sys.platform == "win32" else ":"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--noconsole",
        "--name",
        "ToComFomeTotem",
        "--distpath",
        str(DIST_OUT),
        "--paths",
        str(BACKEND),
        "--add-data",
        f"{FRONTEND_DIST}{sep}frontend_dist",
        "--hidden-import",
        "app.main",
        "--hidden-import",
        "totem_app.launcher",
        "--collect-submodules",
        "webview",
        str(ROOT / "totem.py"),
    ]
    _run(cmd)
    exe = DIST_OUT / ("ToComFomeTotem.exe" if sys.platform == "win32" else "ToComFomeTotem")
    print(f"[OK] Totem gerado em: {exe}")
    return exe


def main() -> None:
    parser = argparse.ArgumentParser(description="Empacota os executáveis do ToComFome Totem.")
    parser.add_argument(
        "--only",
        choices=("all", "manager", "totem"),
        default="all",
        help="Qual executável gerar (padrão: all).",
    )
    args = parser.parse_args()

    DIST_OUT.mkdir(parents=True, exist_ok=True)
    if args.only in ("all", "manager"):
        build_manager()
    if args.only in ("all", "totem"):
        build_totem()


if __name__ == "__main__":
    main()
