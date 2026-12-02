"""Cotação do carrinho e ciclo de vida dos pedidos."""

import pytest

from conftest import product_id

PIZZA_MEDIA_MULTI = {
    "kind": "pizza",
    "size": "m",
    "crust": "catupiry",
    "flavors": {"tl": "calabresa", "tr": "mussarela", "bl": "calabresa", "br": "calabresa"},
}


def test_quote_product_line(client, menu):
    pid = product_id(menu, "cola-2l")
    body = client.post("/api/cart/quote", json={"items": [{"kind": "product", "product_id": pid, "quantity": 2}]}).json()
    assert body["subtotal_cents"] == 2400
    assert body["discount_cents"] == 690
    assert body["total_cents"] == 2400 - 690
    assert body["total_items"] == 2


def test_quote_empty_cart(client):
    body = client.post("/api/cart/quote", json={"items": []}).json()
    assert body["total_cents"] == 0 and body["discount_cents"] == 0


def test_burger_with_combo_adds_combo_price(client, menu):
    pid = product_id(menu, "cheeseburger-classico")
    line = client.post(
        "/api/cart/quote", json={"items": [{"kind": "product", "product_id": pid, "with_combo": True}]}
    ).json()["items"][0]
    assert line["unit_price_cents"] == 2990 + 1290
    assert line["name"] == "Combo Cheeseburger Clássico"


def test_drink_cannot_be_combo(client, menu):
    pid = product_id(menu, "cola-2l")
    r = client.post("/api/cart/quote", json={"items": [{"kind": "product", "product_id": pid, "with_combo": True}]})
    assert r.status_code == 422


def test_pizza_price_and_description(client):
    line = client.post("/api/cart/quote", json={"items": [PIZZA_MEDIA_MULTI]}).json()["items"][0]
    assert line["unit_price_cents"] == 4490  # Média, borda e sabores sem acréscimo
    assert line["name"] == "Pizza Média (2 sabores)"
    assert line["description"] == "Calabresa (3/4) / Mussarela · Borda Catupiry"
    assert line["details"]["slices"] == 6


def test_pizza_price_reflects_admin_surcharges(admin, client):
    options = {(o["kind"], o["slug"]): o["id"] for o in admin.get("/api/admin/pizza-options").json()}
    admin.put(f"/api/admin/pizza-options/{options[('crust', 'catupiry')]}", json={"price_cents": 800})
    admin.put(f"/api/admin/pizza-options/{options[('flavor', 'mussarela')]}", json={"price_cents": 300})
    admin.put(f"/api/admin/pizza-options/{options[('flavor', 'calabresa')]}", json={"price_cents": 200})

    line = client.post("/api/cart/quote", json={"items": [PIZZA_MEDIA_MULTI]}).json()["items"][0]
    assert line["unit_price_cents"] == 4490 + 800 + 300


@pytest.mark.parametrize(
    "field,value",
    [("size", "xxl"), ("crust", "nutella"), ("flavors", {"tl": "x", "tr": "x", "bl": "x", "br": "x"})],
)
def test_invalid_pizza_options(client, field, value):
    line = {**PIZZA_MEDIA_MULTI, field: value}
    assert client.post("/api/cart/quote", json={"items": [line]}).status_code == 422


def test_combo_of_the_day(client, menu):
    combo_id = menu["categories"][0]["combo"]["id"]
    line = client.post("/api/cart/quote", json={"items": [{"kind": "combo", "combo_id": combo_id}]}).json()["items"][0]
    assert line["unit_price_cents"] == 6490
    assert line["name"] == "PIZZA GRANDE + REFRIGERANTE 2L"


def test_quantity_limits(client, menu):
    pid = product_id(menu, "cola-2l")
    for qty in (0, 51):
        r = client.post("/api/cart/quote", json={"items": [{"kind": "product", "product_id": pid, "quantity": qty}]})
        assert r.status_code == 422


