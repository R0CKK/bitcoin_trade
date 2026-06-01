#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot CLI

Usage:
    python -m cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python -m cli  (interactive mode)
"""

import argparse
import sys
from typing import Optional

from bot.client import BinanceClient, BinanceAPIError
from bot.orders import OrderManager
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)
from bot.logging_config import get_logger

logger = get_logger("cli")


def interactive_mode() -> int:
    """Run CLI in interactive mode with prompts."""
    print("\n=== Binance Futures Testnet Trading Bot ===\n")
    
    print("Order Types:")
    print("1. Market Order")
    print("2. Limit Order")
    print("3. Stop-Limit Order")
    
    choice = input("\nChoose order type (1-3): ").strip()
    
    order_type_map = {"1": "MARKET", "2": "LIMIT", "3": "STOP_LIMIT"}
    if choice not in order_type_map:
        print("Error: Invalid choice")
        return 1
    
    order_type = order_type_map[choice]
    
    symbol = input("Symbol (e.g., BTCUSDT): ").strip()
    side = input("Side (BUY/SELL): ").strip()
    quantity = input("Quantity (e.g., 0.001): ").strip()
    
    price: Optional[str] = None
    stop_price: Optional[str] = None
    
    if order_type in ("LIMIT", "STOP_LIMIT"):
        price = input("Price: ").strip()
    
    if order_type == "STOP_LIMIT":
        stop_price = input("Stop Price: ").strip()
    
    print("\n--- Order Summary ---")
    print(f"Type: {order_type}")
    print(f"Symbol: {symbol}")
    print(f"Side: {side}")
    print(f"Quantity: {quantity}")
    if price:
        print(f"Price: {price}")
    if stop_price:
        print(f"Stop Price: {stop_price}")
    
    confirm = input("\nPlace order? (y/n): ").strip().lower()
    if confirm != "y":
        print("Order cancelled")
        return 0
    
    try:
        client = BinanceClient()
        order_manager = OrderManager(client)
        
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        qty = validate_quantity(quantity)
        price_val, _ = validate_price(price, order_type)
        stop_val, _ = validate_stop_price(stop_price, order_type)
        
        print("\nPlacing order...")
        
        if order_type == "MARKET":
            response = order_manager.place_market_order(symbol, side, qty)
        elif order_type == "LIMIT":
            response = order_manager.place_limit_order(symbol, side, qty, price_val)
        else:
            response = order_manager.place_stop_limit_order(
                symbol, side, qty, price_val, stop_val
            )
        
        print("\n=== Order Placed Successfully ===\n")
        print(order_manager.format_order_response(response))
        return 0
    
    except ValueError as e:
        print(f"\nValidation Error: {e}")
        logger.error(f"Validation error: {e}")
        return 1
    except BinanceAPIError as e:
        print(f"\nAPI Error: {e.message}")
        logger.error(f"API error: {e}")
        return 1
    except Exception as e:
        print(f"\nUnexpected Error: {e}")
        logger.exception("Unexpected error")
        return 1


def args_mode(args: argparse.Namespace) -> int:
    """Run CLI with command-line arguments."""
    try:
        client = BinanceClient()
        order_manager = OrderManager(client)
        
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        qty = validate_quantity(args.quantity)
        price_val, _ = validate_price(args.price, order_type)
        stop_val, _ = validate_stop_price(args.stop_price, order_type)
        
        print("=== Order Request Summary ===")
        print(f"Type: {order_type}")
        print(f"Symbol: {symbol}")
        print(f"Side: {side}")
        print(f"Quantity: {qty}")
        if price_val:
            print(f"Price: {price_val}")
        if stop_val:
            print(f"Stop Price: {stop_val}")
        print()
        
        if order_type == "MARKET":
            response = order_manager.place_market_order(symbol, side, qty)
        elif order_type == "LIMIT":
            response = order_manager.place_limit_order(symbol, side, qty, price_val)
        else:
            response = order_manager.place_stop_limit_order(
                symbol, side, qty, price_val, stop_val
            )
        
        print("=== Order Response ===")
        print(order_manager.format_order_response(response))
        
        # Check status for regular orders or algoStatus for algo orders
        status = response.get("status", response.get("algoStatus", ""))
        if status in ("NEW", "FILLED", "PARTIALLY_FILLED"):
            print("\nSuccess: Order placed successfully")
            return 0
        else:
            print(f"\nWarning: Order status is {status}")
            return 0
    
    except ValueError as e:
        print(f"Validation Error: {e}")
        logger.error(f"Validation error: {e}")
        return 1
    except BinanceAPIError as e:
        print(f"API Error: {e.message}")
        logger.error(f"API error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected Error: {e}")
        logger.exception("Unexpected error")
        return 1


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python -m cli --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2000
  python -m cli --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 70000 --stop-price 70500
  python -m cli  (interactive mode)
        """
    )
    
    parser.add_argument(
        "--symbol",
        type=str,
        help="Trading pair symbol (e.g., BTCUSDT)"
    )
    parser.add_argument(
        "--side",
        type=str,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side (BUY or SELL)"
    )
    parser.add_argument(
        "--type",
        type=str,
        dest="order_type",
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type (MARKET, LIMIT, or STOP_LIMIT)"
    )
    parser.add_argument(
        "--quantity",
        type=str,
        help="Order quantity"
    )
    parser.add_argument(
        "--price",
        type=str,
        default=None,
        help="Limit price (required for LIMIT and STOP_LIMIT orders)"
    )
    parser.add_argument(
        "--stop-price",
        type=str,
        default=None,
        help="Stop price (required for STOP_LIMIT orders)"
    )
    
    args = parser.parse_args()
    
    has_args = any([args.symbol, args.side, args.order_type, args.quantity])
    
    if has_args:
        missing = []
        if not args.symbol:
            missing.append("--symbol")
        if not args.side:
            missing.append("--side")
        if not args.order_type:
            missing.append("--type")
        if not args.quantity:
            missing.append("--quantity")
        
        if missing:
            print(f"Error: Missing required arguments: {', '.join(missing)}")
            print("Use -h for help, or run without arguments for interactive mode")
            return 1
        
        order_type_upper = args.order_type.upper()
        if order_type_upper in ("LIMIT", "STOP_LIMIT") and not args.price:
            print(f"Error: --price is required for {order_type_upper} orders")
            return 1
        
        if order_type_upper == "STOP_LIMIT" and not args.stop_price:
            print("Error: --stop-price is required for STOP_LIMIT orders")
            return 1
        
        return args_mode(args)
    else:
        return interactive_mode()


if __name__ == "__main__":
    sys.exit(main())