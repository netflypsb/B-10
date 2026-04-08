"""Transform operations (move, rotate, scale, mirror, copy) for B-10."""

from __future__ import annotations

import copy
from typing import Any

from build123d import Axis, Plane, Pos, Rot, mirror as b123d_mirror, scale as b123d_scale

from b10.core import get_bbox_dict, get_part, register_part


def move(
    part_id: str,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Move (translate) a part by the given offset.

    Args:
        part_id: The part to move.
        x: Translation along X axis in mm.
        y: Translation along Y axis in mm.
        z: Translation along Z axis in mm.

    Returns:
        Dict with new part_id at the new position.
    """
    part = get_part(part_id)
    moved = Pos(x, y, z) * part
    new_id = register_part(moved)
    return {
        "part_id": new_id,
        "operation": "move",
        "offset": {"x": x, "y": y, "z": z},
        "volume_mm3": round(moved.volume, 4),
        "bounding_box": get_bbox_dict(moved),
    }


def rotate(
    part_id: str,
    axis: str = "Z",
    angle: float = 90.0,
) -> dict[str, Any]:
    """Rotate a part around an axis through the origin.

    Args:
        part_id: The part to rotate.
        axis: Rotation axis — "X", "Y", or "Z".
        angle: Rotation angle in degrees (positive = counter-clockwise).

    Returns:
        Dict with new part_id in the new orientation.
    """
    part = get_part(part_id)
    axis_map = {"X": (angle, 0, 0), "Y": (0, angle, 0), "Z": (0, 0, angle)}
    if axis.upper() not in axis_map:
        raise ValueError(f"Invalid axis '{axis}'. Use 'X', 'Y', or 'Z'.")
    rx, ry, rz = axis_map[axis.upper()]
    rotated = Rot(rx, ry, rz) * part
    new_id = register_part(rotated)
    return {
        "part_id": new_id,
        "operation": "rotate",
        "axis": axis.upper(),
        "angle_degrees": angle,
        "volume_mm3": round(rotated.volume, 4),
        "bounding_box": get_bbox_dict(rotated),
    }


def scale_part(
    part_id: str,
    factor: float,
) -> dict[str, Any]:
    """Scale a part uniformly by the given factor.

    Args:
        part_id: The part to scale.
        factor: Scale factor (e.g., 2.0 = double size, 0.5 = half size).

    Returns:
        Dict with new part_id at the new scale.
    """
    if factor <= 0:
        raise ValueError(f"Scale factor must be positive, got {factor}")
    part = get_part(part_id)
    scaled = b123d_scale(part, by=(factor, factor, factor))
    new_id = register_part(scaled)
    return {
        "part_id": new_id,
        "operation": "scale",
        "factor": factor,
        "volume_mm3": round(scaled.volume, 4),
        "bounding_box": get_bbox_dict(scaled),
    }


def mirror(
    part_id: str,
    plane: str = "YZ",
) -> dict[str, Any]:
    """Mirror a part across a plane through the origin.

    Args:
        part_id: The part to mirror.
        plane: Mirror plane — "XY", "XZ", or "YZ".
            - "YZ": Mirror across the YZ plane (flip X).
            - "XZ": Mirror across the XZ plane (flip Y).
            - "XY": Mirror across the XY plane (flip Z).

    Returns:
        Dict with new part_id of the mirrored copy.
    """
    part = get_part(part_id)
    plane_map = {
        "XY": Plane.XY,
        "XZ": Plane.XZ,
        "YZ": Plane.YZ,
    }
    if plane.upper() not in plane_map:
        raise ValueError(f"Invalid plane '{plane}'. Use 'XY', 'XZ', or 'YZ'.")
    mirrored = b123d_mirror(part, about=plane_map[plane.upper()])
    new_id = register_part(mirrored)
    return {
        "part_id": new_id,
        "operation": "mirror",
        "plane": plane.upper(),
        "volume_mm3": round(mirrored.volume, 4),
        "bounding_box": get_bbox_dict(mirrored),
    }


def copy_part(part_id: str) -> dict[str, Any]:
    """Create an independent copy (duplicate) of a part.

    The copy is a new part with its own part_id. Modifications to the
    copy will not affect the original.

    Args:
        part_id: The part to duplicate.

    Returns:
        Dict with new part_id for the copy.
    """
    part = get_part(part_id)
    copied = copy.deepcopy(part)
    new_id = register_part(copied)
    return {
        "part_id": new_id,
        "operation": "copy",
        "source_part_id": part_id,
        "volume_mm3": round(copied.volume, 4),
        "bounding_box": get_bbox_dict(copied),
    }
