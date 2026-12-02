"""Ponto de entrada da API.

Desenvolvimento:
    uvicorn app.main:app --reload

A fábrica `create_app` permite criar instâncias isoladas (usado nos testes e,
futuramente, pelo launcher do totem).
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError

from .config import Settings, load_settings
from .database import Base, build_engine, build_session_factory
from .routers import admin, public
from .seed import seed_if_empty
from .services.pricing import PricingError


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or load_settings()
    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        Base.metadata.create_all(engine)
        if settings.auto_seed:
            with session_factory() as db:
                seed_if_empty(db)
        yield
        engine.dispose()

    app = FastAPI(
        title="ToComFome Totem API",
        version="0.1.0",
        description="Cardápio, preços e pedidos do totem de autoatendimento.",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ---- erros de domínio -> respostas HTTP --------------------------------
    @app.exception_handler(PricingError)
    async def _pricing_error(_req: Request, exc: PricingError):
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(IntegrityError)
    async def _integrity_error(_req: Request, exc: IntegrityError):
        msg = str(exc.orig).lower()
        if "unique" in msg:
            detail = "Já existe um registro com esse identificador (slug)."
        elif "foreign key" in msg:
            detail = "Operação viola um relacionamento (registro em uso ou referência inexistente)."
        else:
            detail = "Operação viola uma restrição do banco de dados."
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": detail})

    app.include_router(public.router)
    app.include_router(admin.router)

    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=settings.uploads_dir), name="uploads")

    _mount_frontend(app, settings.frontend_dist)
    return app


def _mount_frontend(app: FastAPI, dist: Path) -> None:
    """Serve o build do React (SPA). Rotas desconhecidas caem no index.html,
    para que o React Router trate /pizza, /sacola etc."""
    index = dist / "index.html"
    if not index.is_file():
        return
    dist_root = dist.resolve()

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa(full_path: str):
        if full_path.startswith(("api/", "uploads/")):
            raise HTTPException(status.HTTP_404_NOT_FOUND)
        candidate = (dist_root / full_path).resolve()
        if full_path and candidate.is_file() and candidate.is_relative_to(dist_root):
            return FileResponse(candidate)
        return FileResponse(index)


_default_app: FastAPI | None = None


def __getattr__(name: str):
    """`app.main:app` é criado sob demanda, assim importar `create_app` (testes)
    não cria banco/pastas no caminho padrão como efeito colateral."""
    global _default_app
    if name == "app":
        if _default_app is None:
            _default_app = create_app()
        return _default_app
    raise AttributeError(name)
