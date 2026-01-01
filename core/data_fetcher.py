from .logger import logger_info, logger_error
import ccxt
import pandas as pd


# Initialize exchange
def _get_exchange(name="kucoin"):
    """
    Return an initialized ccxt exchange instance.
    """
    try:
        exchange_class = getattr(ccxt, name)
        exchange = exchange_class({"enableRateLimit": True})
        return exchange
    except Exception as e:
        logger_error(f"Exchange init failed: {e}")
        raise


def get_top_symbols(limit, base_quote="USDT", exchange_name="kucoin"):
    """
    Fetch top `limit` symbols from exchange against given base quote.
    Example output: ["BTC/USDT", "ETH/USDT", "BNB/USDT", ...]
    """
    exchange = _get_exchange(exchange_name)

    try:
        markets = exchange.load_markets()
        # filter only pairs with the given base_quote
        symbols = [
            s for s in markets.keys()
            if s.endswith("/" + base_quote)
        ]
        # pick top N (by default sorted as exchange provides)
        top = symbols[:limit]
        logger_info(f"Fetched {len(top)} symbols for {base_quote}.")
        return top
    except Exception as e:
        logger_error(f"Error fetching top symbols: {e}")
        return []


def get_candles(symbol, timeframe, limit, exchange_name="binance"):
    """
    Fetch OHLCV candles for a symbol and timeframe.
    Returns a list of [timestamp, open, high, low, close, volume].
    """
    exchange = _get_exchange(exchange_name)

    candle_limits = limit.get(timeframe, 200)  # fallback = 200 if not found

    try:
        candles = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=candle_limits)
        columns = ["timestamp", "open", "high", "low", "close", "volume"]
        df = pd.DataFrame(candles, columns=columns)
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
        return df
    except Exception as e:
        logger_error(f"Error fetching candles for {symbol} ({timeframe}): {e}")
        return pd.DataFrame()