def test_unknown_product(client):
    r = client.post("/api/cart/quote", json={"items": [{"kind": "product", "product_id": 9999}]})
    assert r.status_code == 422
    assert "não existe" in r.json()["detail"]


# ------------------------------- pedidos ------------------------------------ #


def _create_order(client, menu, **extra):
    pid = product_id(menu, "bacon-burger")
    payload = {
        "customer_name": "Cliente Teste",
        "items": [{"kind": "product", "product_id": pid, "quantity": 2, "with_combo": True}, PIZZA_MEDIA_MULTI],
        **extra,
    }
    r = client.post("/api/orders", json=payload)
    assert r.status_code == 201, r.text
    return r.json()


def test_create_order_computes_prices_on_server(client, menu):
    order = _create_order(client, menu, customer_name="Ana", payment_method="pix")
    burger_combo = (3490 + 1290) * 2
    assert order["subtotal_cents"] == burger_combo + 4490
    assert order["total_cents"] == burger_combo + 4490 - 690
    assert order["status"] == "pending"
    assert order["number"] == 1
    assert order["customer_name"] == "Ana"
    assert len(order["items"]) == 2


def test_client_cannot_send_its_own_price(client, menu):
    pid = product_id(menu, "cola-2l")
    r = client.post(
        "/api/orders",
        json={"customer_name": "João", "items": [{"kind": "product", "product_id": pid, "price": 1}]},
    )
    assert r.json()["subtotal_cents"] == 1200  # campo "price" é ignorado


@pytest.mark.parametrize("empty_name", [None, "", "   "])
def test_order_accepts_optional_customer_name(client, menu, empty_name):
    pid = product_id(menu, "cola-2l")
    body = {"items": [{"kind": "product", "product_id": pid}]}
    if empty_name is not None:
        body["customer_name"] = empty_name
    r = client.post("/api/orders", json=body)
    assert r.status_code == 201
    assert r.json()["customer_name"] is None


def test_order_requires_items(client):
    assert client.post("/api/orders", json={"customer_name": "Ana", "items": []}).status_code == 422


def test_order_snapshot_survives_price_change(admin, menu):
    order = _create_order(admin, menu)
    pid = product_id(menu, "bacon-burger")
    admin.put(f"/api/admin/products/{pid}", json={"price_cents": 9999, "name": "Outro nome"})

    again = admin.get(f"/api/orders/{order['id']}").json()
    assert again["items"][0]["name"] == "Combo Bacon Burger"
    assert again["total_cents"] == order["total_cents"]


def test_order_numbers_increment(client, menu):
    assert [_create_order(client, menu)["number"] for _ in range(3)] == [1, 2, 3]


def test_list_orders_with_status_filter(client, menu):
    a = _create_order(client, menu)
    _create_order(client, menu)
    client.patch(f"/api/orders/{a['id']}/status", json={"status": "preparing"})

    preparing = client.get("/api/orders", params={"status": "preparing"}).json()
    assert [o["id"] for o in preparing] == [a["id"]]
    assert len(client.get("/api/orders").json()) == 2


def test_status_happy_path(client, menu):
    oid = _create_order(client, menu)["id"]
    for status in ("preparing", "ready", "delivered"):
        r = client.patch(f"/api/orders/{oid}/status", json={"status": status})
        assert r.status_code == 200 and r.json()["status"] == status


@pytest.mark.parametrize("path", [["delivered"], ["cancelled", "preparing"], ["preparing", "pending"]])
def test_invalid_status_transitions(client, menu, path):
    oid = _create_order(client, menu)["id"]
    *ok, bad = path
    for status in ok:
        client.patch(f"/api/orders/{oid}/status", json={"status": status})
    assert client.patch(f"/api/orders/{oid}/status", json={"status": bad}).status_code == 409


def test_order_not_found(client):
    assert client.get("/api/orders/999").status_code == 404
    assert client.patch("/api/orders/999/status", json={"status": "ready"}).status_code == 404
