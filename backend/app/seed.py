"""Dados iniciais — migrados dos valores que estavam fixos no código React.

Uso:
    python -m app.seed            # popula apenas se o banco estiver vazio
    python -m app.seed --reset    # apaga TUDO (inclusive pedidos) e recria

Origem de cada bloco:
- categorias/combos/pizzas/bebidas ........ pages/TelaPrincipal/Home.jsx (CONTENT)
- hambúrgueres + combo do upsell .......... pages/VendaDeHamburguer/BurgerUpsellScreen.jsx
- tamanhos/bordas/sabores ................. pages/CustomizadorDePizza/PizzaCustomizer.jsx
- roleta .................................. pages/RoletaDeComida/RoletaTotem.jsx (MENU_ITEMS)
- textos .................................. TelaDescanso, TelaEscolhaInicial, RoletaTotem
- desconto/taxa ........................... SacolaLight.jsx (DESCONTO) e useCartStore.js (TAX_RATE)

Como as telas tinham listas diferentes para o mesmo tipo de produto, os itens
foram unificados em UM catálogo; a roleta agora aponta para esse catálogo.
"""

from __future__ import annotations

import argparse

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import Base
from .models import (
    AppSetting,
    Category,
    Combo,
    PizzaOption,
    PizzaOptionKind,
    Product,
    RouletteItem,
)

UNSPLASH = "https://images.unsplash.com/{id}?auto=format&fit=crop&w=600&q=80"

CATEGORIES = [
    {
        "slug": "pizzas",
        "kind": "pizza",
        "tab_label": "Pizza",
        "grid_title": "Pizzas Especiais",
        "build_title": "MONTE SUA PIZZA",
        "build_description": "Escolha sua massa, sabores e crie do seu jeito!",
        "build_emoji": "🍕",
        "sort_order": 1,
        "combo": {
            "title": "PIZZA GRANDE",
            "subtitle": "+ REFRIGERANTE 2L",
            "price_cents": 6490,
            "emoji": "🍕",
            "extra_emoji": "🥤",
        },
    },
    {
        "slug": "hamburgueres",
        "kind": "burger",
        "tab_label": "Hambúrguer",
        "grid_title": "Hambúrgueres",
        "build_title": "MONTE SEU BURGER",
        "build_description": "Escolha o pão, o ponto e os adicionais do seu jeito!",
        "build_emoji": "🍔",
        "sort_order": 2,
        "combo": {
            "title": "HAMBÚRGUER DUPLO",
            "subtitle": "+ REFRIGERANTE 2L",
            "price_cents": 4990,
            "emoji": "🍔",
            "extra_emoji": "🥤",
        },
    },
    {
        "slug": "bebidas",
        "kind": "drink",
        "tab_label": "Bebidas",
        "grid_title": "Refrigerantes",
        "sort_order": 3,
    },
]

PRODUCTS = {
    "pizzas": [
        dict(slug="calabresa", name="Calabresa", subtitle="Cebola e azeitonas", price_cents=4990, glow="from-orange-100"),
        dict(slug="margherita", name="Margherita", subtitle="Manjericão fresco", price_cents=4790, glow="from-red-100"),
        dict(slug="frango-catupiry", name="Frango Catupiry", subtitle="Cremosa e suculenta", price_cents=5290, glow="from-yellow-100"),
        dict(slug="portuguesa", name="Portuguesa", subtitle="Receita completa", price_cents=5490, glow="from-amber-100"),
        dict(slug="mussarela", name="Mussarela", subtitle="Clássica e cremosa", price_cents=4990, glow="from-yellow-100"),
        dict(slug="quatro-queijos", name="Quatro Queijos", subtitle="Para os amantes de queijo", price_cents=6290, glow="from-amber-100"),
    ],
    "hamburgueres": [
        dict(
            slug="cheeseburger-classico", name="Cheeseburger Clássico", short_name="Cheeseburger",
            subtitle="Sabor e suculência", price_cents=2990, glow="from-amber-100",
            description="Pão brioche, blend 150g, queijo cheddar, alface, tomate e molho especial.",
            image_url=UNSPLASH.format(id="photo-1568901346375-23c9450c58cd"),
        ),
        dict(
            slug="bacon-burger", name="Bacon Burger", subtitle="Cheddar cremoso", price_cents=3490,
            glow="from-orange-100",
            description="Pão brioche, blend 150g, bacon crocante, queijo cheddar e molho barbecue.",
            image_url=UNSPLASH.format(id="photo-1553979459-d2229ba7433b"),
        ),
        dict(
            slug="duplo-cheddar", name="Duplo Cheddar", subtitle="Dois blends", price_cents=3990,
            glow="from-red-100",
            description="Dois blends de 120g, cheddar duplo, cebola caramelizada e molho da casa.",
            image_url=UNSPLASH.format(id="photo-1550547660-d9450f859349"),
        ),
        dict(
            slug="burger-salada", name="Burger Salada", subtitle="Leve e fresco", price_cents=2790,
            glow="from-green-100",
            description="Pão brioche, blend 150g, queijo prato, alface, tomate e maionese temperada.",
            image_url=UNSPLASH.format(id="photo-1572802419224-296b0aeee0d9"),
        ),
        dict(slug="duplo-smash", name="Duplo Smash", short_name="Smash Burger", subtitle="Dois blends smash", price_cents=3290, glow="from-red-100"),
        dict(slug="frango-crocante", name="Frango Crocante", short_name="Chicken Burger", subtitle="Empanado na hora", price_cents=2690, glow="from-yellow-100"),
        dict(slug="burger-da-casa", name="Burger da Casa", subtitle="Receita da casa", price_cents=3490, glow="from-orange-100"),
    ],
    "bebidas": [
        dict(slug="cola-2l", name="Cola 2L", subtitle="Gelada", price_cents=1200, glow="from-red-100"),
        dict(slug="guarana-2l", name="Guaraná 2L", subtitle="Gelado", price_cents=1000, glow="from-green-100"),
        dict(slug="laranja-2l", name="Laranja 2L", subtitle="Gelada", price_cents=1000, glow="from-orange-100"),
        dict(slug="limao-2l", name="Limão 2L", subtitle="Gelado", price_cents=1000, glow="from-lime-100"),
    ],
}

