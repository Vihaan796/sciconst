"""sciconst: Fast CLI and Python lookup for scientific constants and elements."""

from .cli import show
from .core import get_records, search, val

__all__ = ["search", "get_records", "val", "show"]
__version__ = "0.3.3"
