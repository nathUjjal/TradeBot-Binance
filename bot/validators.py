import logging

logger = logging.getLogger("trading_bot.validators")

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP")


class ValidationError(Exception):
    """Raised when user-supplied input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    cleaned = symbol.strip().upper()
    if not cleaned.isalpha():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must contain only letters (e.g. BTCUSDT)."
        )
    return cleaned


def validate_side(side: str) -> str:
    cleaned = side.strip().upper()
    if cleaned not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}."
        )
    return cleaned


def validate_order_type(order_type: str) -> str:
    cleaned = order_type.strip().upper()
    if cleaned not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}."
        )
    return cleaned


def validate_positive_float(value: float, label: str) -> float:
    if value is None:
        raise ValidationError(f"'{label}' is required but was not provided.")
    if not isinstance(value, (int, float)):
        raise ValidationError(f"'{label}' must be a number, got: {value!r}.")
    if value <= 0:
        raise ValidationError(f"'{label}' must be greater than 0, got {value}.")
    return float(value)


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    stop_price: float = None,
) -> dict:
    """
    Validate all order parameters.
    Returns a cleaned dict ready for order placement, or raises ValidationError.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_positive_float(quantity, "quantity")

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("--price is required for LIMIT orders.")
        price = validate_positive_float(price, "price")

    elif order_type == "STOP":
        if price is None:
            raise ValidationError(
                "--price (the limit fill price) is required for STOP-LIMIT orders."
            )
        if stop_price is None:
            raise ValidationError(
                "--stop-price (the trigger price) is required for STOP-LIMIT orders."
            )
        price = validate_positive_float(price, "price")
        stop_price = validate_positive_float(stop_price, "stop_price")

    logger.debug(
        f"Validation passed | symbol={symbol} side={side} type={order_type} "
        f"qty={quantity} price={price} stop_price={stop_price}"
    )

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }

def validate_stop_order_prices(side: str, price: float, stop_price: float, current_price: float):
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
