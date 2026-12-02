"""Cálculo de preços do carrinho — a única fonte de verdade sobre valores.

O cliente (React) envia apenas *o que* quer comprar (ids, tamanhos, sabores);
o servidor busca os preços no banco e calcula tudo. Assim, um cliente
adulterado nunca consegue definir o próprio preço.

As funções puras (`pizza_unit_price`, `compute_totals`) não tocam no banco e
são cobertas diretamente pelos testes unitários.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Combo, PizzaOption, PizzaOptionKind, Product
from ..schemas import CartLine, ComboLine, PizzaLine, ProductLine
from .settings_service import get_setting

QUADRANTS = ("tl", "tr", "bl", "br")


class PricingError(ValueError):
    """Carrinho inválido (produto inexistente, indisponível, opção inválida...)."""


@dataclass(frozen=True)
class PricedLine:
    kind: str
    name: str
    description: str | None
    unit_price_cents: int
    quantity: int
    details: dict[str, Any] = field(default_factory=dict)

    @property
    def total_cents(self) -> int:
        return self.unit_price_cents * self.quantity


@dataclass(frozen=True)
class Totals:
    subtotal_cents: int
    discount_cents: int
    tax_cents: int
    total_cents: int


@dataclass(frozen=True)
class Quote:
    lines: list[PricedLine]
    totals: Totals

    @property
    def total_items(self) -> int:
        return sum(line.quantity for line in self.lines)


# --------------------------------------------------------------------------- #
# Funções puras
# --------------------------------------------------------------------------- #


def pizza_unit_price(size_cents: int, crust_cents: int, flavor_cents: Iterable[int]) -> int:
    """Preço = tamanho + borda + acréscimo do sabor mais caro.

    Regra comum em pizzarias: pizza meio-a-meio cobra pelo sabor mais caro,
    e não pela soma dos acréscimos.
    """
    return size_cents + crust_cents + max(flavor_cents, default=0)


def compute_totals(subtotal_cents: int, discount_cents: int, tax_rate: float | str) -> Totals:
    """Aplica desconto fixo (limitado ao subtotal) e depois a taxa percentual."""
    if subtotal_cents <= 0:
        return Totals(0, 0, 0, 0)

    discount = max(0, min(int(discount_cents), subtotal_cents))
    taxable = subtotal_cents - discount
    rate = Decimal(str(tax_rate))
    if rate < 0:
        raise PricingError("Taxa não pode ser negativa.")
    tax = int((Decimal(taxable) * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return Totals(subtotal_cents, discount, tax, taxable + tax)


# --------------------------------------------------------------------------- #
# Precificação com acesso ao banco
# --------------------------------------------------------------------------- #


class PricingService:
    def __init__(self, db: Session):
        self.db = db

    # ---- linhas -------------------------------------------------------------

    def price_line(self, line: CartLine) -> PricedLine:
        if isinstance(line, ProductLine):
            return self._price_product(line)
        if isinstance(line, PizzaLine):
            return self._price_pizza(line)
        if isinstance(line, ComboLine):
            return self._price_combo(line)
        raise PricingError(f"Tipo de item desconhecido: {line!r}")  # pragma: no cover

    def _price_product(self, line: ProductLine) -> PricedLine:
        product = self.db.get(Product, line.product_id)
        if product is None:
            raise PricingError(f"Produto {line.product_id} não existe.")
        if not product.available:
            raise PricingError(f"'{product.name}' está indisponível no momento.")

        unit = product.price_cents
        name = product.name
        description = product.subtitle
        details: dict[str, Any] = {"product_id": product.id, "with_combo": line.with_combo}

        if line.with_combo:
            if not product.combo_eligible:
                raise PricingError(f"'{product.name}' não pode ser vendido como combo.")
            combo_extra = int(get_setting(self.db, "pricing.burger_combo_cents", 0))
            unit += combo_extra
            name = f"Combo {product.name}"
            description = get_setting(
                self.db, "burger_combo.description", "Hambúrguer + Batata frita + Refrigerante."
            )
            details["combo_extra_cents"] = combo_extra

        return PricedLine("product", name, description, unit, line.quantity, details)

    def _price_pizza(self, line: PizzaLine) -> PricedLine:
        size = self._pizza_option(PizzaOptionKind.SIZE, line.size)
        crust = self._pizza_option(PizzaOptionKind.CRUST, line.crust)

        chosen = {q: getattr(line.flavors, q) for q in QUADRANTS}
        flavors = {slug: self._pizza_option(PizzaOptionKind.FLAVOR, slug) for slug in set(chosen.values())}

        unit = pizza_unit_price(
            size.price_cents, crust.price_cents, (f.price_cents for f in flavors.values())
        )

        # Descrição legível: "Calabresa / Mussarela · Borda Catupiry"
        ordered = list(dict.fromkeys(chosen[q] for q in QUADRANTS))
        counts = Counter(chosen.values())
        flavor_text = " / ".join(
            flavors[s].label + (f" ({counts[s]}/4)" if len(ordered) > 1 and counts[s] > 1 else "")
            for s in ordered
        )
        crust_text = "Sem borda" if crust.slug == "sem" else f"Borda {crust.label}"
        name = f"Pizza {size.label}" + (f" ({len(ordered)} sabores)" if len(ordered) > 1 else "")

        details = {
            "size": size.slug,
            "crust": crust.slug,
            "flavors": chosen,
            "slices": size.meta.get("slices"),
        }
        return PricedLine("pizza", name, f"{flavor_text} · {crust_text}", unit, line.quantity, details)

    def _price_combo(self, line: ComboLine) -> PricedLine:
        combo = self.db.get(Combo, line.combo_id)
        if combo is None or not combo.active:
            raise PricingError(f"Combo {line.combo_id} não está disponível.")
        name = " ".join(p for p in (combo.title, combo.subtitle) if p)
        return PricedLine(
            "combo", name, combo.badge, combo.price_cents, line.quantity, {"combo_id": combo.id}
        )

    def _pizza_option(self, kind: PizzaOptionKind, slug: str) -> PizzaOption:
        option = self.db.scalar(
            select(PizzaOption).where(PizzaOption.kind == kind, PizzaOption.slug == slug)
        )
        if option is None or not option.available:
            labels = {"size": "Tamanho", "crust": "Borda", "flavor": "Sabor"}
            raise PricingError(f"{labels[kind.value]} '{slug}' indisponível.")
        return option

    # ---- carrinho -----------------------------------------------------------

    def quote(self, lines: Iterable[CartLine]) -> Quote:
        priced = [self.price_line(line) for line in lines]
        subtotal = sum(p.total_cents for p in priced)
        totals = compute_totals(
            subtotal,
            discount_cents=int(get_setting(self.db, "pricing.discount_cents", 0)),
            tax_rate=get_setting(self.db, "pricing.tax_rate", 0),
        )
        return Quote(priced, totals)
