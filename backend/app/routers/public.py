"""Rotas públicas usadas pelo totem."""

from typing import Annotated, Any

from fastapi import APIRouter, HTTPException, Query, status

from ..deps import DbSession
from ..models import OrderStatus
from ..schemas import CartIn, MenuOut, OrderCreate, OrderOut, OrderStatusUpdate, PricedLineOut, QuoteOut
from ..services import orders as order_service
from ..services.menu import build_menu
from ..services.pricing import PricingService
from ..services.settings_service import get_public_settings

router = APIRouter(prefix="/api", tags=["totem"])


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/menu", response_model=MenuOut)
def get_menu(db: DbSession) -> MenuOut:
    """Cardápio completo: abas, produtos, combos, opções de pizza e roleta."""
    return build_menu(db)


@router.get("/settings")
def get_settings(db: DbSession) -> dict[str, Any]:
    """Textos e parâmetros configuráveis das telas (apenas os públicos)."""
    return get_public_settings(db)


@router.post("/cart/quote", response_model=QuoteOut)
def quote_cart(payload: CartIn, db: DbSession) -> QuoteOut:
    """Calcula subtotal/desconto/taxa/total sem criar pedido (usado pela sacola)."""
    quote = PricingService(db).quote(payload.items)
    return QuoteOut(
        items=[
            PricedLineOut(
                kind=line.kind,
                name=line.name,
                description=line.description,
                unit_price_cents=line.unit_price_cents,
                quantity=line.quantity,
                total_cents=line.total_cents,
                details=line.details,
            )
            for line in quote.lines
        ],
        total_items=quote.total_items,
        **vars(quote.totals),
    )


@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: DbSession):
    return order_service.create_order(db, payload)


@router.get("/orders", response_model=list[OrderOut])
def list_orders(
    db: DbSession,
    status_filter: Annotated[list[OrderStatus] | None, Query(alias="status")] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
):
    return order_service.list_orders(db, status_filter, limit)


@router.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: DbSession):
    try:
        return order_service.get_order(db, order_id)
    except order_service.OrderNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Pedido não encontrado.") from None


@router.patch("/orders/{order_id}/status", response_model=OrderOut)
def update_order_status(order_id: int, payload: OrderStatusUpdate, db: DbSession):
    try:
        return order_service.update_status(db, order_id, payload.status)
    except order_service.OrderNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Pedido não encontrado.") from None
    except order_service.InvalidStatusTransition as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from None
