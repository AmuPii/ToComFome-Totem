"""Abas de Produtos, Categorias e Combos do Dia no Painel Gerenciador."""

from __future__ import annotations

from typing import Any, Callable

import flet as ft

from .client import AdminApiError, AdminClient
from .formatting import cents_to_brl, cents_to_brl_input, parse_brl_to_cents, slugify

ORANGE = "#FF6B00"
ORANGE_DARK = "#E65100"

GLOW_OPTIONS = [
    ("from-orange-100", "Laranja suave"),
    ("from-amber-100", "Âmbar suave"),
    ("from-red-100", "Vermelho suave"),
    ("from-yellow-100", "Amarelo suave"),
    ("from-green-100", "Verde suave"),
    ("from-lime-100", "Limão suave"),
]


def _thumb(client: AdminClient, image_url: str | None, emoji: str | None, size: int = 58) -> ft.Control:
    src = client.resolve_image_src(image_url)
    fallback = ft.Container(
        width=size,
        height=size,
        bgcolor="#FFF7ED",
        border_radius=12,
        alignment=ft.Alignment.CENTER,
        content=ft.Text(emoji or "🍽️", size=int(size * 0.52)),
    )
    if src:
        return ft.Image(
            src=src,
            width=size,
            height=size,
            fit=ft.BoxFit.COVER,
            border_radius=12,
            error_content=fallback,
        )
    return fallback


