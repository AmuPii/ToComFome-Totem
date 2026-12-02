"""Rotas de administração: autenticação, CRUD, configurações, uploads e SPA."""

import pytest

from conftest import product_id

PNG_1PX = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f"
    b"\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
)


@pytest.mark.parametrize("token", [None, "errado"])
def test_admin_requires_token(client, token):
    headers = {"X-Admin-Token": token} if token else {}
    assert client.get("/api/admin/products", headers=headers).status_code == 401


def test_list_includes_unavailable_products(admin, menu):
    pid = product_id(menu, "margherita")
    admin.put(f"/api/admin/products/{pid}", json={"available": False})
    products = admin.get("/api/admin/products").json()
    assert any(p["id"] == pid and p["available"] is False for p in products)


def test_product_crud(admin):
    categories = {c["slug"]: c["id"] for c in admin.get("/api/admin/categories").json()}
    new = {
        "slug": "pizza-doce",
        "category_id": categories["pizzas"],
        "name": "Chocolate com Morango",
        "price_cents": 5990,
        "emoji": "🍫",
    }
    created = admin.post("/api/admin/products", json=new)
    assert created.status_code == 201
    pid = created.json()["id"]

    updated = admin.put(f"/api/admin/products/{pid}", json={"price_cents": 6190}).json()
    assert updated["price_cents"] == 6190
    assert updated["name"] == "Chocolate com Morango"  # atualização parcial

    menu = admin.get("/api/menu").json()
    assert any(p["slug"] == "pizza-doce" for p in menu["categories"][0]["products"])

    assert admin.delete(f"/api/admin/products/{pid}").status_code == 204
    assert admin.get(f"/api/admin/products/{pid}").status_code == 404


def test_product_validation(admin):
    bad = {"slug": "Com Espaço", "category_id": 1, "name": "X", "price_cents": -1}
    assert admin.post("/api/admin/products", json=bad).status_code == 422


def test_duplicate_slug_conflict(admin):
    dup = {"slug": "calabresa", "category_id": 1, "name": "Outra", "price_cents": 100}
    r = admin.post("/api/admin/products", json=dup)
    assert r.status_code == 409


def test_cannot_delete_category_with_products(admin):
    categories = {c["slug"]: c["id"] for c in admin.get("/api/admin/categories").json()}
    assert admin.delete(f"/api/admin/categories/{categories['bebidas']}").status_code == 409


def test_product_with_invalid_category(admin):
    r = admin.post("/api/admin/products", json={"slug": "x", "category_id": 999, "name": "X", "price_cents": 1})
    assert r.status_code == 409


def test_roulette_item_crud(admin, menu):
    pid = product_id(menu, "cola-2l")
    created = admin.post("/api/admin/roulette-items", json={"product_id": pid, "label": "Colinha"}).json()
    roulette = {r["id"]: r for r in admin.get("/api/menu").json()["roulette"]}
    new = roulette[created["id"]]
    assert new["label"] == "Colinha" and new["kind"] == "drink" and new["price_cents"] == 1200
    assert admin.delete(f"/api/admin/roulette-items/{created['id']}").status_code == 204


def test_update_setting_changes_screen_text_and_pricing(admin, menu):
    admin.put("/api/admin/settings/roulette.title", json={"value": "Roleta Maluca"})
    admin.put("/api/admin/settings/pricing.discount_cents", json={"value": 0})
    assert admin.get("/api/settings").json()["roulette.title"] == "Roleta Maluca"

    pid = product_id(menu, "cola-2l")
    quote = admin.post("/api/cart/quote", json={"items": [{"kind": "product", "product_id": pid}]}).json()
    assert quote["total_cents"] == 1200


def test_admin_settings_list_has_descriptions(admin):
    settings = {s["key"]: s for s in admin.get("/api/admin/settings").json()}
    assert settings["pricing.tax_rate"]["description"]


def test_upload_image_and_serve_it(admin):
    r = admin.post("/api/admin/uploads", files={"file": ("foto.png", PNG_1PX, "image/png")})
    assert r.status_code == 201
    url = r.json()["url"]
    assert url.startswith("/uploads/") and url.endswith(".png")

    served = admin.get(url)
    assert served.status_code == 200 and served.content == PNG_1PX


def test_upload_rejects_wrong_type(admin):
    r = admin.post("/api/admin/uploads", files={"file": ("x.txt", b"hello", "text/plain")})
    assert r.status_code == 415


def test_upload_rejects_fake_image(admin):
    r = admin.post("/api/admin/uploads", files={"file": ("x.png", b"<script>", "image/png")})
    assert r.status_code == 415


def test_upload_requires_token(client):
    r = client.post("/api/admin/uploads", files={"file": ("foto.png", PNG_1PX, "image/png")})
    assert r.status_code == 401


def test_serves_react_build_with_spa_fallback(settings):
    from fastapi.testclient import TestClient

    from app.main import create_app

    settings.frontend_dist.mkdir()
    (settings.frontend_dist / "index.html").write_text("<div id=root></div>")
    (settings.frontend_dist / "app.js").write_text("console.log(1)")

    with TestClient(create_app(settings)) as c:
        assert c.get("/").text == "<div id=root></div>"
        assert c.get("/sacola").text == "<div id=root></div>"  # rota do React Router
        assert c.get("/app.js").text == "console.log(1)"
        assert c.get("/api/nao-existe").status_code == 404
        assert c.get("/api/health").json() == {"status": "ok"}
