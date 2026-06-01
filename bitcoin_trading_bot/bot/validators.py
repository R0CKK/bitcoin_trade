import re
from typing import Tuple


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize a trading symbol.
    
    Expected format: BASE + QUOTE (e.g., BTCUSDT)
    Returns uppercase symbol.
    """
    if not symbol:
        raise ValueError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    if not re.match(r"^[A-Z]+USDT$", symbol):
        raise ValueError(
            f"Invalid symbol format: '{symbol}'. Expected format like 'BTCUSDT'"
        )
    
    if len(symbol) < 6:
        raise ValueError(f"Symbol '{symbol}' is too short")
    
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.
    
    Valid values: BUY, SELL
    """
    if not side:
        raise ValueError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in ("BUY", "SELL"):
        raise ValueError(f"Invalid side: '{side}'. Must be 'BUY' or 'SELL'")
    
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.
    
    Valid values: MARKET, LIMIT, STOP_LIMIT
    """
    if not order_type:
        raise ValueError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    if order_type not in ("MARKET", "LIMIT", "STOP_LIMIT"):
        raise ValueError(
            f"Invalid order type: '{order_type}'. "
            "Must be 'MARKET', 'LIMIT', or 'STOP_LIMIT'"
        )
    
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate and parse quantity.
    
    Must be a positive number.
    """
    if not quantity:
        raise ValueError("Quantity cannot be empty")
    
    try:
        qty = float(quantity)
    except ValueError:
        raise ValueError(f"Invalid quantity: '{quantity}'. Must be a number")
    
    if qty <= 0:
        raise ValueError(f"Quantity must be positive, got {qty}")
    
    return qty


def validate_price(price: str, order_type: str) -> Tuple[float, bool]:
    """
    Validate and parse price.
    
    Required for LIMIT and STOP_LIMIT orders.
    Returns (price_value, is_required)
    """
    is_required = order_type in ("LIMIT", "STOP_LIMIT")
    
    if not price:
        if is_required:
            raise ValueError(f"Price is required for {order_type} orders")
        return 0.0, False
    
    try:
        price_val = float(price)
    except ValueError:
        raise ValueError(f"Invalid price: '{price}'. Must be a number")
    
    if price_val <= 0:
        raise ValueError(f"Price must be positive, got {price_val}")
    
    return price_val, True


def validate_stop_price(stop_price: str, order_type: str) -> Tuple[float, bool]:
    """
    Validate and parse stop price.
    
    Required for STOP_LIMIT orders.
    Returns (stop_price_value, is_required)
    """
    is_required = order_type == "STOP_LIMIT"
    
    if not stop_price:
        if is_required:
            raise ValueError(f"Stop price is required for {order_type} orders")
        return 0.0, False
    
    try:
        stop_val = float(stop_price)
    except ValueError:
        raise ValueError(f"Invalid stop price: '{stop_price}'. Must be a number")
    
    if stop_val <= 0:
        raise ValueError(f"Stop price must be positive, got {stop_val}")
    
    return stop_val, True