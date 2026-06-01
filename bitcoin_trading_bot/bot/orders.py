from typing import Any, Dict, Optional

from .client import BinanceClient
from .logging_config import get_logger

logger = get_logger("bot.orders")


class OrderManager:
    """
    High-level order management interface.
    
    Provides methods for placing different order types.
    """
    
    def __init__(self, client: BinanceClient):
        self.client = client
        logger.info("OrderManager initialized")
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float
    ) -> Dict[str, Any]:
        """
        Place a MARKET order.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
        
        Returns:
            Order response from API
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": quantity
        }
        
        logger.info(f"Market order request: {symbol} {side} {quantity}")
        return self.client.place_order(params)
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place a LIMIT order.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price
            time_in_force: GTC, IOC, or FOK (default: GTC)
        
        Returns:
            Order response from API
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": time_in_force
        }
        
        logger.info(f"Limit order request: {symbol} {side} {quantity} @ {price}")
        return self.client.place_order(params)
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = "GTC",
        working_type: str = "CONTRACT_PRICE"
    ) -> Dict[str, Any]:
        """
        Place a STOP_LIMIT order using the Algo Order API.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price after stop is triggered
            stop_price: Trigger price (triggerPrice in API)
            time_in_force: GTC, IOC, or FOK (default: GTC)
            working_type: CONTRACT_PRICE or MARK_PRICE (default: CONTRACT_PRICE)
        
        Returns:
            Order response from API
        """
        params = {
            "algoType": "CONDITIONAL",
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "quantity": quantity,
            "price": price,
            "triggerPrice": stop_price,
            "timeInForce": time_in_force,
            "workingType": working_type
        }
        
        logger.info(
            f"Stop-Limit order request: {symbol} {side} {quantity} "
            f"@ {price} (trigger: {stop_price})"
        )
        return self.client.place_algo_order(params)
    
    def format_order_response(self, response: Dict[str, Any]) -> str:
        """
        Format order response for display.
        
        Returns a human-readable string with key order details.
        """
        # Check if this is an algo order response
        if 'algoId' in response:
            lines = [
                f"Algo ID: {response.get('algoId', 'N/A')}",
                f"Client Algo ID: {response.get('clientAlgoId', 'N/A')}",
                f"Algo Type: {response.get('algoType', 'N/A')}",
                f"Order Type: {response.get('orderType', response.get('type', 'N/A'))}",
                f"Status: {response.get('algoStatus', response.get('status', 'N/A'))}",
                f"Symbol: {response.get('symbol', 'N/A')}",
                f"Side: {response.get('side', 'N/A')}",
                f"Quantity: {response.get('quantity', 'N/A')}",
                f"Price: {response.get('price', 'N/A')}",
                f"Trigger Price: {response.get('triggerPrice', response.get('stopPrice', 'N/A'))}",
                f"Working Type: {response.get('workingType', 'N/A')}",
                f"Time in Force: {response.get('timeInForce', 'N/A')}",
            ]
            if response.get('reduceOnly') is not None:
                lines.append(f"Reduce Only: {response.get('reduceOnly')}")
            if response.get('closePosition') is not None:
                lines.append(f"Close Position: {response.get('closePosition')}")
        else:
            lines = [
                f"Order ID: {response.get('orderId', 'N/A')}",
                f"Status: {response.get('status', 'N/A')}",
                f"Symbol: {response.get('symbol', 'N/A')}",
                f"Side: {response.get('side', 'N/A')}",
                f"Type: {response.get('type', 'N/A')}",
                f"Quantity: {response.get('origQty', response.get('quantity', 'N/A'))}",
                f"Executed Qty: {response.get('executedQty', 'N/A')}",
                f"Avg Price: {response.get('avgPrice', response.get('price', 'N/A'))}",
                f"Price: {response.get('price', 'N/A')}",
            ]
            
            if response.get('stopPrice'):
                lines.append(f"Stop Price: {response.get('stopPrice')}")
        
        return "\n".join(lines)