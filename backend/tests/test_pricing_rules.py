"""Testes unitários das regras de preço (funções puras, sem banco)."""

import pytest

from app.services.pricing import PricingError, Totals, compute_totals, pizza_unit_price


def test_pizza_price_is_size_plus_crust_plus_most_expensive_flavor():
    assert pizza_unit_price(4490, 800, [0, 500, 300]) == 4490 + 800 + 500


def test_pizza_price_without_flavor_surcharge():
    assert pizza_unit_price(3290, 0, []) == 3290


def test_totals_empty_cart_has_no_discount():
    assert compute_totals(0, 690, 0) == Totals(0, 0, 0, 0)


def test_discount_is_capped_at_subtotal():
    assert compute_totals(500, 690, 0) == Totals(500, 500, 0, 0)


def test_discount_and_tax():
    # (10000 - 690) * 10% = 930.9 -> 931 (arredondamento comercial)
    assert compute_totals(10000, 690, "0.1") == Totals(10000, 690, 931, 10241)


def test_tax_rounding_half_up():
    # 1005 * 0.1 = 100.5 -> 101
    assert compute_totals(1005, 0, 0.1).tax_cents == 101


def test_negative_tax_is_rejected():
    with pytest.raises(PricingError):
        compute_totals(1000, 0, -0.1)
