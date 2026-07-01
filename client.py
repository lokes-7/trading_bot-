import time
import hmac
import hashlib
import requests
import logging

logger = logging.getLogger("BinanceClient")

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API Key and Secret must be provided.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.headers = {"X-MBX-APIKEY": self.api_key}

    def _generate_signature(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None):
        endpoint = "/fapi/v1/order"
        url = f"{self.BASE_URL}{endpoint}"
        
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": str(quantity),
            "timestamp": int(time.time() * 1000),
            "recvWindow": 5000
        }
        
        if order_type.upper() == "LIMIT":
            if not price:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = str(price)
            params["timeInForce"] = "GTC"

        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        signature = self._generate_signature(query_string)
        query_string += f"&signature={signature}"

        logger.info(f"Sending Order Request: {side} {order_type} {quantity} {symbol}")
        
        try:
            response = requests.post(url, headers=self.headers, data=query_string)
            response_json = response.json()
            
            if response.status_code == 200:
                logger.info(f"Order Executed Successfully. ID: {response_json.get('orderId')}")
                return True, response_json
            else:
                logger.error(f"Binance API Error: {response.status_code} - {response_json.get('msg')}")
                return False, response_json
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Network Error: {str(e)}")
            return False, {"error": "Network error", "details": str(e)}
