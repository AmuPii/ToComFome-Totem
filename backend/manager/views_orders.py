"""Aba de Pedidos (Cozinha / Balcão) do Painel Gerenciador."""

from __future__ import annotations

from datetime import datetime
from typing import Callable

import flet as ft

from .client import AdminApiError, AdminClient
from .formatting import cents_to_brl

ORANGE = "#FF6B00"
ORANGE_DARK = "#E65100"

STATUS_META = {
    "pending": ("Pendente", "#FEF3C7", "#B45309"),
    "preparing": ("Em preparo", "#DBEAFE", "#1D4ED8"),
    "ready": ("Pronto", "#D1FAE5", "#047857"),
    "delivered": ("Entregue", "#F3F4F6", "#4B5563"),
    "cancelled": ("Cancelado", "#FEE2E2", "#B91C1C"),
}

NEXT_ACTIONS: dict[str, list[tuple[str, str, str]]] = {
    "pending": [
        ("Iniciar preparo", "preparing", ORANGE),
        ("Cancelar", "cancelled", "#DC2626"),
    ],
    "preparing": [
        ("Marcar pronto", "ready", "#059669"),
        ("Cancelar", "cancelled", "#DC2626"),
    ],
    "ready": [
        ("Entregar ao cliente", "delivered", "#2563EB"),
    ],
    "delivered": [],
    "cancelled": [],
}


def _format_dt(iso_str: str | None) -> str:
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00")).astimezone()
        return dt.strftime("%d/%m %H:%M")
    except ValueError:
        return iso_str[:16]


class OrdersView:
    def __init__(
        self,
        page: ft.Page,
        client: AdminClient,
        notify: Callable[[str, bool], None],
    ) -> None:
        self.page = page
        self.client = client
        self.notify = notify
        self.status_filter = "all"
        self.kpi_row = ft.Row(spacing=12, wrap=True)
        self.orders_list = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
        self.filter_bar = ft.Row(spacing=8, wrap=True)
        self.root = self._build()

    def _build(self) -> ft.Control:
        self._rebuild_filters()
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
                                ft.Text("Pedidos em Tempo Real", size=24, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Acompanhe a fila da cozinha e avance o status das senhas.",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Atualizar fila",
                            icon=ft.Icons.REFRESH,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=lambda _: self.refresh(),
                        ),
                    ],
                ),
                self.kpi_row,
                self.filter_bar,
                self.orders_list,
            ],
        )

    def _rebuild_filters(self) -> None:
        options = [
            ("all", "Todos"),
            ("pending", "Pendentes"),
            ("preparing", "Em preparo"),
            ("ready", "Prontos"),
            ("delivered", "Entregues"),
            ("cancelled", "Cancelados"),
        ]
        controls: list[ft.Control] = []
        for key, label in options:
            selected = key == self.status_filter
            btn = (
                ft.FilledButton(
                    label,
                    bgcolor=ORANGE_DARK,
                    color="#FFFFFF",
                    on_click=lambda _, k=key: self._set_filter(k),
                )
                if selected
                else ft.OutlinedButton(
                    label,
                    on_click=lambda _, k=key: self._set_filter(k),
                )
            )
            controls.append(btn)
        self.filter_bar.controls = controls

    def _set_filter(self, key: str) -> None:
        self.status_filter = key
        self._rebuild_filters()
        self.refresh()

    def _kpi_card(self, label: str, value: str, accent: str) -> ft.Control:
        return ft.Container(
            width=205,
            padding=ft.Padding.all(14),
            bgcolor="#FFFFFF",
            border_radius=14,
            border=ft.Border.all(1, "#E5E7EB"),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text(label, size=12, color="#6B7280", weight=ft.FontWeight.W_500),
                    ft.Text(value, size=22, color=accent, weight=ft.FontWeight.BOLD),
                ],
            ),
        )

    def _change_status(self, order_id: int, target_status: str) -> None:
        try:
            self.client.update_order_status(order_id, target_status)
            self.notify("Status do pedido atualizado!", False)
            self.refresh()
        except AdminApiError as exc:
            self.notify(str(exc), True)

    def _order_card(self, order: dict) -> ft.Control:
        status = order["status"]
        s_label, s_bg, s_fg = STATUS_META.get(status, (status, "#F3F4F6", "#374151"))
        senha = f"#{order['number']:03d}"
        customer = order.get("customer_name") or "Totem (sem nome)"
        payment = (order.get("payment_method") or "não informado").upper()

        item_rows = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(
                        spacing=1,
                        expand=True,
                        controls=[
                            ft.Text(
                                f"{it['quantity']}x {it['name']}",
                                size=14,
                                weight=ft.FontWeight.W_600,
                                color="#1F2937",
                            ),
                            *(
                                [ft.Text(it["description"], size=12, color="#6B7280")]
                                if it.get("description")
                                else []
                            ),
                        ],
                    ),
                    ft.Text(
                        cents_to_brl(it["total_cents"]),
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color="#374151",
                    ),
                ],
            )
            for it in order.get("items", [])
        ]

        action_buttons = [
            ft.FilledButton(
                btn_label,
                bgcolor=btn_color,
                color="#FFFFFF",
                on_click=lambda _, oid=order["id"], st=next_st: self._change_status(oid, st),
            )
            for btn_label, next_st, btn_color in NEXT_ACTIONS.get(status, [])
        ]

        return ft.Container(
            padding=ft.Padding.all(16),
            bgcolor="#FFFFFF",
            border_radius=16,
            border=ft.Border.all(1, "#E5E7EB"),
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=10,
                                controls=[
                                    ft.Container(
                                        padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                                        bgcolor="#FFF7ED",
                                        border_radius=10,
                                        border=ft.Border.all(1, ORANGE),
                                        content=ft.Text(senha, size=18, weight=ft.FontWeight.BOLD, color=ORANGE_DARK),
                                    ),
                                    ft.Column(
                                        spacing=1,
                                        controls=[
                                            ft.Text(customer, size=15, weight=ft.FontWeight.BOLD, color="#111827"),
                                            ft.Text(
                                                f"Pagamento: {payment} · {_format_dt(order.get('created_at'))}",
                                                size=12,
                                                color="#6B7280",
                                            ),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Container(
                                padding=ft.Padding.symmetric(horizontal=12, vertical=5),
                                bgcolor=s_bg,
                                border_radius=999,
                                content=ft.Text(s_label, size=12, weight=ft.FontWeight.BOLD, color=s_fg),
                            ),
                        ],
                    ),
                    ft.Divider(height=1, color="#F3F4F6"),
                    ft.Column(spacing=6, controls=item_rows),
                    ft.Divider(height=1, color="#F3F4F6"),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(
                                f"Subtotal {cents_to_brl(order['subtotal_cents'])}"
                                + (
                                    f"  ·  Desconto - {cents_to_brl(order['discount_cents'])}"
                                    if order.get("discount_cents")
                                    else ""
                                )
                                + f"  ·  Total {cents_to_brl(order['total_cents'])}",
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=ORANGE_DARK,
                            ),
                            ft.Row(spacing=8, controls=action_buttons),
                        ],
                    ),
                ],
            ),
        )

    def refresh(self) -> None:
        try:
            all_orders = self.client.list_orders(status=None, limit=200)
            orders = (
                all_orders
                if self.status_filter == "all"
                else [o for o in all_orders if o["status"] == self.status_filter]
            )
        except AdminApiError as exc:
            self.notify(str(exc), True)
            return

        pending_cnt = sum(1 for o in all_orders if o["status"] == "pending")
        prep_cnt = sum(1 for o in all_orders if o["status"] == "preparing")
        ready_cnt = sum(1 for o in all_orders if o["status"] == "ready")
        revenue = sum(o["total_cents"] for o in all_orders if o["status"] != "cancelled")

        self.kpi_row.controls = [
            self._kpi_card("Pendentes", str(pending_cnt), "#B45309"),
            self._kpi_card("Em preparo", str(prep_cnt), "#1D4ED8"),
            self._kpi_card("Prontos", str(ready_cnt), "#047857"),
            self._kpi_card("Receita acumulada", cents_to_brl(revenue), ORANGE_DARK),
        ]

        if not orders:
            self.orders_list.controls = [
                ft.Container(
                    padding=ft.Padding.all(32),
                    alignment=ft.Alignment.CENTER,
                    content=ft.Text("Nenhum pedido encontrado neste filtro.", size=15, color="#6B7280"),
                )
            ]
        else:
            self.orders_list.controls = [self._order_card(o) for o in orders]

        self.page.update()
