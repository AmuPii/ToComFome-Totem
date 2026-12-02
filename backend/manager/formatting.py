"""Utilitários de formatação e conversão (centavos <-> BRL, slugs) do Gerenciador."""

from __future__ import annotations

import re
import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def cents_to_brl(cents: int | None) -> str:
    value = (cents or 0) / 100
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def cents_to_brl_input(cents: int | None) -> str:
    value = Decimal(cents or 0) / Decimal(100)
    return f"{value:.2f}".replace(".", ",")


def parse_brl_to_cents(raw: str) -> int:
    text = (raw or "").strip().replace("R$", "").replace(" ", "")
    if not text:
        raise ValueError("Informe um valor em reais (ex.: 49,90).")

    if "," in text and "." in text:
        # Formato 1.234,56
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")

    try:
        dec = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"Valor monetário inválido: '{raw}'. Use o formato 49,90.") from exc

    if dec < 0:
        raise ValueError("O preço não pode ser negativo.")

    return int((dec * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def slugify(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text or "")
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_only).strip("-")
    return slug[:60] or "item"
