"""B-10 core geometry engine — part registry and shared state."""

from __future__ import annotations

import uuid
from typing import Any

from build123d import Compound, Shape, Solid, Face, Shell, Wire, Edge


_parts: dict[str, Shape] = {}


def register_part(shape: Shape, label: str | None = None) -> str:
    """Register a part in the session and return its unique ID.

    Args:
        shape: The build123d Shape to register.
        label: Optional human-readable label. If None, a UUID-based ID is generated.

    Returns:
        The part_id string used to reference this part in subsequent tool calls.
    """
    part_id = label if label and label not in _parts else f"part_{uuid.uuid4().hex[:8]}"
    _parts[part_id] = shape
    return part_id


def get_part(part_id: str) -> Shape:
    """Retrieve a registered part by its ID.

    Raises:
        ValueError: If part_id is not found.
    """
    if part_id not in _parts:
        available = list(_parts.keys())
        raise ValueError(
            f"Part '{part_id}' not found. Available parts: {available}"
        )
    return _parts[part_id]


def list_all_parts() -> list[dict[str, Any]]:
    """List all registered parts with basic metadata."""
    results = []
    for pid, shape in _parts.items():
        info: dict[str, Any] = {"part_id": pid}
        try:
            bb = shape.bounding_box()
            info["bounding_box"] = {
                "min": (round(bb.min.X, 4), round(bb.min.Y, 4), round(bb.min.Z, 4)),
                "max": (round(bb.max.X, 4), round(bb.max.Y, 4), round(bb.max.Z, 4)),
            }
            info["size"] = {
                "x": round(bb.max.X - bb.min.X, 4),
                "y": round(bb.max.Y - bb.min.Y, 4),
                "z": round(bb.max.Z - bb.min.Z, 4),
            }
        except Exception:
            info["bounding_box"] = None
            info["size"] = None
        try:
            info["volume_mm3"] = round(shape.volume, 4)
        except Exception:
            info["volume_mm3"] = None
        results.append(info)
    return results


def clear_all_parts() -> int:
    """Remove all parts from the session. Returns count of removed parts."""
    count = len(_parts)
    _parts.clear()
    return count


def get_bbox_dict(shape: Shape) -> dict[str, Any]:
    """Return a serializable bounding box dict for a shape."""
    try:
        bb = shape.bounding_box()
        return {
            "min": (round(bb.min.X, 4), round(bb.min.Y, 4), round(bb.min.Z, 4)),
            "max": (round(bb.max.X, 4), round(bb.max.Y, 4), round(bb.max.Z, 4)),
            "size": {
                "x": round(bb.max.X - bb.min.X, 4),
                "y": round(bb.max.Y - bb.min.Y, 4),
                "z": round(bb.max.Z - bb.min.Z, 4),
            },
        }
    except Exception:
        return {"min": None, "max": None, "size": None}
