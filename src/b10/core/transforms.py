"""Transform operations (move, rotate, scale, mirror, copy) for B-10."""

from __future__ import annotations

import copy
import math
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


# ---------------------------------------------------------------------------
# Phase 2: Pattern tools
# ---------------------------------------------------------------------------


def linear_pattern(
    part_id: str,
    direction: str = "X",
    spacing: float = 10.0,
    count: int = 3,
) -> dict[str, Any]:
    """Repeat a part in a straight line (linear array).

    Creates *count* copies spaced evenly along the specified axis and
    fuses them into a single solid.

    Args:
        part_id: The part to pattern.
        direction: Axis along which to repeat — "X", "Y", or "Z".
        spacing: Distance between copy centers in mm.
        count: Total number of copies (including the original at index 0).

    Returns:
        Dict with new part_id for the combined pattern.
    """
    if count < 1:
        raise ValueError("Count must be at least 1.")
    part = get_part(part_id)
    dir_vec = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}
    if direction.upper() not in dir_vec:
        raise ValueError(f"Invalid direction '{direction}'. Use 'X', 'Y', or 'Z'.")
    dx, dy, dz = dir_vec[direction.upper()]
    result = copy.deepcopy(part)
    for i in range(1, count):
        offset = Pos(dx * spacing * i, dy * spacing * i, dz * spacing * i)
        result = result + (offset * part)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "linear_pattern",
        "direction": direction.upper(),
        "spacing_mm": spacing,
        "count": count,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def rectangular_pattern(
    part_id: str,
    x_spacing: float = 10.0,
    y_spacing: float = 10.0,
    x_count: int = 3,
    y_count: int = 3,
) -> dict[str, Any]:
    """Repeat a part in a rectangular grid on the XY plane.

    Args:
        part_id: The part to pattern.
        x_spacing: Spacing along X axis in mm.
        y_spacing: Spacing along Y axis in mm.
        x_count: Number of columns along X.
        y_count: Number of rows along Y.

    Returns:
        Dict with new part_id for the combined grid pattern.
    """
    if x_count < 1 or y_count < 1:
        raise ValueError("x_count and y_count must be at least 1.")
    part = get_part(part_id)
    result = None
    for ix in range(x_count):
        for iy in range(y_count):
            placed = Pos(ix * x_spacing, iy * y_spacing, 0) * part
            if result is None:
                result = placed
            else:
                result = result + placed
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "rectangular_pattern",
        "x_spacing_mm": x_spacing,
        "y_spacing_mm": y_spacing,
        "x_count": x_count,
        "y_count": y_count,
        "total_copies": x_count * y_count,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def circular_pattern(
    part_id: str,
    count: int,
    radius: float = 0.0,
    axis: str = "Z",
    full_angle: float = 360.0,
) -> dict[str, Any]:
    """Repeat a part in a circular arrangement around an axis.

    If radius > 0, copies are placed at that distance from the axis.
    If radius == 0, copies are rotated in place around the origin.

    Args:
        part_id: The part to pattern.
        count: Number of copies (including original).
        radius: Distance from center axis in mm (0 = rotate in place).
        axis: Rotation axis — "X", "Y", or "Z".
        full_angle: Total angle span in degrees (360 = full circle).

    Returns:
        Dict with new part_id for the combined circular pattern.
    """
    if count < 1:
        raise ValueError("Count must be at least 1.")
    part = get_part(part_id)
    axis_upper = axis.upper()
    if axis_upper not in ("X", "Y", "Z"):
        raise ValueError(f"Invalid axis '{axis}'. Use 'X', 'Y', or 'Z'.")

    angle_step = full_angle / count
    result = copy.deepcopy(part)
    for i in range(1, count):
        angle = angle_step * i
        rad = math.radians(angle)
        if radius > 0:
            if axis_upper == "Z":
                offset = Pos(radius * math.cos(rad), radius * math.sin(rad), 0)
            elif axis_upper == "Y":
                offset = Pos(radius * math.cos(rad), 0, radius * math.sin(rad))
            else:
                offset = Pos(0, radius * math.cos(rad), radius * math.sin(rad))
            placed = offset * part
        else:
            rot_args = {"X": (angle, 0, 0), "Y": (0, angle, 0), "Z": (0, 0, angle)}
            rx, ry, rz = rot_args[axis_upper]
            placed = Rot(rx, ry, rz) * part
        result = result + placed
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "circular_pattern",
        "count": count,
        "radius_mm": radius,
        "axis": axis_upper,
        "full_angle_degrees": full_angle,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def mirror_pattern(
    part_id: str,
    plane: str = "YZ",
) -> dict[str, Any]:
    """Mirror a part and fuse it with the original.

    Creates a mirrored copy across the specified plane and unions it
    with the original part. Useful for creating symmetric designs.

    Args:
        part_id: The part to mirror-pattern.
        plane: Mirror plane — "XY", "XZ", or "YZ".

    Returns:
        Dict with new part_id for the combined mirrored pattern.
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
    result = part + mirrored
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "mirror_pattern",
        "plane": plane.upper(),
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }
