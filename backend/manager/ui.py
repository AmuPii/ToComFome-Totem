"""Janela principal do Painel Gerenciador (Flet 1.x)."""

from __future__ import annotations

from typing import Callable

import flet as ft

from .client import AdminApiError, AdminClient
from .views_catalog import CategoriesAndCombosView, ProductsView
from .views_orders import OrdersView
from .views_pizza_roulette import PizzaOptionsView, RouletteView
from .views_settings import SettingsView

ORANGE = "#FF6B00"
ORANGE_DARK = "#E65100"


def build_manager_ui(page: ft.Page, client: AdminClient | None = None) -> AdminClient:
    """Configura a página Flet e devolve a instância de `AdminClient`."""
    api = client or AdminClient()

    page.title = "ToComFome — Painel Gerenciador"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F4F5F7"
    page.padding = 0
    page.theme = ft.Theme(color_scheme_seed=ORANGE)
    page.window.width = 1240
    page.window.height = 820
    page.window.min_width = 980
    page.window.min_height = 640

    file_picker = ft.FilePicker()
    page.services.append(file_picker)

    def notify(message: str, is_error: bool = False) -> None:
        snack = ft.SnackBar(
            content=ft.Text(message, color="#FFFFFF", weight=ft.FontWeight.W_600),
            bgcolor="#DC2626" if is_error else "#059669",
            duration=3000,
        )
        page.show_dialog(snack)

    def confirm_delete(prompt: str, on_confirm: Callable[[], None]) -> None:
        def _yes(_: ft.ControlEvent) -> None:
            page.pop_dialog()
            try:
                on_confirm()
            except AdminApiError as exc:
                notify(str(exc), True)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar exclusão", weight=ft.FontWeight.BOLD),
            content=ft.Text(prompt),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: page.pop_dialog()),
                ft.FilledButton("Excluir", bgcolor="#DC2626", color="#FFFFFF", on_click=_yes),
            ],
        )
        page.show_dialog(dlg)

    def pick_upload(on_uploaded: Callable[[str], None]) -> None:
        async def _pick_task() -> None:
            files = await file_picker.pick_files(
                dialog_title="Selecionar imagem (PNG, JPG, WEBP ou GIF)",
                allowed_extensions=["png", "jpg", "jpeg", "webp", "gif"],
                allow_multiple=False,
            )
            if not files:
                return
            chosen = files[0]
            if not chosen.path:
                notify("Não foi possível acessar o caminho do arquivo selecionado.", True)
                return
            try:
                url = api.upload_image(chosen.path)
                on_uploaded(url)
                notify(f"Imagem enviada ({url})!", False)
            except AdminApiError as exc:
                notify(str(exc), True)

        page.run_task(_pick_task)

    views = [
        OrdersView(page, api, notify),
        ProductsView(page, api, notify, confirm_delete, pick_upload),
        CategoriesAndCombosView(page, api, notify, confirm_delete, pick_upload),
        PizzaOptionsView(page, api, notify, confirm_delete),
        RouletteView(page, api, notify, confirm_delete),
        SettingsView(page, api, notify, pick_upload),
    ]

    status_chip_text = ft.Text(api.status_label, size=12, weight=ft.FontWeight.W_600, color="#047857")
    content_host = ft.Container(
        expand=True,
        padding=ft.Padding.all(24),
        content=views[0].root,
    )

    def switch_section(index: int) -> None:
        api.check_connection()
        status_chip_text.value = api.status_label
        content_host.content = views[index].root
        views[index].refresh()

    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=108,
        bgcolor="#FFFFFF",
        indicator_color="#FFEDD5",
        leading=ft.Container(
            padding=ft.Padding.only(top=16, bottom=12),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                controls=[
                    ft.Container(
                        width=46,
                        height=46,
                        bgcolor=ORANGE,
                        border_radius=14,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Text("🍕", size=24),
                    ),
                    ft.Text("TOTEM", size=11, weight=ft.FontWeight.BOLD, color=ORANGE_DARK),
                ],
            ),
        ),
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.RECEIPT_LONG_OUTLINED,
                selected_icon=ft.Icons.RECEIPT_LONG,
                label="Pedidos",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.FASTFOOD_OUTLINED,
                selected_icon=ft.Icons.FASTFOOD,
                label="Produtos",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.CATEGORY_OUTLINED,
                selected_icon=ft.Icons.CATEGORY,
                label="Abas/Combos",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.LOCAL_PIZZA_OUTLINED,
                selected_icon=ft.Icons.LOCAL_PIZZA,
                label="Pizza",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.CASINO_OUTLINED,
                selected_icon=ft.Icons.CASINO,
                label="Roleta",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.TUNE_OUTLINED,
                selected_icon=ft.Icons.TUNE,
                label="Textos/Preços",
            ),
        ],
        on_change=lambda e: switch_section(int(e.control.selected_index or 0)),
    )

    top_bar = ft.Container(
        height=60,
        padding=ft.Padding.symmetric(horizontal=24),
        bgcolor="#FFFFFF",
        border=ft.Border.only(bottom=ft.BorderSide(1, "#E5E7EB")),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Text("ToComFome", size=19, weight=ft.FontWeight.BOLD, color="#111827"),
                        ft.Text("· Painel Gerenciador", size=16, color="#6B7280"),
                    ],
                ),
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                            bgcolor="#ECFDF5",
                            border_radius=999,
                            content=ft.Row(
                                spacing=6,
                                controls=[
                                    ft.Icon(ft.Icons.CIRCLE, size=10, color="#10B981"),
                                    status_chip_text,
                                ],
                            ),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.SYNC,
                            tooltip="Reconectar e atualizar",
                            on_click=lambda _: switch_section(int(rail.selected_index or 0)),
                        ),
                    ],
                ),
            ],
        ),
    )

    page.on_close = lambda _: api.close()
    page.add(
        ft.Column(
            expand=True,
            spacing=0,
            controls=[
                top_bar,
                ft.Row(
                    expand=True,
                    spacing=0,
                    controls=[
                        rail,
                        ft.VerticalDivider(width=1, color="#E5E7EB"),
                        content_host,
                    ],
                ),
            ],
        )
    )

    views[0].refresh()
    return api


def run_manager() -> None:
    ft.run(build_manager_ui)
