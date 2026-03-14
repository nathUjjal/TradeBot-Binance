import logging
import os
from datetime import datetime

LOG_DIR = "logs"


def setup_logging(name: str = "trading_bot") -> logging.Logger:
    os.makedirs(LOG_DIR, exist_ok=True)

    # One file per day — all runs on the same day share the same log file
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(LOG_DIR, f"trading_bot_{date_str}.log")

    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers if setup_logging is called more than once
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # File handler — appends to today's file across multiple runs
    fh = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
    ))

    # Console handler — only WARNING and above (keeps CLI output clean)
    ch = logging.StreamHandler()
    ch.setLevel(logging.WARNING)
    ch.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))

    logger.addHandler(fh)
    logger.addHandler(ch)

    logger.info(f"{'='*60}")
    logger.info(f"Session started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Log file: {log_file}")
    return logger