CATEGORY_DEFAULTS = {
    "pizzas": {"emoji": "🍕"},
    "hamburgueres": {"emoji": "🍔", "combo_eligible": True},
    "bebidas": {"emoji": "🥤"},
}

PIZZA_OPTIONS = [
    # Tamanhos: price_cents é o preço base da pizza.
    (PizzaOptionKind.SIZE, "p", "Pequena", 3290, {"scale": 0.8, "slices": 4}),
    (PizzaOptionKind.SIZE, "m", "Média", 4490, {"scale": 0.87, "slices": 6, "default": True}),
    (PizzaOptionKind.SIZE, "g", "Grande", 5490, {"scale": 0.94, "slices": 8}),
    (PizzaOptionKind.SIZE, "gg", "Gigante", 6490, {"scale": 1, "slices": 10}),
    # Bordas: price_cents é acréscimo.
    (PizzaOptionKind.CRUST, "sem", "Sem Borda", 0, {"ring": "#E9B872", "ringDark": "#D49A4F", "default": True}),
    (PizzaOptionKind.CRUST, "catupiry", "Catupiry", 0, {"ring": "#FFF1CC", "ringDark": "#F0D58F"}),
    (PizzaOptionKind.CRUST, "chocolate", "Chocolate", 0, {"ring": "#7A4A2A", "ringDark": "#4E2B14"}),
    # Sabores: `home` é o quadrante onde a arte SVG foi desenhada (ver PizzaCustomizer.jsx).
    (PizzaOptionKind.FLAVOR, "calabresa", "Calabresa", 0, {"color": "#E8742A", "home": 0}),
    (PizzaOptionKind.FLAVOR, "mussarela", "Mussarela", 0, {"color": "#F7D774", "home": 90}),
    (PizzaOptionKind.FLAVOR, "frango", "Frango", 0, {"color": "#EFA851", "home": 270}),
    (PizzaOptionKind.FLAVOR, "portuguesa", "Portuguesa", 0, {"color": "#E3562F", "home": 180}),
]

# Intercalados pizza/burger para contraste de cor entre fatias vizinhas.
ROULETTE = [
    ("calabresa", None),
    ("cheeseburger-classico", "Cheeseburger"),
    ("mussarela", None),
    ("bacon-burger", None),
    ("portuguesa", None),
    ("duplo-smash", "Smash Burger"),
    ("frango-catupiry", None),
    ("frango-crocante", "Chicken Burger"),
    ("quatro-queijos", None),
    ("burger-da-casa", None),
]

