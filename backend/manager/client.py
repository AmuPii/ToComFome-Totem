"""Cliente administrativo que conecta o Gerenciador ao Totem.

Opera de forma híbrida e transparente:
1. Se o servidor FastAPI do Totem estiver rodando em `api_url` (ex.: `http://127.0.0.1:8000`),
   envia as requisições via HTTP com `X-Admin-Token`.
2. Se o Totem estiver fechado, inicializa a mesma aplicação FastAPI em memória
   conectada ao banco SQLite (`totem.db`) e à pasta `uploads/` compartilhados.

Assim, o lojista pode usar o `Gerenciador.exe` tanto com o Totem aberto quanto fechado,
passando sempre pelas mesmas validações Pydantic e regras de negócio do backend.
"""

from __future__ import annotations

import mimetypes
import os
from pathlib import Path
from typing import Any

import httpx
from fastapi.testclient import TestClient

from app.config import Settings, load_settings
from app.main import create_app


class AdminApiError(RuntimeError):
    """Erro retornado pela API administrativa."""


class AdminClient:
    def __init__(
        self,
        settings: Settings | None = None,
        api_url: str | None = None,
    ) -> None:
        self.settings = settings or load_settings()
        self.api_url = (api_url or os.getenv("TOTEM_API_URL", "http://127.0.0.1:8000")).rstrip("/")
        self._headers = {"X-Admin-Token": self.settings.admin_token}
        self._http = httpx.Client(base_url=self.api_url, headers=self._headers, timeout=4.0)
        self._local_client: TestClient | None = None
        self.mode: str = "local"
        self.check_connection()

    def _ensure_local_client(self) -> TestClient:
        if self._local_client is None:
            app = create_app(self.settings)
            tc = TestClient(app, headers=self._headers)
            tc.__enter__()
            self._local_client = tc
        return self._local_client

    def close(self) -> None:
        self._http.close()
        if self._local_client is not None:
            self._local_client.__exit__(None, None, None)
            self._local_client = None

    def check_connection(self) -> str:
        try:
            resp = self._http.get("/api/health", timeout=0.6)
            if resp.status_code == 200:
                self.mode = "http"
                return self.mode
        except httpx.HTTPError:
            pass
        self._ensure_local_client()
        self.mode = "local"
        return self.mode

    @property
    def status_label(self) -> str:
        if self.mode == "http":
            return f"Totem online ({self.api_url})"
        db_path = self.settings.database_url.removeprefix("sqlite:///")
        return f"Banco local ({Path(db_path).name})"

    def resolve_image_src(self, image_url: str | None) -> str | None:
        """Converte `/uploads/arquivo.png` em caminho local para exibição no Flet."""
        if not image_url:
            return None
        if image_url.startswith(("http://", "https://")):
            return image_url
        if image_url.startswith("/uploads/"):
            filename = image_url.removeprefix("/uploads/")
            local_file = (self.settings.uploads_dir / filename).resolve()
            if local_file.is_file():
                return str(local_file)
            if self.mode == "http":
                return f"{self.api_url}{image_url}"
        return image_url

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        response = None
        if self.mode == "http":
            try:
                response = self._http.request(method, path, **kwargs)
            except httpx.HTTPError:
                self.mode = "local"

        if response is None:
            local = self._ensure_local_client()
            response = local.request(method, path, **kwargs)

        if response.status_code >= 400:
            detail = f"Erro {response.status_code}"
            try:
                payload = response.json()
                if isinstance(payload.get("detail"), str):
                    detail = payload["detail"]
                elif isinstance(payload.get("detail"), list):
                    detail = "; ".join(
                        f"{'.'.join(str(x) for x in err.get('loc', [])[1:])}: {err.get('msg')}"
                        for err in payload["detail"]
                    )
            except Exception:
                detail = response.text or detail
            raise AdminApiError(detail)

        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    # ---- Pedidos ----
    def list_orders(self, status: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"limit": limit}
        if status and status != "all":
            params["status"] = status
        return self._request("GET", "/api/orders", params=params)

    def update_order_status(self, order_id: int, new_status: str) -> dict[str, Any]:
        return self._request("PATCH", f"/api/orders/{order_id}/status", json={"status": new_status})

    # ---- Categorias ----
    def list_categories(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/admin/categories")

    def create_category(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/admin/categories", json=payload)

    def update_category(self, cat_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/api/admin/categories/{cat_id}", json=payload)

    def delete_category(self, cat_id: int) -> None:
        self._request("DELETE", f"/api/admin/categories/{cat_id}")

    # ---- Produtos ----
    def list_products(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/admin/products")

    def create_product(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/admin/products", json=payload)

    def update_product(self, prod_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/api/admin/products/{prod_id}", json=payload)

    def delete_product(self, prod_id: int) -> None:
        self._request("DELETE", f"/api/admin/products/{prod_id}")

    # ---- Combos do Dia ----
    def list_combos(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/admin/combos")

    def create_combo(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/admin/combos", json=payload)

    def update_combo(self, combo_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/api/admin/combos/{combo_id}", json=payload)

    def delete_combo(self, combo_id: int) -> None:
        self._request("DELETE", f"/api/admin/combos/{combo_id}")

    # ---- Opções de Pizza ----
    def list_pizza_options(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/admin/pizza-options")

    def create_pizza_option(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/admin/pizza-options", json=payload)

    def update_pizza_option(self, opt_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/api/admin/pizza-options/{opt_id}", json=payload)

    def delete_pizza_option(self, opt_id: int) -> None:
        self._request("DELETE", f"/api/admin/pizza-options/{opt_id}")

    # ---- Roleta ----
    def list_roulette_items(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/admin/roulette-items")

    def create_roulette_item(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/admin/roulette-items", json=payload)

    def update_roulette_item(self, item_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", f"/api/admin/roulette-items/{item_id}", json=payload)

    def delete_roulette_item(self, item_id: int) -> None:
        self._request("DELETE", f"/api/admin/roulette-items/{item_id}")

    # ---- Configurações / Textos ----
    def list_settings(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/admin/settings")

    def put_setting(
        self,
        key: str,
        value: Any,
        description: str | None = None,
        public: bool | None = True,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {"value": value}
        if description is not None:
            body["description"] = description
        if public is not None:
            body["public"] = public
        return self._request("PUT", f"/api/admin/settings/{key}", json=body)

    # ---- Upload de Imagens ----
    def upload_image(self, file_path: str | Path) -> str:
        path = Path(file_path)
        if not path.is_file():
            raise AdminApiError(f"Arquivo não encontrado: {path}")

        mime, _ = mimetypes.guess_type(path.name)
        if mime == "image/jpg":
            mime = "image/jpeg"
        if mime not in {"image/png", "image/jpeg", "image/webp", "image/gif"}:
            ext_map = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
                ".gif": "image/gif",
            }
            mime = ext_map.get(path.suffix.lower(), "application/octet-stream")

        content = path.read_bytes()
        result = self._request(
            "POST",
            "/api/admin/uploads",
            files={"file": (path.name, content, mime)},
        )
        return result["url"]
