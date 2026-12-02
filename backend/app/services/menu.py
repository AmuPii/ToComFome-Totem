"""Monta o cardápio completo consumido pelo totem em `GET /api/menu`."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models import Category, Combo, PizzaOption, PizzaOptionKind, Product, RouletteItem
from ..schemas import (
    BuildCardOut,
    BurgerComboOut,
    CategoryOut,
    ComboOut,
    MenuOut,
    PizzaMenuOut,
    PizzaOptionOut,
    ProductOut,
    RouletteItemOut,
)
from .settings_service import get_setting


def _pizza_options(db: Session, kind: PizzaOptionKind) -> list[PizzaOptionOut]:
    rows = db.scalars(
        select(PizzaOption)
        .where(PizzaOption.kind == kind, PizzaOption.available.is_(True))
        .order_by(PizzaOption.sort_order, PizzaOption.id)
    )
    return [PizzaOptionOut.model_validate(r) for r in rows]


def build_menu(db: Session) -> MenuOut:
    categories = db.scalars(
        select(Category)
        .where(Category.active.is_(True))
        .options(selectinload(Category.products))
        .order_by(Category.sort_order, Category.id)
    ).all()

    combos = {
        c.category_id: c
        for c in db.scalars(select(Combo).where(Combo.active.is_(True)).order_by(Combo.id.desc()))
    }

    category_out = []
    for cat in categories:
        products = sorted(
            (p for p in cat.products if p.available), key=lambda p: (p.sort_order, p.id)
        )
        build = (
            BuildCardOut(
                title=cat.build_title,
                description=cat.build_description,
                emoji=cat.build_emoji,
                image_url=cat.build_image_url,
            )
            if cat.build_title
            else None
        )
        combo = combos.get(cat.id)
        category_out.append(
            CategoryOut(
                slug=cat.slug,
                kind=cat.kind,
                tab_label=cat.tab_label,
                grid_title=cat.grid_title,
                build=build,
                combo=ComboOut.model_validate(combo) if combo else None,
                products=[ProductOut.model_validate(p) for p in products],
            )
        )

    roulette_rows = db.scalars(
        select(RouletteItem)
        .join(RouletteItem.product)
        .join(Product.category)
        .where(
            RouletteItem.active.is_(True),
            Product.available.is_(True),
            Category.active.is_(True),
        )
        .options(selectinload(RouletteItem.product).selectinload(Product.category))
        .order_by(RouletteItem.sort_order, RouletteItem.id)
    )
    roulette = [
        RouletteItemOut(
            id=r.id,
            product_id=r.product_id,
            label=r.label or r.product.short_name or r.product.name,
            name=r.product.name,
            kind=r.product.category.kind,
            price_cents=r.product.price_cents,
            emoji=r.product.emoji,
            image_url=r.product.image_url,
        )
        for r in roulette_rows
    ]

    return MenuOut(
        categories=category_out,
        pizza=PizzaMenuOut(
            sizes=_pizza_options(db, PizzaOptionKind.SIZE),
            crusts=_pizza_options(db, PizzaOptionKind.CRUST),
            flavors=_pizza_options(db, PizzaOptionKind.FLAVOR),
        ),
        burger_combo=BurgerComboOut(
            price_cents=int(get_setting(db, "pricing.burger_combo_cents", 0)),
            description=get_setting(db, "burger_combo.description", ""),
            image_url=get_setting(db, "burger_combo.image_url"),
        ),
        roulette=roulette,
    )
