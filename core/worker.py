from .data_fetcher import get_candles
from .notifier import send_message
from .logger import logger_info, logger_error
import yaml
import os
import pandas as pd
import datetime
import time

from .detectors.double_top import detect_double_top
from .detectors.double_Bottom import detect_double_Bottom
from .detectors.range_breakout import detect_range_breakout
from .detectors.qm_pattern import detect_qm


config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
config_path = os.path.abspath(config_path)
def load_config(path=config_path):
    """Load configuration from config.yaml"""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def run_worker(symbols, timeframe, config):
    """
    Main worker loop for one timeframe.
    - For each symbol: fetch candles
    - Run detectors on candles
    - Send alerts if any condition is met
    """
    try:
        # Load configuration
        config = load_config()
        logger_info("Config loaded for worker.py")
        # Read config
        exchange_name = config["exchange"]["name"]
        candle_limit = config["exchange"]["candle_limit_per_timeframe"]

        # Step 1: Iterate over symbols
        for symbol in symbols:
            candles = get_candles(symbol, timeframe=timeframe, limit=candle_limit, exchange_name=exchange_name)
            if candles.empty:
                continue
            logger_info(f"The candlesticks were taken for the {timeframe} timeframe.")
            
            # Step 2: Run detectors
            alerts = []

            # patterns = [
            #     ("Double Top", detect_double_top),
            #     ("Double Bottom", detect_double_Bottom),
            #     ("range breakout", detect_range_breakout),
            #     ("QM", detect_qm)
            # ]

            patterns = [
                ("range breakout with the increase in trading volume", detect_range_breakout)
            ]

            candles['timestamp'] = pd.to_datetime(candles['timestamp'])
            candles['timestamp'] = candles['timestamp'].astype('int64') // 10**6

            for name, detector in patterns:
                result = detector(candles, timeframe)
                if result:
                    tss = result
                    for ts in tss:
                        dt = datetime.datetime.utcfromtimestamp(int(ts) / 1000)
                        alert = f"[{timeframe}] {name} detected on {symbol}\nPattern formed at: {dt} UTC"
                        # Step 3: Notify if any alerts
                        send_message(alert)
                        time.sleep(60)

        logger_info(f"Worker finished for timeframe={timeframe}")

    except Exception as e:
        logger_error(f"Worker failed for {timeframe}: {e}")
