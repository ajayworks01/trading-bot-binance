"""
Thin wrapper around the Binance Futures Testnet API.

Isolating all network/SDK calls here means the CLI layer never touches
python-binance directly - it only talks to BasicBot. That makes it easy to
swap the underlying implementation (e.g. python-binance -> raw REST) later
without touching cli.py.
"""

import logging
from typing import Any, Dict, Optional

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException

from bot.validators import OrderRequest

FUTURES_TESTNET_BASE_URL = "https://demo-fapi.binance.com"

logger = logging.getLogger("trading_bot")


class OrderExecutionError(Exception):
    """Raised when the exchange rejects an order or a network error occurs."""


class BasicBot:
    """
    A minimal Binance USDT-M Futures trading bot for the Testnet environment.

    Wraps python-binance's Client, pointing it at the Futures Testnet base URL,
    and exposes a single place_order() method used by the CLI.
    """

    def __init__(self, api_key: str, api_secret: str, testnet: bool = True) -> None:
        # Binance rebranded Futures Testnet to "Demo Trading" in 2026, with a
        # new base host (demo-fapi.binance.com). python-binance's `demo=True`
        # flag points futures endpoints at that host correctly.
        self.client = Client(api_key, api_secret, demo=testnet)
        logger.debug("BasicBot initialized (demo/testnet=%s)", testnet)

    def place_order(self, order: OrderRequest) -> Dict[str, Any]:
        """
        Submit a MARKET or LIMIT order to Binance Futures.

        Args:
            order: A validated OrderRequest.

        Returns:
            The raw order response dict from Binance.

        Raises:
            OrderExecutionError: on API rejection or network failure.
        """
        params: Dict[str, Any] = {
            "symbol": order.symbol,
            "side": order.side,
            "type": order.order_type,
            "quantity": order.quantity,
        }
        if order.order_type == "LIMIT":
            params["price"] = order.price
            params["timeInForce"] = "GTC"  # Good-Til-Cancelled, standard default

        logger.info("Submitting order request: %s", params)

        try:
            response = self.client.futures_create_order(**params)
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API rejected the order: %s", exc)
            raise OrderExecutionError(f"Order rejected by Binance: {exc}") from exc
        except Exception as exc:  # network errors, timeouts, DNS issues, etc.
            logger.error("Network/unexpected error while placing order: %s", exc)
            raise OrderExecutionError(f"Failed to reach Binance: {exc}") from exc

        logger.info("Order response received: %s", response)
        return response

    def get_symbol_price(self, symbol: str) -> Optional[float]:
        """Best-effort helper to fetch the current mark price for a symbol."""
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            return float(ticker["price"])
        except Exception as exc:
            logger.warning("Could not fetch price for %s: %s", symbol, exc)
            return None
