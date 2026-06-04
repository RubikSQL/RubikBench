"""
Utility functions for metric calculations.
"""

from typing import Any, Dict, Tuple
from decimal import Decimal
import re

from ahvn.utils.db import strip_sql_comments


def norm_val(v: Any, ndigits: int = 3) -> Any:
    """
    Normalize a value for comparison.

    Args:
        v: Value to normalize.
        ndigits: Number of decimal places for rounding floats.

    Returns:
        Normalized value.
    """
    try:
        # bool is a subclass of int; keep it as-is so True/False aren't coerced to 1.0/0.0.
        if isinstance(v, bool):
            return v
        # Compare numerics by value, not by type: an int count (118) and the same
        # value produced via CAST(... AS REAL) (118.0) must normalize identically,
        # otherwise row_encode's type-keyed sort splits them and EX spuriously fails.
        if isinstance(v, (int, float, Decimal)):
            return round(float(v), ndigits)
    except Exception:
        pass
    return v


def norm_row(row: Dict[str, Any], ndigits: int = 3) -> Tuple[Any, ...]:
    """
    Normalize a row dictionary to a tuple for comparison.

    Args:
        row: Dictionary representing a database row.
        ndigits: Number of decimal places for rounding floats.

    Returns:
        Tuple of normalized values.
    """
    return tuple(norm_val(v, ndigits) for v in row.values())


def strip_comments(sql: str) -> str:
    """Remove SQL comments from a query string."""
    return strip_sql_comments(sql)


def has_order_by(sql: str) -> bool:
    """Check if a SQL query contains ORDER BY clause."""
    s = strip_comments(sql or "")
    return bool(re.search(r"\border\s+by\b", s, flags=re.IGNORECASE))
