"""Aba de Textos das Telas, Marca e Regras Financeiras (`app_settings`)."""

from __future__ import annotations

from typing import Any, Callable

import flet as ft

from .client import AdminApiError, AdminClient
from .formatting import cents_to_brl_input, parse_brl_to_cents

ORANGE = "#FF6B00"


class SettingsView:
    def __init__(
        self,
        page: ft.Page,
        client: AdminClient,
        notify: Callable[[str, bool], None],
        pick_upload: Callable[[Callable[[str], None]], None],
    ) -> None:
        self.page = page
        self.client = client
        self.notify = notify
        self.pick_upload = pick_upload

        self.brand_first = ft.TextField(label="1ª palavra da marca", width=210)
        self.brand_second = ft.TextField(label="2ª palavra da marca", width=210)
        self.brand_tagline = ft.TextField(label="Slogan da marca", expand=True)
        self.rest_headline = ft.TextField(label="Frase principal da tela de descanso", expand=True)
        self.rest_cta = ft.TextField(label="Botão da tela de descanso", width=260)
        self.rest_cats = ft.TextField(
            label="Itens do rodapé (separados por vírgula)",
            expand=True,
        )
        self.idle_timeout = ft.TextField(label="Inatividade (segundos)", width=180)

        self.start_title = ft.TextField(label="Título da tela de escolha (/lanches)", width=280)
        self.roulette_eyebrow = ft.TextField(label="Sobretítulo da roleta", width=220)
        self.roulette_title = ft.TextField(label="Título da roleta", width=260)
        self.roulette_subtitle = ft.TextField(label="Subtítulo da roleta", expand=True)

        self.start_option_rows: list[tuple[str, str, ft.TextField, ft.TextField]] = []
        self.start_options_col = ft.Column(spacing=8)

        self.discount_tf = ft.TextField(label="Desconto fixo na sacola (R$)", width=210)
        self.tax_tf = ft.TextField(label="Taxa de serviço (%)", width=180)
        self.combo_price_tf = ft.TextField(label="Adicional Combo Burger (R$)", width=220)
        self.upsell_title_tf = ft.TextField(label="Título do pop-up de Combo", width=280)
        self.upsell_sub_tf = ft.TextField(label="Subtítulo do pop-up de Combo", expand=True)
        self.combo_desc_tf = ft.TextField(label="Descrição do Combo Burger", expand=True)
        self.combo_img_tf = ft.TextField(label="Foto do Combo Burger", expand=True)

        self._raw_settings: dict[str, Any] = {}
        self.root = self._build()

    def _section_card(self, title: str, subtitle: str, children: list[ft.Control]) -> ft.Control:
        return ft.Container(
            padding=ft.Padding.all(18),
            bgcolor="#FFFFFF",
            border_radius=16,
            border=ft.Border.all(1, "#E5E7EB"),
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(title, size=18, weight=ft.FontWeight.BOLD, color="#111827"),
                            ft.Text(subtitle, size=12, color="#6B7280"),
                        ],
                    ),
                    *children,
                ],
            ),
        )

    def _build(self) -> ft.Control:
        return ft.Column(
            expand=True,
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text("Textos das Telas & Regras de Preço", size=24, weight=ft.FontWeight.BOLD, color="#111827"),
                                ft.Text(
                                    "Altere slogans, títulos, descontos, taxas e valores de combo sem tocar no código.",
                                    size=13,
                                    color="#6B7280",
                                ),
                            ],
                        ),
                        ft.FilledButton(
                            "Salvar Alterações",
                            icon=ft.Icons.SAVE,
                            bgcolor=ORANGE,
                            color="#FFFFFF",
                            on_click=self._save_all,
                        ),
                    ],
                ),
                self._section_card(
                    "1. Marca & Tela de Descanso (/)",
                    "Primeira tela vista pelo cliente quando o totem está aguardando toque.",
                    [
                        ft.Row(spacing=10, controls=[self.brand_first, self.brand_second, self.brand_tagline]),
                        ft.Row(spacing=10, controls=[self.rest_headline, self.idle_timeout]),
                        ft.Row(spacing=10, controls=[self.rest_cta, self.rest_cats]),
                    ],
                ),
                self._section_card(
                    "2. Tela Inicial (/lanches) & Roleta (/roleta)",
                    "Botões grandes de escolha de categoria e textos da Roleta da Sorte.",
                    [
                        ft.Row(spacing=10, controls=[self.start_title, self.roulette_eyebrow, self.roulette_title]),
                        ft.Row(spacing=10, controls=[self.roulette_subtitle]),
                        ft.Text("Botões da tela inicial:", size=13, weight=ft.FontWeight.W_600, color="#374151"),
                        self.start_options_col,
                    ],
                ),
                self._section_card(
                    "3. Preços, Descontos, Taxas & Upsell de Hambúrguer",
                    "Regras aplicadas automaticamente pelo serviço Python na sacola e no upsell.",
                    [
                        ft.Row(spacing=10, controls=[self.discount_tf, self.tax_tf, self.combo_price_tf]),
                        ft.Row(spacing=10, controls=[self.upsell_title_tf, self.upsell_sub_tf]),
                        ft.Row(spacing=10, controls=[self.combo_desc_tf]),
                        ft.Row(
                            spacing=8,
                            controls=[
                                self.combo_img_tf,
                                ft.OutlinedButton(
                                    "Enviar foto...",
                                    icon=ft.Icons.UPLOAD_FILE,
                                    on_click=lambda _: self.pick_upload(
                                        lambda url: (setattr(self.combo_img_tf, "value", url), self.page.update())
                                    ),
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        )

    def refresh(self) -> None:
        try:
            rows = self.client.list_settings()
        except AdminApiError as exc:
            self.notify(str(exc), True)
            return

        self._raw_settings = {r["key"]: r["value"] for r in rows}
        s = self._raw_settings

        self.brand_first.value = str(s.get("brand.first_name", "PIZZA"))
        self.brand_second.value = str(s.get("brand.second_name", "BURGER"))
        self.brand_tagline.value = str(s.get("brand.tagline", ""))
        self.rest_headline.value = str(s.get("rest.headline", ""))
        self.rest_cta.value = str(s.get("rest.cta_label", "Toque para pedir"))
        cats = s.get("rest.categories") or ["Pizzas", "Hambúrgueres", "Combos"]
        self.rest_cats.value = ", ".join(str(x) for x in cats)
        self.idle_timeout.value = str(s.get("totem.idle_timeout_seconds", 90))

        self.start_title.value = str(s.get("start.title", "LANCHES"))
        self.roulette_eyebrow.value = str(s.get("roulette.eyebrow", "Pizza & Burger"))
        self.roulette_title.value = str(s.get("roulette.title", "Roleta da Sorte"))
        self.roulette_subtitle.value = str(s.get("roulette.subtitle", ""))

        options = s.get("start.options") or []
        self.start_option_rows = []
        opt_controls: list[ft.Control] = []
        for opt in options:
            oid = opt.get("id", "")
            grad = opt.get("gradient") or opt.get("gradiente") or "linear-gradient(135deg, #FFF1DC 0%, #FFFFFF 70%)"
            lbl_tf = ft.TextField(label=f"Botão ({oid})", value=opt.get("label", ""), width=300)
            emj_tf = ft.TextField(label="Emoji", value=opt.get("emoji", "🍽️"), width=100)
            self.start_option_rows.append((oid, grad, lbl_tf, emj_tf))
            opt_controls.append(ft.Row(spacing=10, controls=[lbl_tf, emj_tf]))
        self.start_options_col.controls = opt_controls

        self.discount_tf.value = cents_to_brl_input(int(s.get("pricing.discount_cents", 0)))
        tax_pct = float(s.get("pricing.tax_rate", 0)) * 100
        self.tax_tf.value = f"{tax_pct:.2f}".rstrip("0").rstrip(".").replace(".", ",") or "0"
        self.combo_price_tf.value = cents_to_brl_input(int(s.get("pricing.burger_combo_cents", 1290)))
        self.upsell_title_tf.value = str(s.get("burger_combo.upsell_title", ""))
        self.upsell_sub_tf.value = str(s.get("burger_combo.upsell_subtitle", ""))
        self.combo_desc_tf.value = str(s.get("burger_combo.description", ""))
        self.combo_img_tf.value = str(s.get("burger_combo.image_url") or "")

        self.page.update()

    def _save_all(self, _: ft.ControlEvent) -> None:
        try:
            discount_cents = parse_brl_to_cents(self.discount_tf.value or "0")
            combo_cents = parse_brl_to_cents(self.combo_price_tf.value or "0")
            tax_pct = float((self.tax_tf.value or "0").replace(",", ".").strip() or "0")
            if tax_pct < 0 or tax_pct > 100:
                raise ValueError("A taxa deve estar entre 0% e 100%.")
            idle_sec = int((self.idle_timeout.value or "90").strip())
            if idle_sec < 10:
                raise ValueError("O tempo de inatividade deve ser de pelo menos 10 segundos.")
        except ValueError as exc:
            self.notify(str(exc), True)
            return

        categories_list = [c.strip() for c in (self.rest_cats.value or "").split(",") if c.strip()]
        start_options = [
            {
                "id": oid,
                "label": (lbl_tf.value or "").strip() or oid.upper(),
                "emoji": (emj_tf.value or "🍽️").strip(),
                "gradient": grad,
            }
            for oid, grad, lbl_tf, emj_tf in self.start_option_rows
        ]

        updates: dict[str, Any] = {
            "brand.first_name": (self.brand_first.value or "PIZZA").strip(),
            "brand.second_name": (self.brand_second.value or "BURGER").strip(),
            "brand.tagline": (self.brand_tagline.value or "").strip(),
            "rest.headline": (self.rest_headline.value or "").strip(),
            "rest.cta_label": (self.rest_cta.value or "Toque para pedir").strip(),
            "rest.categories": categories_list,
            "totem.idle_timeout_seconds": idle_sec,
            "start.title": (self.start_title.value or "LANCHES").strip(),
            "roulette.eyebrow": (self.roulette_eyebrow.value or "").strip(),
            "roulette.title": (self.roulette_title.value or "").strip(),
            "roulette.subtitle": (self.roulette_subtitle.value or "").strip(),
            "pricing.discount_cents": discount_cents,
            "pricing.tax_rate": round(tax_pct / 100.0, 4),
            "pricing.burger_combo_cents": combo_cents,
            "burger_combo.upsell_title": (self.upsell_title_tf.value or "").strip(),
            "burger_combo.upsell_subtitle": (self.upsell_sub_tf.value or "").strip(),
            "burger_combo.description": (self.combo_desc_tf.value or "").strip(),
            "burger_combo.image_url": (self.combo_img_tf.value or "").strip() or None,
        }
        if start_options:
            updates["start.options"] = start_options

        try:
            for key, val in updates.items():
                self.client.put_setting(key, val)
            self.notify("Todas as configurações foram salvas no banco!", False)
            self.refresh()
        except AdminApiError as exc:
            self.notify(str(exc), True)
