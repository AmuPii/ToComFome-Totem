"""Testes do Painel Gerenciador (formatação, cliente híbrido e views Flet)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from manager.client import AdminApiError, AdminClient
from manager.formatting import cents_to_brl, cents_to_brl_input, parse_brl_to_cents, slugify
from manager.ui import build_manager_ui
from manager.views_catalog import CategoriesAndCombosView, ProductsView
from manager.views_orders import OrdersView
from manager.views_pizza_roulette import PizzaOptionsView, RouletteView
from manager.views_settings import SettingsView

PNG_1PX = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f"
    b"\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
)


class DummyPage:
    """Dublê leve de `ft.Page` para exercitar construção e atualização das views em testes."""

    def __init__(self) -> None:
        self.title = ""
        self.theme_mode = None
        self.bgcolor = None
        self.padding = None
        self.theme = None
        self.window = SimpleNamespace(width=0, height=0, min_width=0, min_height=0)
        self.services: list = []
        self.dialogs: list = []
        self.controls: list = []
        self.on_close = None
        self.updates = 0

    def add(self, *controls) -> None:
        self.controls.extend(controls)

    def update(self) -> None:
        self.updates += 1

    def show_dialog(self, dlg) -> None:
        self.dialogs.append(dlg)

    def pop_dialog(self) -> None:
        if self.dialogs:
            self.dialogs.pop()

    def run_task(self, coro) -> None:
        coro.close()


# ---- Formatação ----


def test_brl_formatting_and_parsing():
    assert cents_to_brl(4990) == "R$ 49,90"
    assert cents_to_brl(123456) == "R$ 1.234,56"
    assert cents_to_brl_input(690) == "6,90"
    assert parse_brl_to_cents("49,90") == 4990
    assert parse_brl_to_cents("R$ 1.234,56") == 123456
    assert parse_brl_to_cents("12.5") == 1250


def test_parse_brl_rejects_invalid_and_negative():
    with pytest.raises(ValueError):
        parse_brl_to_cents("")
    with pytest.raises(ValueError):
        parse_brl_to_cents("-10,00")
    with pytest.raises(ValueError):
        parse_brl_to_cents("abc")


def test_slugify_handles_accents_and_symbols():
    assert slugify("Frango com Catupiry!") == "frango-com-catupiry"
    assert slugify("   ") == "item"


# ---- AdminClient (modo local direto no banco quando servidor não está aberto) ----


def test_admin_client_falls_back_to_local_db_and_manages_catalog(settings, tmp_path: Path):
    api = AdminClient(settings=settings, api_url="http://127.0.0.1:59999")
    try:
        assert api.mode == "local"
        assert "test.db" in api.status_label

        cats = api.list_categories()
        assert len(cats) == 3

        created = api.create_product(
            {
                "slug": "suco-uva",
                "category_id": cats[2]["id"],
                "name": "Suco de Uva",
                "price_cents": 900,
                "emoji": "🍇",
            }
        )
        assert created["name"] == "Suco de Uva"

        updated = api.update_product(created["id"], {"price_cents": 950, "available": False})
        assert updated["price_cents"] == 950 and updated["available"] is False

        img_file = tmp_path / "icone.png"
        img_file.write_bytes(PNG_1PX)
        uploaded_url = api.upload_image(img_file)
        assert uploaded_url.startswith("/uploads/")
        resolved = api.resolve_image_src(uploaded_url)
        assert resolved and Path(resolved).is_file()

        api.put_setting("brand.tagline", "Sabor em dobro")
        settings_map = {s["key"]: s["value"] for s in api.list_settings()}
        assert settings_map["brand.tagline"] == "Sabor em dobro"

        api.delete_product(created["id"])
        with pytest.raises(AdminApiError):
            api.delete_product(created["id"])
    finally:
        api.close()


# ---- Views Flet (construção de controles + refresh + modais) ----


def test_all_flet_views_build_and_refresh_without_errors(settings):
    page = DummyPage()
    api = AdminClient(settings=settings, api_url="http://127.0.0.1:59999")
    try:
        build_manager_ui(page, client=api)
        assert len(page.controls) == 1
        assert page.updates >= 1

        # Exercita individualmente o refresh e abertura de diálogos de todas as abas
        notify = lambda _msg, _err=False: None
        confirm = lambda _msg, fn: fn()
        pick = lambda _cb: None

        orders_v = OrdersView(page, api, notify)
        orders_v.refresh()

        prod_v = ProductsView(page, api, notify, confirm, pick)
        prod_v.refresh()
        prod_v._open_editor(prod_v.products[0])
        assert len(page.dialogs) >= 1
        page.pop_dialog()

        cat_v = CategoriesAndCombosView(page, api, notify, confirm, pick)
        cat_v.refresh()
        cat_v._open_category_dialog(cat_v.categories[0])
        page.pop_dialog()
        cat_v._open_combo_dialog(cat_v.combos[0])
        page.pop_dialog()

        pizza_v = PizzaOptionsView(page, api, notify, confirm)
        for kind in ("size", "crust", "flavor"):
            pizza_v._set_kind(kind)
        pizza_v._open_dialog(None)
        page.pop_dialog()

        roul_v = RouletteView(page, api, notify, confirm)
        roul_v.refresh()
        roul_v._open_dialog(roul_v.items[0])
        page.pop_dialog()

        set_v = SettingsView(page, api, notify, pick)
        set_v.refresh()
        set_v.brand_tagline.value = "Editado pelo Flet"
        set_v._save_all(None)
        saved = {s["key"]: s["value"] for s in api.list_settings()}
        assert saved["brand.tagline"] == "Editado pelo Flet"
    finally:
        api.close()
