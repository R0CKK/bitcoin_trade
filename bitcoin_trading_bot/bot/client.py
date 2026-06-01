import hashlib
import hmac
import time
from typing import Any, Dict, Optional

import httpx
from dotenv import load_dotenv

from .logging_config import get_logger

logger = get_logger("bot.client")

BASE_URL = "https://demo-fapi.binance.com"
TIMEOUT = 10


class BinanceAPIError(Exception):
    """Custom exception for Binance API errors."""
    
    def __init__(self, status_code: int, message: str, code: Optional[int] = None):
        self.status_code = status_code
        self.message = message
        self.code = code
        super().__init__(f"Binance API Error {status_code}: {message}")


class BinanceClient:
    """
    Binance Futures Testnet client wrapper.
    
    Handles API key authentication, request signing, and error handling.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None
    ):
        load_dotenv()
        
        import os
        self.api_key = api_key or os.getenv("BINANCE_TESTNET_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_TESTNET_API_SECRET")
        
        if not self.api_key:
            raise ValueError(
                "API key not found. Set BINANCE_TESTNET_API_KEY in .env or environment"
            )
        if not self.api_secret:
            raise ValueError(
                "API secret not found. Set BINANCE_TESTNET_API_SECRET in .env or environment"
            )
        
        self.session = httpx.Client(
            base_url=BASE_URL,
            timeout=TIMEOUT,
            headers={"X-MBX-APIKEY": self.api_key}
        )
        
        logger.info("BinanceClient initialized")
    
    def _generate_signature(self, query_string: str) -> str:
        """Generate HMAC-SHA256 signature."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
    
    def _get_timestamp(self) -> int:
        """Get current timestamp in milliseconds."""
        return int(time.time() * 1000)
    
    def _sign_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Add timestamp and signature to request params."""
        params["timestamp"] = self._get_timestamp()
        
        def format_value(v: Any) -> str:
            if isinstance(v, float):
                formatted = f"{v:.8f}".rstrip('0').rstrip('.')
                if formatted.endswith('.'):
                    formatted = formatted[:-1]
                return formatted
            return str(v)
        
        query_string = "&".join(f"{k}={format_value(v)}" for k, v in sorted(params.items()))
        params["signature"] = self._generate_signature(query_string)
        return params
    
    def _handle_response(self, response: httpx.Response) -> Dict[str, Any]:
        """Handle HTTP response and raise appropriate errors."""
        try:
            data = response.json()
        except httpx.JSONDecodeError:
            data = {"text": response.text}
        
        if response.status_code >= 400:
            code = data.get("code")
            msg = data.get("msg", data.get("text", "Unknown error"))
            logger.error(f"API Error: {response.status_code} - {msg}")
            raise BinanceAPIError(response.status_code, msg, code)
        
        return data
    
    def get_server_time(self) -> int:
        """Get server time in milliseconds."""
        try:
            response = self.session.get("/fapi/v1/time")
            data = self._handle_response(response)
            return data.get("serverTime", self._get_timestamp())
        except httpx.TimeoutException as e:
            logger.error(f"Timeout getting server time: {e}")
            raise BinanceAPIError(0, "Network timeout") from e
        except httpx.RequestError as e:
            logger.error(f"Request error getting server time: {e}")
            raise BinanceAPIError(0, f"Network error: {str(e)}") from e
    
    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """Get exchange info, optionally filtered by symbol."""
        try:
            params = {}
            if symbol:
                params["symbol"] = symbol
            response = self.session.get("/fapi/v1/exchangeInfo", params=params)
            return self._handle_response(response)
        except httpx.TimeoutException as e:
            logger.error(f"Timeout getting exchange info: {e}")
            raise BinanceAPIError(0, "Network timeout") from e
        except httpx.RequestError as e:
            logger.error(f"Request error getting exchange info: {e}")
            raise BinanceAPIError(0, f"Network error: {str(e)}") from e
    
    def place_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Place a new order.
        
        Args:
            params: Order parameters (symbol, side, type, quantity, etc.)
        
        Returns:
            Order response from Binance API
        """
        params = self._sign_request(params)
        
        logger.info(f"Placing order: {params}")
        
        def format_value(v: Any) -> str:
            if isinstance(v, float):
                formatted = f"{v:.8f}".rstrip('0').rstrip('.')
                if formatted.endswith('.'):
                    formatted = formatted[:-1]
                return formatted
            return str(v)
        
        formatted_params = {k: format_value(v) for k, v in params.items()}
        
        query_string = "&".join(f"{k}={v}" for k, v in sorted(formatted_params.items()))
        url = f"{BASE_URL}/fapi/v1/order?{query_string}"
        
        try:
            response = self.session.post(
                url,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            data = self._handle_response(response)
            logger.info(f"Order placed successfully: orderId={data.get('orderId')}")
            return data
        except httpx.TimeoutException as e:
            logger.error(f"Timeout placing order: {e}")
            raise BinanceAPIError(0, "Network timeout") from e
        except httpx.RequestError as e:
            logger.error(f"Request error placing order: {e}")
            raise BinanceAPIError(0, f"Network error: {str(e)}") from e
        except BinanceAPIError as e:
            if "Algo Order API" in e.message or "algoOrder" in e.message.lower():
                logger.warning(f"STOP orders need algo endpoint: {e.message}")
            raise
    
    def place_algo_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Place an algo (conditional) order for TP/SL and trailing stops.
        
        Args:
            params: Order parameters including algoType, type, symbol, side, etc.
        
        Returns:
            Order response from Binance API
        """
        params = self._sign_request(params)
        
        logger.info(f"Placing algo order: {params}")
        
        def format_value(v: Any) -> str:
            if isinstance(v, float):
                formatted = f"{v:.8f}".rstrip('0').rstrip('.')
                if formatted.endswith('.'):
                    formatted = formatted[:-1]
                return formatted
            return str(v)
        
        formatted_params = {k: format_value(v) for k, v in params.items()}
        
        query_string = "&".join(f"{k}={v}" for k, v in sorted(formatted_params.items()))
        url = f"{BASE_URL}/fapi/v1/algoOrder?{query_string}"
        
        try:
            response = self.session.post(
                url,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            data = self._handle_response(response)
            logger.info(f"Algo order placed successfully: algoId={data.get('algoId')}")
            return data
        except httpx.TimeoutException as e:
            logger.error(f"Timeout placing algo order: {e}")
            raise BinanceAPIError(0, "Network timeout") from e
        except httpx.RequestError as e:
            logger.error(f"Request error placing algo order: {e}")
            raise BinanceAPIError(0, f"Network error: {str(e)}") from e
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an existing order."""
        params = {"symbol": symbol, "orderId": order_id}
        params = self._sign_request(params)
        
        logger.info(f"Cancelling order: {symbol} #{order_id}")
        
        try:
            response = self.session.delete("/fapi/v1/order", params=params)
            return self._handle_response(response)
        except httpx.TimeoutException as e:
            logger.error(f"Timeout cancelling order: {e}")
            raise BinanceAPIError(0, "Network timeout") from e
        except httpx.RequestError as e:
            logger.error(f"Request error cancelling order: {e}")
            raise BinanceAPIError(0, f"Network error: {str(e)}") from e
    
    def get_open_orders(
        self,
        symbol: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get open orders, optionally filtered by symbol."""
        params = {}
        if symbol:
            params["symbol"] = symbol
        params = self._sign_request(params)
        
        try:
            response = self.session.get("/fapi/v2/openOrders", params=params)
            return self._handle_response(response)
        except httpx.TimeoutException as e:
            logger.error(f"Timeout getting open orders: {e}")
            raise BinanceAPIError(0, "Network timeout") from e
        except httpx.RequestError as e:
            logger.error(f"Request error getting open orders: {e}")
            raise BinanceAPIError(0, f"Network error: {str(e)}") from e
    
    def close(self):
        """Close the HTTP session."""
        self.session.close()
        logger.info("BinanceClient session closed")