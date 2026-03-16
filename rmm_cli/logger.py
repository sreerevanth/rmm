"""RMM Logger"""
import logging
from pathlib import Path
from rich.logging import RichHandler
from rich.console import Console

LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
_loggers = {}

def get_logger(name: str) -> logging.Logger:
    if name in _loggers:
        return _loggers[name]
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    if not logger.handlers:
        ch = RichHandler(console=Console(stderr=True), show_time=False,
                         show_path=False, markup=True)
        ch.setLevel(logging.WARNING)
        fh = logging.FileHandler(LOG_DIR / "rmm.log", encoding="utf-8")
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        logger.addHandler(ch)
        logger.addHandler(fh)
    _loggers[name] = logger
    return logger
