from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

ADMIN_TOKEN = "token-de-teste"


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        uploads_dir=tmp_path / "uploads",
        frontend_dist=tmp_path / "dist",  # inexistente por padrão
        admin_token=ADMIN_TOKEN,
        cors_origins=(),
    )


@pytest.fixture
def app(settings: Settings):
    return create_app(settings)


@pytest.fixture
def client(app) -> TestClient:
    with TestClient(app) as c:  # `with` dispara o lifespan (criação das tabelas + seed)
        yield c


@pytest.fixture
def admin(client: TestClient) -> TestClient:
    client.headers["X-Admin-Token"] = ADMIN_TOKEN
    return client


@pytest.fixture
def db(app, client):
    with app.state.session_factory() as session:
        yield session


@pytest.fixture
def menu(client: TestClient) -> dict:
    return client.get("/api/menu").json()


def product_id(menu: dict, slug: str) -> int:
    for cat in menu["categories"]:
        for p in cat["products"]:
            if p["slug"] == slug:
                return p["id"]
    raise KeyError(slug)
