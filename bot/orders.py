import logging
from .client import BinanceFuturesClient

logger = logging.getLogger("trading_bot.orders")


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict:
    """Place a MARKET order — executes immediately at the best available price."""
    logger.info(f"MARKET order | {side} {quantity} {symbol}")
    return client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict:
    """Place a LIMIT order — executes only when the market reaches the given price."""
    logger.info(f"LIMIT order | {side} {quantity} {symbol} @ {price}")
    return client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",   # Good Till Cancelled
    )


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict:
    """
    Place a STOP-LIMIT order.
    """
    logger.info(
        f"STOP-LIMIT order | {side} {quantity} {symbol} "
        f"| trigger @ {stop_price} | limit @ {price}"
    )
    return client.place_order(
        symbol=symbol,
        side=side,
        type="STOP",
        quantity=quantity,
        price=price,
        stopPrice=stop_price,
        timeInForce="GTC",
    )
