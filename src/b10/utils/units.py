"""Unit conversion utilities for B-10. Internal unit is millimeters."""

from __future__ import annotations

from enum import Enum


class Unit(str, Enum):
    """Supported length units."""

    MM = "mm"
    CM = "cm"
    M = "m"
    INCH = "inch"
    FT = "ft"


_TO_MM: dict[Unit, float] = {
    Unit.MM: 1.0,
    Unit.CM: 10.0,
    Unit.M: 1000.0,
    Unit.INCH: 25.4,
    Unit.FT: 304.8,
}


def convert(value: float, from_unit: Unit | str, to_unit: Unit | str = Unit.MM) -> float:
    """Convert a length value between units.

    Args:
        value: The numeric value to convert.
        from_unit: Source unit (e.g., 'inch', 'cm').
        to_unit: Target unit. Defaults to 'mm'.

    Returns:
        Converted value.
    """
    from_u = Unit(from_unit) if isinstance(from_unit, str) else from_unit
    to_u = Unit(to_unit) if isinstance(to_unit, str) else to_unit
    mm_value = value * _TO_MM[from_u]
    return mm_value / _TO_MM[to_u]
