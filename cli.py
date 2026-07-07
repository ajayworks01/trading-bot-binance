"""
CLI entry point for the Simplified Trading Bot (Binance Futures Testnet).

Example usage:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 45000

API credentials are read from environment variables (see README.md):
    BINANCE_API_KEY
    BINANCE_API_SECRET
"""

import argparse
import os
import sys

from bot.client import BasicBot
from bot.logging_config import setup_logging
from bot.orders import execute_order
from bot.validators import ValidationError, validate_order


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument(
        "--symbol", required=True, help="Trading pair, e.g. BTCUSDT"
    )
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side"
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument(
        "--price", required=False, default=None, help="Limit price (required for LIMIT orders)"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Console log verbosity (default: INFO)",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    logger = setup_logging(args.log_level)

    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        print(
            "ERROR: BINANCE_API_KEY and BINANCE_API_SECRET environment variables "
            "must be set. See README.md for setup instructions."
        )
        return 1

    try:
        order = validate_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"INVALID INPUT: {exc}")
        return 1

    bot = BasicBot(api_key=api_key, api_secret=api_secret, testnet=True)

    success = execute_order(bot, order)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
