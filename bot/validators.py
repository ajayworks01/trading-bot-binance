"""
Input validation for order parameters.

Keeping validation separate from the CLI and API layers means the same
rules can be reused (e.g. in tests, or a future GUI) without duplicating
argparse-specific code.
"""

import re
from dataclasses import dataclass
from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


class ValidationError(Exception):
    """Raised when user-supplied order parameters fail validation."""


@dataclass
class OrderRequest:
    """A validated, ready-to-send order request."""

    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None


def validate_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> OrderRequest:
    """
    Validate raw CLI input and return a clean OrderRequest.

    Raises:
        ValidationError: if any field is missing, malformed, or inconsistent.
    """
    symbol = (symbol or "").strip().upper()
    side = (side or "").strip().upper()
    order_type = (order_type or "").strip().upper()

    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected an uppercase alphanumeric "
            f"trading pair, e.g. BTCUSDT."
        )

    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )

    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a number, got '{quantity}'.")

    if quantity <= 0:
        raise ValidationError(f"Quantity must be positive, got {quantity}.")

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price must be a number, got '{price}'.")
        if price <= 0:
            raise ValidationError(f"Price must be positive, got {price}.")
    else:
        # MARKET orders ignore price even if one was supplied
        price = None

    return OrderRequest(
        symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price
    )
