"""Primitive 3D shape creation tools for B-10."""

from __future__ import annotations

from typing import Any

from build123d import (
    Align,
    Box,
    Cone,
    Cylinder,
    Sphere,
    Torus,
    Wedge,
)

from b10.core import get_bbox_dict, register_part


def create_box(
    length: float,
    width: float,
    height: float,
    centered: bool = True,
) -> dict[str, Any]:
    """Create a rectangular box.

    Args:
        length: Length along X axis in mm.
        width: Width along Y axis in mm.
        height: Height along Z axis in mm.
        centered: If True, center at origin. If False, corner at origin.

    Returns:
        Dict with part_id, dimensions, volume, and bounding_box.
    """
    if centered:
        align = (Align.CENTER, Align.CENTER, Align.CENTER)
    else:
        align = (Align.MIN, Align.MIN, Align.MIN)
    part = Box(length, width, height, align=align)
    part_id = register_part(part)
    return {
        "part_id": part_id,
        "type": "box",
        "dimensions": {"length": length, "width": width, "height": height},
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }


def create_cylinder(
    radius: float,
    height: float,
    centered: bool = True,
) -> dict[str, Any]:
    """Create a cylinder.

    Args:
        radius: Radius in mm.
        height: Height along Z axis in mm.
        centered: If True, center at origin. If False, base at origin.

    Returns:
        Dict with part_id, dimensions, volume, and bounding_box.
    """
    if centered:
        align = (Align.CENTER, Align.CENTER, Align.CENTER)
    else:
        align = (Align.CENTER, Align.CENTER, Align.MIN)
    part = Cylinder(radius, height, align=align)
    part_id = register_part(part)
    return {
        "part_id": part_id,
        "type": "cylinder",
        "dimensions": {"radius": radius, "height": height},
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }


def create_sphere(radius: float) -> dict[str, Any]:
    """Create a sphere centered at the origin.

    Args:
        radius: Radius in mm.

    Returns:
        Dict with part_id, dimensions, volume, and bounding_box.
    """
    part = Sphere(radius)
    part_id = register_part(part)
    return {
        "part_id": part_id,
        "type": "sphere",
        "dimensions": {"radius": radius},
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }


def create_cone(
    bottom_radius: float,
    top_radius: float,
    height: float,
    centered: bool = True,
) -> dict[str, Any]:
    """Create a cone or frustum (truncated cone).

    Args:
        bottom_radius: Bottom face radius in mm.
        top_radius: Top face radius in mm (0 for a pointed cone).
        height: Height along Z axis in mm.
        centered: If True, center at origin. If False, base at origin.

    Returns:
        Dict with part_id, dimensions, volume, and bounding_box.
    """
    if centered:
        align = (Align.CENTER, Align.CENTER, Align.CENTER)
    else:
        align = (Align.CENTER, Align.CENTER, Align.MIN)
    part = Cone(bottom_radius, top_radius, height, align=align)
    part_id = register_part(part)
    return {
        "part_id": part_id,
        "type": "cone",
        "dimensions": {
            "bottom_radius": bottom_radius,
            "top_radius": top_radius,
            "height": height,
        },
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }


def create_torus(
    major_radius: float,
    minor_radius: float,
) -> dict[str, Any]:
    """Create a torus (donut shape) centered at the origin.

    Args:
        major_radius: Distance from center of torus to center of tube in mm.
        minor_radius: Radius of the tube in mm.

    Returns:
        Dict with part_id, dimensions, volume, and bounding_box.
    """
    part = Torus(major_radius, minor_radius)
    part_id = register_part(part)
    return {
        "part_id": part_id,
        "type": "torus",
        "dimensions": {"major_radius": major_radius, "minor_radius": minor_radius},
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }


def create_wedge(
    length: float,
    width: float,
    height: float,
    centered: bool = True,
) -> dict[str, Any]:
    """Create a wedge (ramp shape).

    The wedge slopes from full height on one side to zero on the other
    along the X axis.

    Args:
        length: Length along X axis in mm.
        width: Width along Y axis in mm.
        height: Maximum height along Z axis in mm.
        centered: If True, center at origin. If False, corner at origin.

    Returns:
        Dict with part_id, dimensions, volume, and bounding_box.
    """
    if centered:
        align = (Align.CENTER, Align.CENTER, Align.CENTER)
    else:
        align = (Align.MIN, Align.MIN, Align.MIN)
    part = Wedge(length, width, height, 0, 0, length, 0, align=align)
    part_id = register_part(part)
    return {
        "part_id": part_id,
        "type": "wedge",
        "dimensions": {"length": length, "width": width, "height": height},
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }
