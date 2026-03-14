"""
Binance Futures Testnet — Trading Bot CLI
Usage: python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient
from bot.validators import validate_order_params, ValidationError
from bot import orders

# ──────────────────────────────────────────────
# Pretty-print helpers
# ──────────────────────────────────────────────

DIVIDER = "=" * 52


def print_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print(f"\n{DIVIDER}")
    print("           ORDER REQUEST SUMMARY")
    print(DIVIDER)
    print(f"  Symbol      : {symbol}")
    print(f"  Side        : {side}")
    print(f"  Type        : {order_type}")
    print(f"  Quantity    : {quantity}")
    if price is not None:
        print(f"  Price       : {price}")
    if stop_price is not None:
        print(f"  Stop Price  : {stop_price}")
    print(DIVIDER)


def print_response(response: dict):
    print(f"\n{DIVIDER}")
    print("           ORDER RESPONSE")
    print(DIVIDER)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Client OID   : {response.get('clientOrderId', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Symbol       : {response.get('symbol', 'N/A')}")
    print(f"  Side         : {response.get('side', 'N/A')}")
    print(f"  Type         : {response.get('type', 'N/A')}")
    print(f"  Orig Qty     : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    # avgPrice is present on filled orders; fall back to price for limit/stop
    avg = response.get("avgPrice") or response.get("price") or "N/A"
    print(f"  Avg Price    : {avg}")
    if response.get("stopPrice"):
        print(f"  Stop Price   : {response.get('stopPrice')}")
    print(DIVIDER)


# ──────────────────────────────────────────────
# CLI argument parsing
# ──────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit order
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200

  # Stop-Limit order (triggers at 85000, fills at 85100)
  python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.01 \\
    --price 85100 --stop-price 85000

Credentials:
  Set BINANCE_API_KEY and BINANCE_API_SECRET in a .env file (see README).
        """,
    )
    parser.add_argument(
        "--symbol", required=True,
        help="Trading pair, e.g. BTCUSDT, ETHUSDT",
    )
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL"],
        metavar="BUY|SELL",
        help="Order direction",
    )
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "STOP"],
        metavar="MARKET|LIMIT|STOP",
        help="Order type",
    )
    parser.add_argument(
        "--quantity", required=True, type=float,
        help="Order quantity (in base asset, e.g. 0.01 BTC)",
    )
    parser.add_argument(
        "--price", type=float, default=None,
        help="Limit price — required for LIMIT and STOP order types",
    )
    parser.add_argument(
        "--stop-price", type=float, default=None, dest="stop_price",
        help="Trigger price — required for STOP orders",
    )
    return parser


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

def main():
    load_dotenv()
    logger = setup_logging()

    parser = build_parser()
    args = parser.parse_args()

    # ── Credentials ──────────────────────────
    api_key = os.getenv("API_KEY", "").strip()
    api_secret = os.getenv("API_SECRET", "").strip()
    if not api_key or not api_secret:
        print(
            "\n  Missing credentials.\n"
            "    Create a .env file with:\n"
            "      BINANCE_API_KEY=your_key\n"
            "      BINANCE_API_SECRET=your_secret\n"
        )
        logger.error("API credentials not found in environment.")
        sys.exit(1)

    # ── Validate inputs ───────────────────────
    try:
        params = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        print(f"\n  Validation error: {exc}\n")
        logger.error(f"Validation failed: {exc}")
        sys.exit(1)

    # ── Print request summary ─────────────────
    print_summary(
        params["symbol"], params["side"], params["order_type"],
        params["quantity"], params["price"], params["stop_price"],
    )

    # ── Build client ──────────────────────────
    try:
        client = BinanceFuturesClient(api_key, api_secret)
    except Exception as exc:
        print(f"\n  Failed to initialise Binance client: {exc}\n")
        logger.error(f"Client initialisation failed: {exc}")
        sys.exit(1)

    # ── Place order ───────────────────────────
    try:
        if params["order_type"] == "MARKET":
            response = orders.place_market_order(
                client, params["symbol"], params["side"], params["quantity"]
            )
        elif params["order_type"] == "LIMIT":
            response = orders.place_limit_order(
                client, params["symbol"], params["side"],
                params["quantity"], params["price"]
            )
        elif params["order_type"] == "STOP":
            response = orders.place_stop_limit_order(
                client, params["symbol"], params["side"],
                params["quantity"], params["price"], params["stop_price"]
            )

        print_response(response)
        print(f"\n  Order placed successfully!\n")
        logger.info("Order placed successfully.")
    except ValueError as e:
        print(f"\n  Validation Error: {e}")
        logger.error(f"Validation error: {e}")
        sys.exit(1)
    except Exception as exc:
        print(f"\n  Order failed: {exc}\n")
        logger.error(f"Order placement failed: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
