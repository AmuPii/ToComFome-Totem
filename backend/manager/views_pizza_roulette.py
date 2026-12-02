"""Abas de Opções de Pizza (Tamanhos/Bordas/Sabores) e Roleta da Sorte."""

from __future__ import annotations

from typing import Any, Callable

import flet as ft

from .client import AdminApiError, AdminClient
from .formatting import cents_to_brl, cents_to_brl_input, parse_brl_to_cents, slugify

ORANGE = "#FF6B00"
ORANGE_DARK = "#E65100"

KIND_LABELS = {
    "size": "Tamanho",
    "crust": "Borda",
    "flavor": "Sabor",
}


class PizzaOptionsView:
    def __init__(
        self,
        page: ft.Page,
        client: AdminClient,
        notify: Callable[[str, bool], None],
        confirm_delete: Callable[[str, Callable[[], None]], None],
    ) -> None:
        self.page = page
        self.client = client
        self.notify = notify
        self.confirm_delete = confirm_delete

        self.options: list[dict[str, Any]] = []
        self.kind_filter = "size"
        self.filter_row = ft.Row(spacing=8)
        self.list_col = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        self.root = self._build()

    def _build(self) -> ft.Control:
        self._rebuild_filter_buttons()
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
                                ft.Text("Customizador de Pizza", size=24, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Gerencie tamanhos (preço base), bordas (adicional) e sabores dos quadrantes.",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Nova Opção",
                            icon=ft.Icons.ADD,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=lambda _: self._open_dialog(None),
                        ),
                    ],
                ),
                self.filter_row,
                self.list_col,
            ],
        )

    def _rebuild_filter_buttons(self) -> None:
        items = [("size", "Tamanhos"), ("crust", "Bordas"), ("flavor", "Sabores")]
        self.filter_row.controls = [
            ft.FilledButton(
                lbl,
                bgcolor=ORANGE_DARK,
                color="#FFFFFF",
                on_click=lambda _, k=k: self._set_kind(k),
            )
            if k == self.kind_filter
            else ft.OutlinedButton(lbl, on_click=lambda _, k=k: self._set_kind(k))
            for k, lbl in items
        ]

    def _set_kind(self, kind: str) -> None:
        self.kind_filter = kind
        self._rebuild_filter_buttons()
        self._render_list()

    def _open_dialog(self, opt: dict[str, Any] | None) -> None:
        is_edit = opt is not None
        o = opt or {"kind": self.kind_filter, "meta": {}}
        meta = dict(o.get("meta") or {})
        kind = o["kind"]

        label_tf = ft.TextField(label="Nome exibido *", value=o.get("label", ""), width=240)
        slug_tf = ft.TextField(label="Slug", value=o.get("slug", ""), width=180)
        price_tf = ft.TextField(
            label="Preço base (R$)" if kind == "size" else "Adicional (R$)",
            value=cents_to_brl_input(o.get("price_cents", 0)),
            width=150,
        )
        sort_tf = ft.TextField(label="Ordem", value=str(o.get("sort_order", 1)), width=100)

        slices_tf = ft.TextField(label="Nº de fatias", value=str(meta.get("slices", 8)), width=140)
        scale_tf = ft.TextField(label="Escala visual (0.7–1.0)", value=str(meta.get("scale", 0.94)), width=180)
        ring_tf = ft.TextField(label="Cor interna (#HEX)", value=str(meta.get("ring", "#FFF1CC")), width=180)
        ring_dark_tf = ft.TextField(label="Cor externa (#HEX)", value=str(meta.get("ringDark", "#F0D58F")), width=180)
        color_tf = ft.TextField(label="Cor do sabor (#HEX)", value=str(meta.get("color", "#E8742A")), width=200)
        avail_sw = ft.Switch(label="Disponível no customizador", value=bool(o.get("available", True)))

        extra_controls: list[ft.Control] = []
        if kind == "size":
            extra_controls.append(ft.Row(spacing=10, controls=[slices_tf, scale_tf]))
        elif kind == "crust":
            extra_controls.append(ft.Row(spacing=10, controls=[ring_tf, ring_dark_tf]))
        elif kind == "flavor":
            extra_controls.append(color_tf)

        def _save(_: ft.ControlEvent) -> None:
            label = (label_tf.value or "").strip()
            if not label:
                self.notify("Informe o nome da opção.", True)
                return
            try:
                price_cents = parse_brl_to_cents(price_tf.value or "0")
                new_meta = dict(meta)
                if kind == "size":
                    new_meta["slices"] = int((slices_tf.value or "8").strip())
                    new_meta["scale"] = float((scale_tf.value or "0.9").replace(",", "."))
                elif kind == "crust":
                    new_meta["ring"] = (ring_tf.value or "#FFF1CC").strip()
                    new_meta["ringDark"] = (ring_dark_tf.value or "#F0D58F").strip()
                elif kind == "flavor":
                    new_meta["color"] = (color_tf.value or "#E8742A").strip()
            except ValueError as exc:
                self.notify(f"Valor inválido: {exc}", True)
                return

            payload = {
                "kind": kind,
                "slug": (slug_tf.value or "").strip() or slugify(label),
                "label": label,
                "price_cents": price_cents,
                "meta": new_meta,
                "available": bool(avail_sw.value),
                "sort_order": int((sort_tf.value or "0").strip() or "0"),
            }
            try:
                if is_edit:
                    self.client.update_pizza_option(o["id"], payload)
                    self.notify("Opção atualizada!", False)
                else:
                    self.client.create_pizza_option(payload)
                    self.notify("Opção criada!", False)
                self.page.pop_dialog()
                self.refresh()
            except AdminApiError as exc:
                self.notify(str(exc), True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(
                f"{'Editar' if is_edit else 'Novo'} {KIND_LABELS[kind]}",
                weight=ft.FontWeight.BOLD,
            ),
            content=ft.Container(
                width=500,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    controls=[
                        ft.Row(spacing=10, controls=[label_tf, slug_tf]),
                        ft.Row(spacing=10, controls=[price_tf, sort_tf]),
                        *extra_controls,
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
        filtered = [o for o in self.options if o["kind"] == self.kind_filter]
        rows: list[ft.Control] = []
        for o in filtered:
            meta = o.get("meta") or {}
            swatch_color = meta.get("color") or meta.get("ring") or "#FFF7ED"
            subtitle_parts = [f"slug: {o['slug']}"]
            if o["kind"] == "size":
                subtitle_parts.append(f"{meta.get('slices', '?')} fatias")
            price_label = (
                cents_to_brl(o["price_cents"])
                if o["kind"] == "size"
                else ("Grátis" if o["price_cents"] == 0 else f"+ {cents_to_brl(o['price_cents'])}")
            )

            rows.append(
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
                                    ft.Container(
                                        width=34,
                                        height=34,
                                        bgcolor=swatch_color,
                                        border_radius=999,
                                        border=ft.Border.all(1, "#D1D5DB"),
                                    ),
                                    ft.Column(
                                        spacing=2,
                                        controls=[
                                            ft.Text(o["label"], size=16, weight=ft.FontWeight.BOLD, color="#111827"),
                                            ft.Text(" · ".join(subtitle_parts), size=12, color="#6B7280"),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Row(
                                spacing=12,
                                controls=[
                                    ft.Text(price_label, size=15, weight=ft.FontWeight.BOLD, color=ORANGE_DARK),
                                    ft.Switch(
                                        label="Ativo",
                                        value=bool(o["available"]),
                                        active_color=ORANGE,
                                        on_change=lambda e, item=o: (
                                            self.client.update_pizza_option(
                                                item["id"], {"available": bool(e.control.value)}
                                            ),
                                            self.refresh(),
                                        ),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.EDIT_OUTLINED,
                                        on_click=lambda _, item=o: self._open_dialog(item),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        icon_color="#DC2626",
                                        on_click=lambda _, item=o: self.confirm_delete(
                                            f"Excluir '{item['label']}'?",
                                            lambda: (self.client.delete_pizza_option(item["id"]), self.refresh()),
                                        ),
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
            self.options = self.client.list_pizza_options()
        except AdminApiError as exc:
            self.notify(str(exc), True)
            return
        self._render_list()


class RouletteView:
    def __init__(
        self,
        page: ft.Page,
        client: AdminClient,
        notify: Callable[[str, bool], None],
        confirm_delete: Callable[[str, Callable[[], None]], None],
    ) -> None:
        self.page = page
        self.client = client
        self.notify = notify
        self.confirm_delete = confirm_delete

        self.items: list[dict[str, Any]] = []
        self.products: list[dict[str, Any]] = []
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
                                ft.Text("Roleta da Sorte", size=24, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Escolha quais produtos entram nas fatias da roleta (o preço vem sempre do produto).",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Adicionar Fatia",
                            icon=ft.Icons.ADD,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=lambda _: self._open_dialog(None),
                        ),
                    ],
                ),
                self.list_col,
            ],
        )

    def _open_dialog(self, item: dict[str, Any] | None) -> None:
        if not self.products:
            self.notify("Cadastre produtos antes de configurar a roleta.", True)
            return
        is_edit = item is not None
        it = item or {}

        prod_dd = ft.Dropdown(
            label="Produto sorteado *",
            width=420,
            value=str(it.get("product_id") or self.products[0]["id"]),
            options=[
                ft.DropdownOption(
                    key=str(p["id"]),
                    text=f"{p.get('emoji') or '🍽️'} {p['name']} ({cents_to_brl(p['price_cents'])})",
                )
                for p in self.products
            ],
        )
        label_tf = ft.TextField(
            label="Texto curto na fatia (opcional)",
            value=it.get("label") or "",
            hint_text="Usa o nome curto do produto se vazio",
            width=300,
        )
        sort_tf = ft.TextField(label="Ordem", value=str(it.get("sort_order", len(self.items) + 1)), width=110)
        active_sw = ft.Switch(label="Fatia ativa na roleta", value=bool(it.get("active", True)))

        def _save(_: ft.ControlEvent) -> None:
            payload = {
                "product_id": int(prod_dd.value or self.products[0]["id"]),
                "label": (label_tf.value or "").strip() or None,
                "sort_order": int((sort_tf.value or "0").strip() or "0"),
                "active": bool(active_sw.value),
            }
            try:
                if is_edit:
                    self.client.update_roulette_item(it["id"], payload)
                    self.notify("Fatia da roleta atualizada!", False)
                else:
                    self.client.create_roulette_item(payload)
                    self.notify("Fatia adicionada à roleta!", False)
                self.page.pop_dialog()
                self.refresh()
            except AdminApiError as exc:
                self.notify(str(exc), True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar Fatia" if is_edit else "Nova Fatia da Roleta", weight=ft.FontWeight.BOLD),
            content=ft.Container(
                width=450,
                content=ft.Column(
                    tight=True,
                    spacing=10,
                    controls=[
                        prod_dd,
                        ft.Row(spacing=10, controls=[label_tf, sort_tf]),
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

    def refresh(self) -> None:
        try:
            self.products = self.client.list_products()
            self.items = self.client.list_roulette_items()
        except AdminApiError as exc:
            self.notify(str(exc), True)
            return

        prod_map = {p["id"]: p for p in self.products}
        rows: list[ft.Control] = []
        for idx, r in enumerate(self.items, start=1):
            prod = prod_map.get(r["product_id"], {})
            slice_label = r.get("label") or prod.get("short_name") or prod.get("name") or "?"
            rows.append(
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
                                    ft.Container(
                                        width=42,
                                        height=42,
                                        bgcolor="#FFF7ED",
                                        border_radius=10,
                                        alignment=ft.Alignment.CENTER,
                                        content=ft.Text(prod.get("emoji") or "🎰", size=22),
                                    ),
                                    ft.Column(
                                        spacing=2,
                                        controls=[
                                            ft.Text(
                                                f"{idx}. {slice_label}",
                                                size=15,
                                                weight=ft.FontWeight.BOLD,
                                                color="#111827",
                                            ),
                                            ft.Text(
                                                f"Produto: {prod.get('name', '?')} · Ordem: {r['sort_order']}",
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
                                        cents_to_brl(prod.get("price_cents", 0)),
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color=ORANGE_DARK,
                                    ),
                                    ft.Switch(
                                        label="Ativa",
                                        value=bool(r["active"]),
                                        active_color=ORANGE,
                                        on_change=lambda e, item=r: (
                                            self.client.update_roulette_item(
                                                item["id"], {"active": bool(e.control.value)}
                                            ),
                                            self.refresh(),
                                        ),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.EDIT_OUTLINED,
                                        on_click=lambda _, item=r: self._open_dialog(item),
                                    ),
                                    ft.IconButton(
                                        icon=ft.Icons.DELETE_OUTLINE,
                                        icon_color="#DC2626",
                                        on_click=lambda _, item=r: self.confirm_delete(
                                            f"Remover '{slice_label}' da roleta?",
                                            lambda: (self.client.delete_roulette_item(item["id"]), self.refresh()),
                                        ),
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )
        self.list_col.controls = rows
        self.page.update()
