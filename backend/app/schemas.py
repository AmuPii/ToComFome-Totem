"""Schemas Pydantic: contratos de entrada e saída da API."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .models import OrderStatus, PizzaOptionKind

Cents = Annotated[int, Field(ge=0, description="Valor em centavos (4990 = R$ 49,90)")]
Slug = Annotated[str, Field(min_length=1, max_length=60, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")]
Quantity = Annotated[int, Field(ge=1, le=50)]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------------------------------- #
# Catálogo (leitura pública)
# --------------------------------------------------------------------------- #


class ProductOut(ORMModel):
    id: int
    slug: str
    name: str
    short_name: str | None
    subtitle: str | None
    description: str | None
    price_cents: int
    emoji: str | None
    image_url: str | None
    glow: str | None
    combo_eligible: bool


class ComboOut(ORMModel):
    id: int
    badge: str
    title: str
    subtitle: str | None
    price_cents: int
    emoji: str | None
    extra_emoji: str | None
    image_url: str | None
    extra_image_url: str | None


class BuildCardOut(BaseModel):
    title: str
    description: str | None
    emoji: str | None
    image_url: str | None


class CategoryOut(BaseModel):
    slug: str
    kind: str
    tab_label: str
    grid_title: str
    build: BuildCardOut | None
    combo: ComboOut | None
    products: list[ProductOut]


class PizzaOptionOut(ORMModel):
    id: int
    slug: str
    label: str
    price_cents: int
    meta: dict[str, Any]


class PizzaMenuOut(BaseModel):
    sizes: list[PizzaOptionOut]
    crusts: list[PizzaOptionOut]
    flavors: list[PizzaOptionOut]


class BurgerComboOut(BaseModel):
    price_cents: int
    description: str
    image_url: str | None


class RouletteItemOut(BaseModel):
    id: int
    product_id: int
    label: str
    name: str
    kind: str
    price_cents: int
    emoji: str | None
    image_url: str | None


class MenuOut(BaseModel):
    categories: list[CategoryOut]
    pizza: PizzaMenuOut
    burger_combo: BurgerComboOut
    roulette: list[RouletteItemOut]


# --------------------------------------------------------------------------- #
# Carrinho / pedidos
# --------------------------------------------------------------------------- #


class ProductLine(BaseModel):
    kind: Literal["product"] = "product"
    product_id: int
    quantity: Quantity = 1
    with_combo: bool = Field(False, description="Hambúrguer + batata + refri")


class PizzaFlavors(BaseModel):
    """Sabor de cada quadrante. Para sabor único, repita o mesmo slug."""

    tl: str
    tr: str
    bl: str
    br: str


class PizzaLine(BaseModel):
    kind: Literal["pizza"] = "pizza"
    size: str
    crust: str
    flavors: PizzaFlavors
    quantity: Quantity = 1


class ComboLine(BaseModel):
    kind: Literal["combo"] = "combo"
    combo_id: int
    quantity: Quantity = 1


CartLine = Annotated[Union[ProductLine, PizzaLine, ComboLine], Field(discriminator="kind")]


class CartIn(BaseModel):
    items: list[CartLine] = Field(default_factory=list, max_length=100)


class OrderCreate(CartIn):
    items: list[CartLine] = Field(min_length=1, max_length=100)
    customer_name: str | None = Field(None, max_length=80)
    payment_method: str | None = Field(None, max_length=30)

    @field_validator("customer_name")
    @classmethod
    def _normalize_customer_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class PricedLineOut(BaseModel):
    kind: str
    name: str
    description: str | None
    unit_price_cents: int
    quantity: int
    total_cents: int
    details: dict[str, Any]


class QuoteOut(BaseModel):
    items: list[PricedLineOut]
    total_items: int
    subtotal_cents: int
    discount_cents: int
    tax_cents: int
    total_cents: int


class OrderItemOut(ORMModel):
    id: int
    kind: str
    name: str
    description: str | None
    unit_price_cents: int
    quantity: int
    total_cents: int
    details: dict[str, Any]


class OrderOut(ORMModel):
    id: int
    number: int
    status: OrderStatus
    customer_name: str | None
    payment_method: str | None
    subtotal_cents: int
    discount_cents: int
    tax_cents: int
    total_cents: int
    created_at: datetime
    updated_at: datetime
    items: list[OrderItemOut]


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


# --------------------------------------------------------------------------- #
# Administração (CRUD)
# --------------------------------------------------------------------------- #


class CategoryBase(BaseModel):
    slug: Slug
    kind: Literal["pizza", "burger", "drink", "other"]
    tab_label: str = Field(min_length=1, max_length=60)
    grid_title: str = Field(min_length=1, max_length=80)
    build_title: str | None = Field(None, max_length=80)
    build_description: str | None = Field(None, max_length=200)
    build_emoji: str | None = Field(None, max_length=16)
    build_image_url: str | None = Field(None, max_length=300)
    sort_order: int = 0
    active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    slug: Slug | None = None
    kind: Literal["pizza", "burger", "drink", "other"] | None = None
    tab_label: str | None = Field(None, min_length=1, max_length=60)
    grid_title: str | None = Field(None, min_length=1, max_length=80)
    build_title: str | None = Field(None, max_length=80)
    build_description: str | None = Field(None, max_length=200)
    build_emoji: str | None = Field(None, max_length=16)
    build_image_url: str | None = Field(None, max_length=300)
    sort_order: int | None = None
    active: bool | None = None


class CategoryAdminOut(CategoryBase, ORMModel):
    id: int


class ProductBase(BaseModel):
    slug: Slug
    category_id: int
    name: str = Field(min_length=1, max_length=80)
    short_name: str | None = Field(None, max_length=40)
    subtitle: str | None = Field(None, max_length=120)
    description: str | None = Field(None, max_length=2000)
    price_cents: Cents
    emoji: str | None = Field(None, max_length=16)
    image_url: str | None = Field(None, max_length=300)
    glow: str | None = Field(None, max_length=40)
    combo_eligible: bool = False
    available: bool = True
    sort_order: int = 0


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    slug: Slug | None = None
    category_id: int | None = None
    name: str | None = Field(None, min_length=1, max_length=80)
    short_name: str | None = Field(None, max_length=40)
    subtitle: str | None = Field(None, max_length=120)
    description: str | None = Field(None, max_length=2000)
    price_cents: Cents | None = None
    emoji: str | None = Field(None, max_length=16)
    image_url: str | None = Field(None, max_length=300)
    glow: str | None = Field(None, max_length=40)
    combo_eligible: bool | None = None
    available: bool | None = None
    sort_order: int | None = None


class ProductAdminOut(ProductBase, ORMModel):
    id: int


class ComboBase(BaseModel):
    category_id: int
    badge: str = Field("COMBO DO DIA", max_length=40)
    title: str = Field(min_length=1, max_length=80)
    subtitle: str | None = Field(None, max_length=120)
    price_cents: Cents
    emoji: str | None = Field(None, max_length=16)
    extra_emoji: str | None = Field(None, max_length=16)
    image_url: str | None = Field(None, max_length=300)
    extra_image_url: str | None = Field(None, max_length=300)
    active: bool = True


class ComboCreate(ComboBase):
    pass


class ComboUpdate(BaseModel):
    category_id: int | None = None
    badge: str | None = Field(None, max_length=40)
    title: str | None = Field(None, min_length=1, max_length=80)
    subtitle: str | None = Field(None, max_length=120)
    price_cents: Cents | None = None
    emoji: str | None = Field(None, max_length=16)
    extra_emoji: str | None = Field(None, max_length=16)
    image_url: str | None = Field(None, max_length=300)
    extra_image_url: str | None = Field(None, max_length=300)
    active: bool | None = None


class ComboAdminOut(ComboBase, ORMModel):
    id: int


class PizzaOptionBase(BaseModel):
    kind: PizzaOptionKind
    slug: Slug
    label: str = Field(min_length=1, max_length=60)
    price_cents: Cents = 0
    meta: dict[str, Any] = Field(default_factory=dict)
    available: bool = True
    sort_order: int = 0


class PizzaOptionCreate(PizzaOptionBase):
    pass


class PizzaOptionUpdate(BaseModel):
    kind: PizzaOptionKind | None = None
    slug: Slug | None = None
    label: str | None = Field(None, min_length=1, max_length=60)
    price_cents: Cents | None = None
    meta: dict[str, Any] | None = None
    available: bool | None = None
    sort_order: int | None = None


class PizzaOptionAdminOut(PizzaOptionBase, ORMModel):
    id: int


class RouletteItemBase(BaseModel):
    product_id: int
    label: str | None = Field(None, max_length=40)
    active: bool = True
    sort_order: int = 0


class RouletteItemCreate(RouletteItemBase):
    pass


class RouletteItemUpdate(BaseModel):
    product_id: int | None = None
    label: str | None = Field(None, max_length=40)
    active: bool | None = None
    sort_order: int | None = None


class RouletteItemAdminOut(RouletteItemBase, ORMModel):
    id: int


class SettingOut(ORMModel):
    key: str
    value: Any
    description: str | None
    public: bool


class SettingUpdate(BaseModel):
    value: Any
    description: str | None = Field(None, max_length=200)
    public: bool | None = None


class UploadOut(BaseModel):
    url: str
    filename: str
    size_bytes: int
