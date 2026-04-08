"""Boolean operations and shape modifiers for B-10."""

from __future__ import annotations

from typing import Any

from build123d import Axis, Shape, offset as b123d_offset

from b10.core import get_bbox_dict, get_part, register_part


def boolean_union(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Fuse (union) two parts together into a single solid.

    Args:
        part_id_a: First part.
        part_id_b: Second part to merge with the first.

    Returns:
        Dict with new part_id for the combined solid.
    """
    a = get_part(part_id_a)
    b = get_part(part_id_b)
    result = a + b
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "union",
        "inputs": [part_id_a, part_id_b],
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def boolean_subtract(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Subtract part B from part A (A minus B).

    Use this to cut holes, pockets, and slots.

    Args:
        part_id_a: The base part to cut from.
        part_id_b: The tool part to subtract (material removed).

    Returns:
        Dict with new part_id for the result.
    """
    a = get_part(part_id_a)
    b = get_part(part_id_b)
    result = a - b
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "subtract",
        "inputs": [part_id_a, part_id_b],
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def boolean_intersect(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Keep only the overlapping region of two parts.

    Args:
        part_id_a: First part.
        part_id_b: Second part.

    Returns:
        Dict with new part_id for the intersection.
    """
    a = get_part(part_id_a)
    b = get_part(part_id_b)
    result = a & b
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "intersect",
        "inputs": [part_id_a, part_id_b],
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def shell(part_id: str, thickness: float) -> dict[str, Any]:
    """Hollow out a solid to create a thin-walled shell.

    Removes material from the inside, leaving walls of the specified thickness.
    The top face (highest Z) is removed to create an open-top container.

    Args:
        part_id: The solid part to hollow.
        thickness: Wall thickness in mm (positive = inward).

    Returns:
        Dict with new part_id for the shelled solid.
    """
    part = get_part(part_id)

    # Find the top face (max Z) to remove — creates an open-top shell
    faces = part.faces()
    top_face = sorted(faces, key=lambda f: f.center().Z)[-1]

    result = b123d_offset(part, amount=-thickness, openings=top_face)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "shell",
        "wall_thickness_mm": thickness,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def shell_open(
    part_id: str,
    thickness: float,
    open_face: str = "top",
) -> dict[str, Any]:
    """Hollow out a solid with a specific face removed.

    Args:
        part_id: The solid part to hollow.
        thickness: Wall thickness in mm.
        open_face: Which face to remove. Options:
            - "top": Highest Z face (default)
            - "bottom": Lowest Z face
            - "front": Highest Y face
            - "back": Lowest Y face
            - "right": Highest X face
            - "left": Lowest X face
            - "none": Closed shell (no opening)

    Returns:
        Dict with new part_id for the shelled solid.
    """
    part = get_part(part_id)
    faces = part.faces()

    face_selectors = {
        "top": lambda f: f.center().Z,
        "bottom": lambda f: -f.center().Z,
        "front": lambda f: f.center().Y,
        "back": lambda f: -f.center().Y,
        "right": lambda f: f.center().X,
        "left": lambda f: -f.center().X,
    }

    if open_face == "none":
        result = b123d_offset(part, amount=-thickness)
    elif open_face in face_selectors:
        selected = sorted(faces, key=face_selectors[open_face])[-1]
        result = b123d_offset(part, amount=-thickness, openings=selected)
    else:
        raise ValueError(
            f"Invalid open_face '{open_face}'. "
            f"Options: {list(face_selectors.keys()) + ['none']}"
        )

    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "shell",
        "wall_thickness_mm": thickness,
        "open_face": open_face,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }
