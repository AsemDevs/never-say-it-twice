"""Amounts as the ledger import takes them."""
from decimal import ROUND_HALF_UP, Decimal


def to_minor(amount):
    """`amount` in minor units (cents), rounded half up."""
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def from_minor(minor):
    """`minor` units (cents) as an amount."""
    return minor / 100
