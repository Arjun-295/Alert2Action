"""
ACOD -- Structured Logger
=========================
Provides colour-coded, timestamped console logging with
status indicators for quick visual scanning during development.
"""

import logging
import sys
import os
from datetime import datetime

from config.settings import LOG_LEVEL

# Force UTF-8 output on Windows consoles
if sys.platform == "win32":
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# ──────────────────────────────────────────────
#  ANSI Colour Codes
# ──────────────────────────────────────────────
class _Colours:
    RESET   = "\033[0m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    GREY    = "\033[90m"
    BOLD    = "\033[1m"


# ──────────────────────────────────────────────
#  Custom Formatter
# ──────────────────────────────────────────────
class _AcodFormatter(logging.Formatter):
    """Applies colour and tag per log level."""

    _FORMATS = {
        logging.DEBUG:    (_Colours.GREY,    "[DBG]"),
        logging.INFO:     (_Colours.CYAN,    "[INF]"),
        logging.WARNING:  (_Colours.YELLOW,  "[WRN]"),
        logging.ERROR:    (_Colours.RED,     "[ERR]"),
        logging.CRITICAL: (_Colours.MAGENTA, "[CRT]"),
    }

    def format(self, record: logging.LogRecord) -> str:
        colour, tag = self._FORMATS.get(record.levelno, (_Colours.RESET, ""))
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        module = record.name.split(".")[-1].upper().ljust(12)

        msg = record.getMessage()
        # Safely encode for Windows console
        try:
            msg.encode(sys.stdout.encoding or "utf-8")
        except (UnicodeEncodeError, LookupError):
            msg = msg.encode("ascii", errors="replace").decode("ascii")

        return (
            f"{_Colours.GREY}{timestamp}{_Colours.RESET} "
            f"{colour}{_Colours.BOLD}[{module}]{_Colours.RESET} "
            f"{colour}{tag}  {msg}{_Colours.RESET}"
        )


# ──────────────────────────────────────────────
#  Public API
# ──────────────────────────────────────────────
def get_logger(name: str) -> logging.Logger:
    """
    Returns a configured logger for the given module name.

    Usage:
        from utils.logger import get_logger
        log = get_logger(__name__)
        log.info("Server started on port 8000")
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(_AcodFormatter())
        logger.addHandler(handler)

    logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
    return logger
