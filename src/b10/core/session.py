"""Session management tools for B-10.

Provides tools for managing the active design session: listing parts,
clearing state, renaming, duplicating, and undo.
"""

from __future__ import annotations

import copy
from typing import Any

from b10.core import (
    _parts,
    clear_all_parts,
    get_bbox_dict,
    get_part,
    register_part,
)

# ---------------------------------------------------------------------------
# Part name registry (part_id -> human-readable name)
# ---------------------------------------------------------------------------

_part_names: dict[str, str] = {}
_part_history: list[str] = []  # ordered list of part_ids created


def _on_register(part_id: str) -> None:
    """Called after a part is registered to track history."""
    _part_history.append(part_id)


def list_parts() -> dict[str, Any]:
    """List all parts in the current session with basic info.

    Returns:
        Dict with part count and list of parts.
    """
    parts_info = []
    for pid, shape in _parts.items():
        bb = get_bbox_dict(shape)
        try:
            vol = round(shape.volume, 4)
        except Exception:
            vol = None
        parts_info.append({
            "part_id": pid,
            "name": _part_names.get(pid, ""),
            "volume_mm3": vol,
            "bounding_box": bb,
        })
    return {
        "part_count": len(parts_info),
        "parts": parts_info,
    }


def clear_session() -> dict[str, Any]:
    """Remove all parts and reset the session.

    Returns:
        Dict confirming cleared state.
    """
    count = len(_parts)
    clear_all_parts()
    _part_names.clear()
    _part_history.clear()
    return {
        "operation": "clear_session",
        "parts_removed": count,
        "message": f"Session cleared. Removed {count} parts.",
    }


def rename_part(part_id: str, new_name: str) -> dict[str, Any]:
    """Give a part a human-readable name.

    Args:
        part_id: The part to rename.
        new_name: Descriptive name.

    Returns:
        Dict confirming the rename.
    """
    get_part(part_id)  # verify exists
    old_name = _part_names.get(part_id, "")
    _part_names[part_id] = new_name
    return {
        "part_id": part_id,
        "old_name": old_name,
        "new_name": new_name,
    }


def duplicate_part(part_id: str) -> dict[str, Any]:
    """Create an independent copy of a part.

    Args:
        part_id: The part to duplicate.

    Returns:
        Dict with new part_id.
    """
    part = get_part(part_id)
    new_part = copy.copy(part)
    new_id = register_part(new_part)
    _part_history.append(new_id)

    # Copy name with "(copy)" suffix
    orig_name = _part_names.get(part_id, "")
    if orig_name:
        _part_names[new_id] = f"{orig_name} (copy)"

    return {
        "part_id": new_id,
        "original_part_id": part_id,
        "operation": "duplicate",
        "volume_mm3": round(new_part.volume, 4),
        "bounding_box": get_bbox_dict(new_part),
    }


def get_session_summary() -> dict[str, Any]:
    """Overview of the current session.

    Returns:
        Dict with part count, total volume, named parts, etc.
    """
    total_volume = 0.0
    named_count = 0
    for pid, shape in _parts.items():
        try:
            total_volume += shape.volume
        except Exception:
            pass
        if pid in _part_names:
            named_count += 1

    return {
        "part_count": len(_parts),
        "named_parts": named_count,
        "total_volume_mm3": round(total_volume, 4),
        "history_length": len(_part_history),
    }


def undo_last() -> dict[str, Any]:
    """Remove the last created part from the session.

    Returns:
        Dict with removed part_id or message if nothing to undo.
    """
    if not _part_history:
        return {
            "operation": "undo_last",
            "message": "Nothing to undo — history is empty.",
        }

    last_id = _part_history.pop()
    if last_id in _parts:
        del _parts[last_id]
    name = _part_names.pop(last_id, "")

    return {
        "operation": "undo_last",
        "removed_part_id": last_id,
        "removed_name": name,
        "remaining_parts": len(_parts),
    }
