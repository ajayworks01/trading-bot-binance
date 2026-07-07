"""
Order placement orchestration: ties validation + client + presentation together.

Kept separate from cli.py so the same execute_order() function could be
reused by a future GUI, test suite, or scheduled script.
"""

import logging
from typing import Any, Dict

from bot.client import BasicBot, OrderExecutionError
from bot.validators import OrderRequest

logger = logging.getLogger("trading_bot")


def print_order_summary(order: OrderRequest) -> None:
    """Print a human-readable summary of the order about to be submitted."""
    print("\n--- Order Request Summary ---")
    print(f"  Symbol   : {order.symbol}")
    print(f"  Side     : {order.side}")
    print(f"  Type     : {order.order_type}")
    print(f"  Quantity : {order.quantity}")
    if order.order_type == "LIMIT":
        print(f"  Price    : {order.price}")
    print("------------------------------\n")


def print_order_result(response: Dict[str, Any]) -> None:
    """Print the key fields of a Binance order response in a readable format."""
    print("--- Order Response ---")
    print(f"  Order ID     : {response.get('orderId')}")
    print(f"  Status       : {response.get('status')}")
    print(f"  Executed Qty : {response.get('executedQty')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"  Avg Price    : {avg_price}")
    print("-----------------------\n")


def execute_order(bot: BasicBot, order: OrderRequest) -> bool:
    """
    Validate-then-place workflow for a single order.

    Returns:
        True if the order was placed successfully, False otherwise.
    """
    print_order_summary(order)

    try:
        response = bot.place_order(order)
    except OrderExecutionError as exc:
        logger.error("Order failed: %s", exc)
        print(f"FAILED: {exc}\n")
        return False

    print_order_result(response)
    print(f"SUCCESS: {order.side} {order.order_type} order for {order.symbol} placed.\n")
    return True
