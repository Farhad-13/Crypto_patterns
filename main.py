from core.data_fetcher import get_top_symbols
from core.worker import run_worker
from core.logger import logger_info, logger_error
from core.notifier import send_message
import yaml
import time
from datetime import datetime, timedelta
from multiprocessing import Process

def load_config(path="config.yaml"):
    """Load configuration from config.yaml"""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def worker_loop(tf, minutes, symbols, config):
    """Each timeframe runs its own loop in a separate process"""
    # Calculate next run time aligned to the timeframe
    now = datetime.now()
    # For hourly timeframes, align to the hour
    if tf == "1h":
        next_run = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    elif tf == "2h":
        # Align to even hours (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22)
        hour = (now.hour // 2) * 2
        next_run = now.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(hours=2)
    elif tf == "4h":
        # Align to 4-hour intervals (0, 4, 8, 12, 16, 20)
        hour = (now.hour // 4) * 4
        next_run = now.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(hours=4)
    else:
        # Fallback to simple minutes-based scheduling
        next_run = now + timedelta(minutes=minutes)
    
    logger_info(f"Worker {tf} will start at: {next_run}")
    
    while True:
        now = datetime.now()
        if now >= next_run:
            logger_info(f"Starting worker for timeframe {tf}")
            try:
                run_worker(symbols, tf, config)
            except Exception as e:
                logger_error(f"Error in worker {tf}: {e}")
            
            # Calculate next run time
            if tf == "1h":
                next_run = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
            elif tf == "2h":
                hour = (now.hour // 2) * 2
                next_run = now.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(hours=2)
            elif tf == "4h":
                hour = (now.hour // 4) * 4
                next_run = now.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(hours=4)
            else:
                next_run = now + timedelta(minutes=minutes)
            
            logger_info(f"Next run for {tf} scheduled at: {next_run}")
        
        # Sleep for 1 minute to reduce CPU usage while still being responsive
        time.sleep(60)

def main():
    send_message("bot has started")

    # 1. Load configuration
    config = load_config()
    logger_info("Config loaded for main.py")

    # 2. Get the list of top symbols
    symbols = get_top_symbols(config["exchange"]["top_symbols_limit"], config["exchange"]["base_quote"])
    logger_info(f"Fetched top {len(symbols)} symbols.")

    # 3. Start a separate process for each timeframe
    Waiting_time_for_each_time_frame = config["Waiting_time_for_each_time_frame"]
    processes = []
    for tf, minutes in Waiting_time_for_each_time_frame.items():
        p = Process(target=worker_loop, args=(tf, minutes, symbols, config))
        p.start()
        processes.append(p)

    # 4. Keep main alive
    while True:
        time.sleep(60)  # Main process stays alive to keep child processes running


if __name__ == "__main__":
    main()
