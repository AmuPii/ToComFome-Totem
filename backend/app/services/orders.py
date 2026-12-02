"""Criação e ciclo de vida dos pedidos."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..models import Order, OrderItem, OrderStatus
from ..schemas import OrderCreate
from .pricing import PricingService

# Máquina de estados do pedido: de onde para onde é permitido ir.
ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}

MAX_ORDER_NUMBER = 999  # senha exibida no painel: 1..999 e recomeça


class OrderNotFound(LookupError):
    pass


class InvalidStatusTransition(ValueError):
    pass


def _next_number(db: Session) -> int:
    last = db.scalar(select(Order.number).order_by(Order.id.desc()).limit(1))
    return 1 if last is None else last % MAX_ORDER_NUMBER + 1


def create_order(db: Session, payload: OrderCreate) -> Order:
    quote = PricingService(db).quote(payload.items)

    order = Order(
        number=_next_number(db),
        status=OrderStatus.PENDING,
        customer_name=payload.customer_name,
        payment_method=payload.payment_method,
        subtotal_cents=quote.totals.subtotal_cents,
        discount_cents=quote.totals.discount_cents,
        tax_cents=quote.totals.tax_cents,
        total_cents=quote.totals.total_cents,
        items=[
            OrderItem(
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
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def get_order(db: Session, order_id: int) -> Order:
    order = db.get(Order, order_id, options=[selectinload(Order.items)])
    if order is None:
        raise OrderNotFound(order_id)
    return order


def list_orders(
    db: Session, status: list[OrderStatus] | None = None, limit: int = 50
) -> list[Order]:
    stmt = select(Order).options(selectinload(Order.items)).order_by(Order.id.desc()).limit(limit)
    if status:
        stmt = stmt.where(Order.status.in_(status))
    return list(db.scalars(stmt))


def update_status(db: Session, order_id: int, new_status: OrderStatus) -> Order:
    order = get_order(db, order_id)
    if new_status == order.status:
        return order
    if new_status not in ALLOWED_TRANSITIONS[order.status]:
        raise InvalidStatusTransition(
            f"Não é possível mudar de '{order.status.value}' para '{new_status.value}'."
        )
    order.status = new_status
    db.commit()
    db.refresh(order)
    return order
