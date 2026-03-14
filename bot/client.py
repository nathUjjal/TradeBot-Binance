import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
import time

logger = logging.getLogger("trading_bot.client")

FUTURES_TESTNET_URL = "https://testnet.binancefuture.com/fapi"


class BinanceFuturesClient:
    """Thin wrapper around python-binance Client, pointed at the Futures Testnet."""

    def __init__(self, api_key: str, api_secret: str):
        logger.info("Initializing Binance Futures Testnet client")
        self._client = Client(api_key, api_secret, testnet=True)
        self._client.timestamp_offset = self._client.get_server_time()["serverTime"] - int(time.time() * 1000)

        # Override to ensure we always hit USDT-M futures testnet
        self._client.FUTURES_URL = FUTURES_TESTNET_URL
        logger.info(f"Client initialized. Futures URL: {FUTURES_TESTNET_URL}")

    def get_price(self, symbol: str) -> float:
        """Fetch the latest market price for a symbol."""
        try:
            ticker = self._client.futures_symbol_ticker(symbol=symbol)
            price = float(ticker["price"])
            logger.info(f"Current price | {symbol} = {price}")
            return price
        except BinanceAPIException as e:
            logger.error(f"Failed to fetch price for {symbol}: {e.message}")
            raise

    def place_order(self, **params) -> dict:
        """Place a futures order and return the raw API response."""
        logger.info(f"Sending order request : {params}")
        try:
            response = self._client.futures_create_order(**params)
            logger.info(f"Order response : {response}")
            return response

        except BinanceAPIException as e:
            logger.error(
                f"Binance API error | status={e.status_code} | "
                f"code={e.code} | message={e.message}"
            )
            raise

        except BinanceRequestException as e:
            logger.error(f"Binance request error: {e.message}")
            raise

        except Exception as e:
            logger.error(f"Unexpected error during order placement: {e}", exc_info=True)
            raise