SETTINGS: list[tuple[str, object, str, bool]] = [
    # (chave, valor, descrição, pública)
    ("brand.first_name", "PIZZA", "Primeira palavra da marca", True),
    ("brand.second_name", "BURGER", "Segunda palavra da marca", True),
    ("brand.tagline", "Duas paixões, um só lugar", "Slogan da tela de descanso", True),
    ("rest.headline", "Escolha seus sabores favoritos e monte seu pedido do seu jeito.", "Texto da tela de descanso", True),
    ("rest.cta_label", "Toque para pedir", "Botão da tela de descanso", True),
    ("rest.categories", ["Pizzas", "Hambúrgueres", "Combos"], "Lista exibida na tela de descanso", True),
    ("start.title", "LANCHES", "Título da tela de escolha inicial", True),
    (
        "start.options",
        [
            {"id": "pizzas", "label": "PIZZAS", "emoji": "🍕", "gradient": "linear-gradient(135deg, #FFF1DC 0%, #FFFFFF 70%)"},
            {"id": "hamburgueres", "label": "HAMBÚRGUERES", "emoji": "🍔", "gradient": "linear-gradient(135deg, #FFE4E4 0%, #FFFFFF 70%)"},
            {"id": "extras", "label": "EXTRAS", "emoji": "🍟", "gradient": "linear-gradient(135deg, #FFF6D6 0%, #FFFFFF 70%)"},
            {"id": "nao-sei", "label": "NÃO SEI O QUE PEDIR", "emoji": "🎰", "gradient": "linear-gradient(135deg, #EDE4FF 0%, #FFFFFF 70%)"},
        ],
        "Botões da tela de escolha inicial",
        True,
    ),
    ("roulette.eyebrow", "Pizza & Burger", "Texto acima do título da roleta", True),
    ("roulette.title", "Roleta da Sorte", "Título da roleta", True),
    ("roulette.subtitle", "Gire e descubra o seu lanche!", "Subtítulo da roleta", True),
    ("burger_combo.upsell_title", "Que tal um combo?", "Título do pop-up de upsell", True),
    ("burger_combo.upsell_subtitle", "Batata + Bebida por apenas", "Subtítulo do pop-up de upsell", True),
    ("burger_combo.description", "Hambúrguer + Batata frita + Refrigerante.", "Descrição do combo", True),
    ("burger_combo.image_url", UNSPLASH.format(id="photo-1630384060421-cb20d0e0649d"), "Imagem do combo", True),
    ("pricing.burger_combo_cents", 1290, "Acréscimo para transformar hambúrguer em combo (centavos)", True),
    ("pricing.discount_cents", 690, "Desconto fixo aplicado na sacola (centavos)", True),
    ("pricing.tax_rate", 0, "Taxa sobre o subtotal após desconto (0.1 = 10%)", True),
    ("totem.idle_timeout_seconds", 90, "Segundos sem toque até voltar à tela de descanso", True),
]


def is_seeded(db: Session) -> bool:
    return (db.scalar(select(func.count()).select_from(Category)) or 0) > 0


def seed(db: Session) -> None:
    """Insere todos os dados iniciais. Supõe banco vazio."""
    products_by_slug: dict[str, Product] = {}

    for cat_data in CATEGORIES:
        data = dict(cat_data)
        combo_data = data.pop("combo", None)
        category = Category(**data)
        db.add(category)
        db.flush()

        if combo_data:
            db.add(Combo(category_id=category.id, **combo_data))

        defaults = CATEGORY_DEFAULTS.get(category.slug, {})
        for order, prod in enumerate(PRODUCTS.get(category.slug, []), start=1):
            product = Product(category_id=category.id, sort_order=order, **{**defaults, **prod})
            db.add(product)
            products_by_slug[product.slug] = product

    for order, (kind, slug, label, price, meta) in enumerate(PIZZA_OPTIONS, start=1):
        db.add(PizzaOption(kind=kind, slug=slug, label=label, price_cents=price, meta=meta, sort_order=order))

    db.flush()
    for order, (slug, label) in enumerate(ROULETTE, start=1):
        db.add(RouletteItem(product_id=products_by_slug[slug].id, label=label, sort_order=order))

    for key, value, description, public in SETTINGS:
        db.add(AppSetting(key=key, value=value, description=description, public=public))

    db.commit()


def seed_if_empty(db: Session) -> bool:
    if is_seeded(db):
        return False
    seed(db)
    return True


def main() -> None:  # pragma: no cover - utilitário de linha de comando
    from .config import load_settings
    from .database import build_engine, build_session_factory

    parser = argparse.ArgumentParser(description="Popula o banco do totem.")
    parser.add_argument("--reset", action="store_true", help="apaga e recria todas as tabelas")
    args = parser.parse_args()

    settings = load_settings()
    engine = build_engine(settings.database_url)
    if args.reset:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with build_session_factory(engine)() as db:
        created = seed_if_empty(db)
    print("Banco populado." if created else "Banco já possui dados; nada foi alterado.")
    print(f"-> {settings.database_url}")


if __name__ == "__main__":  # pragma: no cover
    main()
