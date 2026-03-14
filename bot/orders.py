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

    # Validate limit price against live market price
    current_price = client.get_price(symbol)
    if side == "BUY" and price >= current_price:
        suggested = round(current_price * 0.95, 6)
        raise ValueError(
            f"BUY limit price ({price}) must be BELOW current price ({current_price}).\n"
            f"  Suggested: --price {suggested}"
        )
    if side == "SELL" and price <= current_price:
        suggested = round(current_price * 1.05, 6)
        raise ValueError(
            f"SELL limit price ({price}) must be ABOVE current price ({current_price}).\n"
            f"  Suggested: --price {suggested}"
        )

    logger.info(f"LIMIT order | {side} {quantity} {symbol} @ {price}")
    return client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",
    )


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict:
    """Place a STOP-LIMIT order."""

    # Validate stop price against live market price
    current_price = client.get_price(symbol)
    if side == "BUY":
        if stop_price <= current_price:
            suggested_stop  = round(current_price * 1.02, 2)
            suggested_price = round(current_price * 1.03, 2)
            raise ValueError(
                f"BUY stop price ({stop_price}) must be ABOVE current price ({current_price}).\n"
                f"  Suggested: --stop-price {suggested_stop} --price {suggested_price}"
            )
        if price <= stop_price:
            raise ValueError(
                f"BUY limit price ({price}) must be ABOVE stop price ({stop_price})."
            )

    if side == "SELL":
        if stop_price >= current_price:
            suggested_stop  = round(current_price * 0.98, 2)
            suggested_price = round(current_price * 0.97, 2)
            raise ValueError(
                f"SELL stop price ({stop_price}) must be BELOW current price ({current_price}).\n"
                f"  Suggested: --stop-price {suggested_stop} --price {suggested_price}"
            )
        if price >= stop_price:
            raise ValueError(
                f"SELL limit price ({price}) must be BELOW stop price ({stop_price})."
            )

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