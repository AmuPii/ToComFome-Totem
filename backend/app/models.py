"""Tabelas do banco (SQLAlchemy 2.0, estilo tipado).

Convenção: todo valor monetário é inteiro em CENTAVOS (`*_cents`), evitando
erros de ponto flutuante. A formatação "R$ 49,90" é responsabilidade da UI.
"""

from __future__ import annotations

import enum
from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Category(Base):
    """Abas do cardápio (Pizza, Hambúrguer, Bebidas) e textos de cada aba."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    kind: Mapped[str] = mapped_column(String(20))  # pizza | burger | drink | other
    tab_label: Mapped[str] = mapped_column(String(60))
    grid_title: Mapped[str] = mapped_column(String(80))
    build_title: Mapped[str | None] = mapped_column(String(80), default=None)
    build_description: Mapped[str | None] = mapped_column(String(200), default=None)
    build_emoji: Mapped[str | None] = mapped_column(String(16), default=None)
    build_image_url: Mapped[str | None] = mapped_column(String(300), default=None)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    products: Mapped[list[Product]] = relationship(back_populates="category")


class Product(Base):
    """Item vendável do catálogo (pizza pronta, hambúrguer, bebida...)."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"))
    name: Mapped[str] = mapped_column(String(80))
    short_name: Mapped[str | None] = mapped_column(String(40), default=None)
    subtitle: Mapped[str | None] = mapped_column(String(120), default=None)
    description: Mapped[str | None] = mapped_column(Text, default=None)
    price_cents: Mapped[int] = mapped_column(Integer)
    emoji: Mapped[str | None] = mapped_column(String(16), default=None)
    image_url: Mapped[str | None] = mapped_column(String(300), default=None)
    glow: Mapped[str | None] = mapped_column(String(40), default=None)
    # Hambúrgueres podem virar combo (+ batata + refri) pelo preço de `burger_combo_price_cents`.
    combo_eligible: Mapped[bool] = mapped_column(Boolean, default=False)
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    category: Mapped[Category] = relationship(back_populates="products")


class Combo(Base):
    """Card "COMBO DO DIA" exibido no topo de cada aba."""

    __tablename__ = "combos"

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="CASCADE"))
    badge: Mapped[str] = mapped_column(String(40), default="COMBO DO DIA")
    title: Mapped[str] = mapped_column(String(80))
    subtitle: Mapped[str | None] = mapped_column(String(120), default=None)
    price_cents: Mapped[int] = mapped_column(Integer)
    emoji: Mapped[str | None] = mapped_column(String(16), default=None)
    extra_emoji: Mapped[str | None] = mapped_column(String(16), default=None)
    image_url: Mapped[str | None] = mapped_column(String(300), default=None)
    extra_image_url: Mapped[str | None] = mapped_column(String(300), default=None)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    category: Mapped[Category] = relationship()


class PizzaOptionKind(str, enum.Enum):
    SIZE = "size"
    CRUST = "crust"
    FLAVOR = "flavor"


class PizzaOption(Base):
    """Opções do customizador: tamanhos, bordas e sabores.

    `price_cents`: preço base (tamanho) ou acréscimo (borda/sabor).
    `meta`: dados visuais livres usados pelo React (scale, slices, cores...).
    """

    __tablename__ = "pizza_options"
    __table_args__ = (UniqueConstraint("kind", "slug", name="uq_pizza_option_kind_slug"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[PizzaOptionKind] = mapped_column(Enum(PizzaOptionKind, native_enum=False))
    slug: Mapped[str] = mapped_column(String(40))
    label: Mapped[str] = mapped_column(String(60))
    price_cents: Mapped[int] = mapped_column(Integer, default=0)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class RouletteItem(Base):
    """Fatia da roleta. Preço e nome vêm do produto (fonte única de verdade)."""

    __tablename__ = "roulette_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    label: Mapped[str | None] = mapped_column(String(40), default=None)  # texto curto na fatia
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    product: Mapped[Product] = relationship()


class AppSetting(Base):
    """Configurações chave/valor (textos das telas, regras de preço...)."""

    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(80), primary_key=True)
    value: Mapped[object] = mapped_column(JSON)
    description: Mapped[str | None] = mapped_column(String(200), default=None)
    public: Mapped[bool] = mapped_column(Boolean, default=True)  # exposta em GET /api/settings


class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    READY = "ready"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(Integer, index=True)  # senha exibida ao cliente
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, native_enum=False), default=OrderStatus.PENDING
    )
    customer_name: Mapped[str | None] = mapped_column(String(80), default=None)
    payment_method: Mapped[str | None] = mapped_column(String(30), default=None)
    subtotal_cents: Mapped[int] = mapped_column(Integer)
    discount_cents: Mapped[int] = mapped_column(Integer, default=0)
    tax_cents: Mapped[int] = mapped_column(Integer, default=0)
    total_cents: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    items: Mapped[list[OrderItem]] = relationship(
        back_populates="order", cascade="all, delete-orphan", order_by="OrderItem.id"
    )


class OrderItem(Base):
    """Linha do pedido. Guarda um *snapshot* de nome/preço no momento da compra,
    para que alterações futuras no cardápio não mudem pedidos antigos."""

    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"))
    kind: Mapped[str] = mapped_column(String(20))  # product | pizza | combo
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(String(300), default=None)
    unit_price_cents: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer)
    total_cents: Mapped[int] = mapped_column(Integer)
    details: Mapped[dict] = mapped_column(JSON, default=dict)

    order: Mapped[Order] = relationship(back_populates="items")