class ProductsView:
    def __init__(
        self,
        page: ft.Page,
        client: AdminClient,
        notify: Callable[[str, bool], None],
        confirm_delete: Callable[[str, Callable[[], None]], None],
        pick_upload: Callable[[Callable[[str], None]], None],
    ) -> None:
        self.page = page
        self.client = client
        self.notify = notify
        self.confirm_delete = confirm_delete
        self.pick_upload = pick_upload

        self.categories: list[dict[str, Any]] = []
        self.products: list[dict[str, Any]] = []
        self.selected_cat_id: str = "all"
        self.search_query: str = ""

        self.cat_filter = ft.Dropdown(
            label="Categoria",
            width=220,
            value="all",
            on_select=self._on_filter_change,
        )
        self.search_field = ft.TextField(
            label="Buscar por nome",
            prefix_icon=ft.Icons.SEARCH,
            width=280,
            on_change=self._on_search_change,
        )
        self.list_col = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        self.root = self._build()

    def _build(self) -> ft.Control:
        return ft.Column(
            expand=True,
            spacing=14,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text("Produtos do Cardápio", size=24, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Edite preços, fotos, disponibilidade e descrições exibidas no totem.",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Novo Produto",
                            icon=ft.Icons.ADD,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=lambda _: self._open_editor(None),
                        ),
                    ],
                ),
                ft.Row(spacing=12, controls=[self.cat_filter, self.search_field]),
                self.list_col,
            ],
        )

    def _on_filter_change(self, e: ft.ControlEvent) -> None:
        self.selected_cat_id = e.control.value or "all"
        self._render_list()

    def _on_search_change(self, e: ft.ControlEvent) -> None:
        self.search_query = (e.control.value or "").strip().lower()
        self._render_list()

    def _toggle_available(self, product: dict[str, Any], value: bool) -> None:
        try:
            self.client.update_product(product["id"], {"available": value})
            product["available"] = value
            self.notify(
                f"'{product['name']}' {'ativado' if value else 'pausado'} no cardápio.",
                False,
            )
            self._render_list()
        except AdminApiError as exc:
            self.notify(str(exc), True)

    def _delete_product(self, product: dict[str, Any]) -> None:
        def _do() -> None:
            try:
                self.client.delete_product(product["id"])
                self.notify(f"Produto '{product['name']}' removido.", False)
                self.refresh()
            except AdminApiError as exc:
                self.notify(str(exc), True)

        self.confirm_delete(f"Excluir o produto '{product['name']}'?", _do)

    def _open_editor(self, product: dict[str, Any] | None) -> None:
        if not self.categories:
            self.notify("Cadastre ao menos uma categoria antes de criar produtos.", True)
            return

        is_edit = product is not None
        p = product or {}

        name_tf = ft.TextField(label="Nome do produto *", value=p.get("name", ""), width=320)
        short_tf = ft.TextField(label="Nome curto (roleta)", value=p.get("short_name") or "", width=220)
        slug_tf = ft.TextField(
            label="Identificador (slug)",
            value=p.get("slug", ""),
            hint_text="Gerado automaticamente se vazio",
            width=260,
        )
        cat_dd = ft.Dropdown(
            label="Categoria *",
            width=260,
            value=str(p.get("category_id") or self.categories[0]["id"]),
            options=[
                ft.DropdownOption(key=str(c["id"]), text=f"{c['tab_label']} ({c['slug']})")
                for c in self.categories
            ],
        )
        price_tf = ft.TextField(
            label="Preço (R$) *",
            value=cents_to_brl_input(p.get("price_cents", 2990)),
            width=160,
        )
        emoji_tf = ft.TextField(label="Emoji", value=p.get("emoji") or "🍕", width=110)
        glow_dd = ft.Dropdown(
            label="Cor de destaque",
            width=230,
            value=p.get("glow") or "from-orange-100",
            options=[ft.DropdownOption(key=k, text=lbl) for k, lbl in GLOW_OPTIONS],
        )
        sort_tf = ft.TextField(label="Ordem", value=str(p.get("sort_order", 0)), width=110)
        sub_tf = ft.TextField(label="Subtítulo curto (card)", value=p.get("subtitle") or "", width=540)
        desc_tf = ft.TextField(
            label="Descrição completa",
            value=p.get("description") or "",
            multiline=True,
            min_lines=2,
            max_lines=3,
            width=540,
        )
        img_tf = ft.TextField(
            label="URL ou caminho da foto (/uploads/...)",
            value=p.get("image_url") or "",
            expand=True,
        )
        combo_sw = ft.Switch(
            label="Permitir oferta de Combo (+ batata + bebida)",
            value=bool(p.get("combo_eligible", False)),
        )
        avail_sw = ft.Switch(
            label="Disponível para venda no totem",
            value=bool(p.get("available", True)),
        )

        def _upload_callback(uploaded_url: str) -> None:
            img_tf.value = uploaded_url
            self.page.update()

        def _save(_: ft.ControlEvent) -> None:
            name = (name_tf.value or "").strip()
            if not name:
                self.notify("Informe o nome do produto.", True)
                return
            try:
                price_cents = parse_brl_to_cents(price_tf.value or "")
                sort_order = int((sort_tf.value or "0").strip() or "0")
            except ValueError as exc:
                self.notify(str(exc), True)
                return

            slug = (slug_tf.value or "").strip() or slugify(name)
            payload = {
                "slug": slug,
                "category_id": int(cat_dd.value or self.categories[0]["id"]),
                "name": name,
                "short_name": (short_tf.value or "").strip() or None,
                "subtitle": (sub_tf.value or "").strip() or None,
                "description": (desc_tf.value or "").strip() or None,
                "price_cents": price_cents,
                "emoji": (emoji_tf.value or "").strip() or None,
                "image_url": (img_tf.value or "").strip() or None,
                "glow": glow_dd.value or None,
                "combo_eligible": bool(combo_sw.value),
                "available": bool(avail_sw.value),
                "sort_order": sort_order,
            }
            try:
                if is_edit:
                    self.client.update_product(p["id"], payload)
                    self.notify(f"Produto '{name}' atualizado!", False)
                else:
                    self.client.create_product(payload)
                    self.notify(f"Produto '{name}' criado!", False)
                self.page.pop_dialog()
                self.refresh()
            except AdminApiError as exc:
                self.notify(str(exc), True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Produto" if is_edit else "Novo Produto", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=560,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    scroll=ft.ScrollMode.AUTO,
                    controls=[
                        ft.Row(spacing=10, controls=[name_tf, short_tf]),
                        ft.Row(spacing=10, controls=[cat_dd, slug_tf]),
                        ft.Row(spacing=10, controls=[price_tf, emoji_tf, glow_dd, sort_tf]),
                        sub_tf,
                        desc_tf,
                        ft.Row(
                            spacing=8,
                            controls=[
                                img_tf,
                                ft.OutlinedButton(
                                    "Enviar foto...",
                                    icon=ft.Icons.UPLOAD_FILE,
                                    on_click=lambda _: self.pick_upload(_upload_callback),
                                ),
                            ],
                        ),
                        combo_sw,
                        avail_sw,
                    ],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self.page.pop_dialog()),
                ft.FilledButton("Salvar", bgcolor=ORANGE, color="#FFFFFF", on_click=_save),
            ],
        )
        self.page.show_dialog(dlg)

    def _render_list(self) -> None:
        cat_map = {c["id"]: c["tab_label"] for c in self.categories}
        filtered = [
            p
            for p in self.products
            if (self.selected_cat_id == "all" or str(p["category_id"]) == self.selected_cat_id)
            and (
                not self.search_query
                or self.search_query in p["name"].lower()
                or self.search_query in (p.get("subtitle") or "").lower()
            )
        ]

        if not filtered:
            self.list_col.controls = [
                ft.Container(
                    padding=ft.Padding.all(28),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text("Nenhum produto encontrado.", color="#6B7280"),
                )
            ]
            self.page.update()
            return

        rows: list[ft.Control] = []
        for p in filtered:
            rows.append(
                ft.Container(
                    padding=ft.Padding.all(12),
                    bgcolor="#FFFFFF" if p["available"] else "#F9FAFB",
                    border_radius=14,
                    border=ft.Border.all(1, "#E5E7EB"),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=12,
                                expand=True,
                                controls=[
                                    _thumb(self.client, p.get("image_url"), p.get("emoji")),
                                    ft.Column(
                                        spacing=2,
                                        expand=True,
                                        controls=[
                                            ft.Row(
                                                spacing=8,
                                                controls=[
                                                    ft.Text(
                                                        p["name"],
                                                        size=16,
                                                        weight=ft.FontWeight.BOLD,
                                                        color="#111827" if p["available"] else "#9CA3AF",
                                                    ),
                                                    ft.Container(
                                                        padding=ft.Padding.symmetric(horizontal=8, vertical=2),
                                                        bgcolor="#FFF7ED",
                                                        border_radius=999,
                                                        content=ft.Text(
                                                            cat_map.get(p["category_id"], "?"),
                                                            size=11,
                                                            weight=ft.FontWeight.W_600,
                                                            color=ORANGE_DARK,
                                                        ),
                                                    ),
                                                ],
                                            ),
                                            ft.Text(
                                                p.get("subtitle") or p.get("description") or f"slug: {p['slug']}",
                                                size=12,
                                                color="#6B7280",
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Row(
                                spacing=12,
                                controls=[
                                    ft.Text(
                                        cents_to_brl(p["price_cents"]),
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color=ORANGE_DARK,
                                    ),
                                    ft.Switch(
                                        label="Ativo",
                                        value=bool(p["available"]),
                                        active_color=ORANGE,
                                        on_change=lambda e, prod=p: self._toggle_available(prod, bool(e.control.value)),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.EDIT_OUTLINED,
                                        tooltip="Editar",
                                        on_click=lambda _, prod=p: self._open_editor(prod),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        icon_color="#DC2626",
                                        tooltip="Excluir",
                                        on_click=lambda _, prod=p: self._delete_product(prod),
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )
        self.list_col.controls = rows
        self.page.update()

    def refresh(self) -> None:
        try:
            self.categories = self.client.list_categories()
            self.products = self.client.list_products()
        except AdminApiError as exc:
            self.notify(str(exc), True)
            return

        self.cat_filter.options = [
            ft.DropdownOption(key="all", text="Todas as categorias"),
            *[ft.DropdownOption(key=str(c["id"]), text=c["tab_label"]) for c in self.categories],
        ]
        if self.selected_cat_id != "all" and not any(str(c["id"]) == self.selected_cat_id for c in self.categories):
            self.selected_cat_id = "all"
            self.cat_filter.value = "all"

        self._render_list()


class CategoriesAndCombosView:
    """Gerencia Abas do Cardápio (Categories) e Combos do Dia (PromoCard)."""

    def __init__(
        self,
        page: ft.Page,
        client: AdminClient,
        notify: Callable[[str, bool], None],
        confirm_delete: Callable[[str, Callable[[], None]], None],
        pick_upload: Callable[[Callable[[str], None]], None],
    ) -> None:
        self.page = page
        self.client = client
        self.notify = notify
        self.confirm_delete = confirm_delete
        self.pick_upload = pick_upload

        self.categories: list[dict[str, Any]] = []
        self.combos: list[dict[str, Any]] = []
        self.cat_col = ft.Column(spacing=8)
        self.combo_col = ft.Column(spacing=8)
        self.root = self._build()

    def _build(self) -> ft.Control:
        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            spacing=20,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text("Abas do Cardápio", size=22, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Configure os títulos das abas e o card 'Monte sua...' de cada categoria.",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Nova Categoria",
                            icon=ft.Icons.ADD,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=lambda _: self._open_category_dialog(None),
                        ),
                    ],
                ),
                self.cat_col,
                ft.Divider(height=8, color="#E5E7EB"),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text("Combos do Dia (Banner Destaque)", size=22, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Banners promocionais exibidos no topo de cada aba do totem.",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Novo Combo",
                            icon=ft.Icons.ADD,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=lambda _: self._open_combo_dialog(None),
                        ),
                    ],
                ),
                self.combo_col,
            ],
        )

    def _open_category_dialog(self, cat: dict[str, Any] | None) -> None:
        is_edit = cat is not None
        c = cat or {}

        tab_tf = ft.TextField(label="Nome da aba *", value=c.get("tab_label", ""), width=220)
        slug_tf = ft.TextField(label="Slug", value=c.get("slug", ""), width=180)
        kind_dd = ft.Dropdown(
            label="Tipo *",
            width=160,
            value=c.get("kind", "other"),
            options=[
                ft.DropdownOption(key="pizza", text="Pizza"),
                ft.DropdownOption(key="burger", text="Hambúrguer"),
                ft.DropdownOption(key="drink", text="Bebida"),
                ft.DropdownOption(key="other", text="Outro"),
            ],
        )
        grid_tf = ft.TextField(label="Título da grade de produtos *", value=c.get("grid_title", ""), width=410)
        sort_tf = ft.TextField(label="Ordem", value=str(c.get("sort_order", 1)), width=140)
        b_title_tf = ft.TextField(label="Card 'Monte sua...' — Título (opcional)", value=c.get("build_title") or "", width=390)
        b_emoji_tf = ft.TextField(label="Emoji", value=c.get("build_emoji") or "", width=160)
        b_desc_tf = ft.TextField(label="Card 'Monte sua...' — Descrição", value=c.get("build_description") or "", width=560)
        b_img_tf = ft.TextField(label="Imagem do card 'Monte sua...'", value=c.get("build_image_url") or "", expand=True)
        active_sw = ft.Switch(label="Aba visível no totem", value=bool(c.get("active", True)))

        def _save(_: ft.ControlEvent) -> None:
            tab_label = (tab_tf.value or "").strip()
            grid_title = (grid_tf.value or "").strip()
            if not tab_label or not grid_title:
                self.notify("Preencha o nome da aba e o título da grade.", True)
                return
            slug = (slug_tf.value or "").strip() or slugify(tab_label)
            payload = {
                "slug": slug,
                "kind": kind_dd.value or "other",
                "tab_label": tab_label,
                "grid_title": grid_title,
                "build_title": (b_title_tf.value or "").strip() or None,
                "build_description": (b_desc_tf.value or "").strip() or None,
                "build_emoji": (b_emoji_tf.value or "").strip() or None,
                "build_image_url": (b_img_tf.value or "").strip() or None,
                "sort_order": int((sort_tf.value or "0").strip() or "0"),
                "active": bool(active_sw.value),
            }
            try:
                if is_edit:
                    self.client.update_category(c["id"], payload)
                    self.notify("Categoria atualizada!", False)
                else:
                    self.client.create_category(payload)
                    self.notify("Categoria criada!", False)
                self.page.pop_dialog()
                self.refresh()
            except AdminApiError as exc:
                self.notify(str(exc), True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Categoria" if is_edit else "Nova Categoria", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=570,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    controls=[
                        ft.Row(spacing=10, controls=[tab_tf, slug_tf, kind_dd]),
                        ft.Row(spacing=10, controls=[grid_tf, sort_tf]),
                        ft.Row(spacing=10, controls=[b_title_tf, b_emoji_tf]),
                        b_desc_tf,
                        ft.Row(
                            spacing=8,
                            controls=[
                                b_img_tf,
                                ft.OutlinedButton(
                                    "Enviar foto...",
                                    icon=ft.Icons.UPLOAD_FILE,
                                    on_click=lambda _: self.pick_upload(
                                        lambda url: (setattr(b_img_tf, "value", url), self.page.update())
                                    ),
                                ),
                            ],
                        ),
                        active_sw,
                    ],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self.page.pop_dialog()),
                ft.FilledButton("Salvar", bgcolor=ORANGE, color="#FFFFFF", on_click=_save),
            ],
        )
        self.page.show_dialog(dlg)

    def _open_combo_dialog(self, combo: dict[str, Any] | None) -> None:
        if not self.categories:
            self.notify("Cadastre uma categoria primeiro.", True)
            return
        is_edit = combo is not None
        cb = combo or {}

        cat_dd = ft.Dropdown(
            label="Aba exibida *",
            width=220,
            value=str(cb.get("category_id") or self.categories[0]["id"]),
            options=[ft.DropdownOption(key=str(c["id"]), text=c["tab_label"]) for c in self.categories],
        )
        badge_tf = ft.TextField(label="Selo", value=cb.get("badge", "COMBO DO DIA"), width=180)
        price_tf = ft.TextField(label="Preço (R$) *", value=cents_to_brl_input(cb.get("price_cents", 4990)), width=140)
        title_tf = ft.TextField(label="Título principal *", value=cb.get("title", ""), width=280)
        sub_tf = ft.TextField(label="Subtítulo", value=cb.get("subtitle") or "", width=270)
        emoji_tf = ft.TextField(label="Emoji principal", value=cb.get("emoji") or "🍕", width=150)
        extra_emoji_tf = ft.TextField(label="Emoji secundário", value=cb.get("extra_emoji") or "🥤", width=150)
        img_tf = ft.TextField(label="Foto principal", value=cb.get("image_url") or "", expand=True)
        active_sw = ft.Switch(label="Combo ativo", value=bool(cb.get("active", True)))

        def _save(_: ft.ControlEvent) -> None:
            title = (title_tf.value or "").strip()
            if not title:
                self.notify("Informe o título do combo.", True)
                return
            try:
                price_cents = parse_brl_to_cents(price_tf.value or "")
            except ValueError as exc:
                self.notify(str(exc), True)
                return

            payload = {
                "category_id": int(cat_dd.value or self.categories[0]["id"]),
                "badge": (badge_tf.value or "COMBO DO DIA").strip(),
                "title": title,
                "subtitle": (sub_tf.value or "").strip() or None,
                "price_cents": price_cents,
                "emoji": (emoji_tf.value or "").strip() or None,
                "extra_emoji": (extra_emoji_tf.value or "").strip() or None,
                "image_url": (img_tf.value or "").strip() or None,
                "extra_image_url": cb.get("extra_image_url"),
                "active": bool(active_sw.value),
            }
            try:
                if is_edit:
                    self.client.update_combo(cb["id"], payload)
                    self.notify("Combo atualizado!", False)
                else:
                    self.client.create_combo(payload)
                    self.notify("Combo criado!", False)
                self.page.pop_dialog()
                self.refresh()
            except AdminApiError as exc:
                self.notify(str(exc), True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Combo" if is_edit else "Novo Combo", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=560,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    controls=[
                        ft.Row(spacing=10, controls=[cat_dd, badge_tf, price_tf]),
                        ft.Row(spacing=10, controls=[title_tf, sub_tf]),
                        ft.Row(spacing=10, controls=[emoji_tf, extra_emoji_tf, active_sw]),
                        ft.Row(
                            spacing=8,
                            controls=[
                                img_tf,
                                ft.OutlinedButton(
                                    "Enviar foto...",
                                    icon=ft.Icons.UPLOAD_FILE,
                                    on_click=lambda _: self.pick_upload(
                                        lambda url: (setattr(img_tf, "value", url), self.page.update())
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self.page.pop_dialog()),
                ft.FilledButton("Salvar", bgcolor=ORANGE, color="#FFFFFF", on_click=_save),
            ],
        )
        self.page.show_dialog(dlg)

    def refresh(self) -> None:
        try:
            self.categories = self.client.list_categories()
            self.combos = self.client.list_combos()
        except AdminApiError as exc:
            self.notify(str(exc), True)
            return

        cat_map = {c["id"]: c["tab_label"] for c in self.categories}

        self.cat_col.controls = [
            ft.Container(
                padding=ft.Padding.all(12),
                bgcolor="#FFFFFF",
                border_radius=14,
                border=ft.Border.all(1, "#E5E7EB"),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text(
                                    f"{c['tab_label']}  ({c['slug']} · {c['kind']})",
                                    size=15,
                                    weight=ft.FontWeight.BOLD,
                                    color="#111827",
                                ),
                                ft.Text(
                                    f"Grade: {c['grid_title']}"
                                    + (f"  |  Card: {c['build_title']}" if c.get("build_title") else ""),
                                    size=12,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Switch(
                                    label="Ativa",
                                    value=bool(c["active"]),
                                    active_color=ORANGE,
                                    on_change=lambda e, cat=c: (
                                        self.client.update_category(cat["id"], {"active": bool(e.control.value)}),
                                        self.refresh(),
                                    ),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    on_click=lambda _, cat=c: self._open_category_dialog(cat),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="#DC2626",
                                    on_click=lambda _, cat=c: self.confirm_delete(
                                        f"Excluir a categoria '{cat['tab_label']}'?",
                                        lambda: (self.client.delete_category(cat["id"]), self.refresh()),
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            )
            for c in self.categories
        ]

        self.combo_col.controls = [
            ft.Container(
                padding=ft.Padding.all(12),
                bgcolor="#FFFFFF",
                border_radius=14,
                border=ft.Border.all(1, "#E5E7EB"),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            spacing=12,
                            controls=[
                                _thumb(self.client, cb.get("image_url"), cb.get("emoji"), size=50),
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Text(
                                            f"[{cat_map.get(cb['category_id'], '?')}] {cb['title']} {cb.get('subtitle') or ''}",
                                            size=15,
                                            weight=ft.FontWeight.BOLD,
                                            color="#111827",
                                        ),
                                        ft.Text(
                                            f"{cb['badge']}  ·  {cents_to_brl(cb['price_cents'])}",
                                            size=13,
                                            color=ORANGE_DARK,
                                            weight=ft.FontWeight.W_600,
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Switch(
                                    label="Ativo",
                                    value=bool(cb["active"]),
                                    active_color=ORANGE,
                                    on_change=lambda e, item=cb: (
                                        self.client.update_combo(item["id"], {"active": bool(e.control.value)}),
                                        self.refresh(),
                                    ),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.EDIT_OUTLINED,
                                    on_click=lambda _, item=cb: self._open_combo_dialog(item),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="#DC2626",
                                    on_click=lambda _, item=cb: self.confirm_delete(
                                        f"Excluir o combo '{item['title']}'?",
                                        lambda: (self.client.delete_combo(item["id"]), self.refresh()),
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            )
            for cb in self.combos
        ]
        self.page.update()
