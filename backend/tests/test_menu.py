"""Cardápio e configurações públicas (dados do seed)."""

from conftest import product_id


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_menu_has_tabs_in_order(menu):
    assert [c["tab_label"] for c in menu["categories"]] == ["Pizza", "Hambúrguer", "Bebidas"]


def test_menu_preserves_original_prices(menu):
    pizzas = {p["slug"]: p for p in menu["categories"][0]["products"]}
    assert pizzas["calabresa"]["price_cents"] == 4990
    assert pizzas["calabresa"]["subtitle"] == "Cebola e azeitonas"


def test_pizza_and_burger_tabs_have_combo_and_build_card(menu):
    pizza, burger, drinks = menu["categories"]
    assert pizza["combo"]["title"] == "PIZZA GRANDE"
    assert pizza["combo"]["price_cents"] == 6490
    assert burger["build"]["title"] == "MONTE SEU BURGER"
    assert drinks["combo"] is None and drinks["build"] is None


def test_pizza_options(menu):
    sizes = menu["pizza"]["sizes"]
    assert [s["slug"] for s in sizes] == ["p", "m", "g", "gg"]
    assert [s["meta"]["slices"] for s in sizes] == [4, 6, 8, 10]
    assert {c["slug"] for c in menu["pizza"]["crusts"]} == {"sem", "catupiry", "chocolate"}
    assert len(menu["pizza"]["flavors"]) == 4


def test_roulette_uses_catalog_prices(menu):
    roulette = menu["roulette"]
    assert len(roulette) == 10
    assert [r["kind"] for r in roulette[:2]] == ["pizza", "burger"]  # intercalado
    first = roulette[0]
    assert first["product_id"] == product_id(menu, "calabresa")
    assert first["price_cents"] == 4990


def test_burger_combo_info(menu):
    assert menu["burger_combo"]["price_cents"] == 1290


def test_unavailable_product_disappears_from_menu_and_roulette(admin, menu):
    pid = product_id(menu, "calabresa")
    admin.put(f"/api/admin/products/{pid}", json={"available": False})

    new_menu = admin.get("/api/menu").json()
    slugs = {p["slug"] for c in new_menu["categories"] for p in c["products"]}
    assert "calabresa" not in slugs
    assert all(r["product_id"] != pid for r in new_menu["roulette"])


def test_public_settings(client):
    settings = client.get("/api/settings").json()
    assert settings["brand.tagline"] == "Duas paixões, um só lugar"
    assert settings["start.title"] == "LANCHES"
    assert settings["pricing.discount_cents"] == 690


def test_private_setting_is_hidden(admin):
    admin.put("/api/admin/settings/secret.key", json={"value": "x", "public": False})
    assert "secret.key" not in admin.get("/api/settings").json()


def test_seed_is_idempotent(app, db):
    from app.models import Product
    from app.seed import seed_if_empty

    before = db.query(Product).count()
    assert seed_if_empty(db) is False
    assert db.query(Product).count() == before
