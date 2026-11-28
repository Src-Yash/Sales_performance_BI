"""
utils.py - Utility / helper functions for the Sales Performance Dashboard project.

Contains reusable functions for logging, formatting, path management, and
small data-helper routines used by multiple pipeline scripts.
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Project root (one level above the python/ folder)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Key directories
DATA_RAW_DIR       = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
VIZ_DIR            = PROJECT_ROOT / "visualizations"
REPORTS_DIR        = PROJECT_ROOT / "reports"


def ensure_dirs() -> None:
    """Create all required output directories if they do not exist."""
    for d in [DATA_RAW_DIR, DATA_PROCESSED_DIR, VIZ_DIR, REPORTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
def get_logger(name: str, log_file: str | None = None) -> logging.Logger:
    """
    Return a configured logger.

    Parameters
    ----------
    name     : Logger name (usually __name__ of the calling module).
    log_file : Optional path to write log output.  Console is always included.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:          # avoid duplicate handlers on reimport
        return logger

    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # Optional file handler
    if log_file:
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setLevel(logging.DEBUG)
        fh.setFormatter(fmt)
        logger.addHandler(fh)

    return logger


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------
def fmt_inr(value: float) -> str:
    """Format a number as Indian Rupees (₹) with comma separator."""
    return f"₹{value:,.2f}"


def fmt_pct(value: float) -> str:
    """Format a float as a percentage string, e.g. 12.34 → '12.34%'."""
    return f"{value:.2f}%"


def section_header(title: str, width: int = 60) -> str:
    """Return a pretty section-header string for console output."""
    line = "=" * width
    return f"\n{line}\n  {title}\n{line}"


# ---------------------------------------------------------------------------
# Simple progress display
# ---------------------------------------------------------------------------
def print_step(step_number: int, description: str) -> None:
    """Print a numbered pipeline step to stdout."""
    print(f"\n  [{step_number:02d}] {description}")


# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------
def raw_csv_path() -> Path:
    return DATA_RAW_DIR / "sales_raw.csv"


def clean_csv_path() -> Path:
    return DATA_PROCESSED_DIR / "sales_clean.csv"


def viz_path(filename: str) -> Path:
    return VIZ_DIR / filename


def report_path(filename: str) -> Path:
    return REPORTS_DIR / filename
