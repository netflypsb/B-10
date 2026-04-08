"""Overhang analysis for 3D printing support estimation.

Detects faces that require support material based on the angle between
face normals and the build direction.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from b10.core import get_part
from b10.validation.mesh_check import _part_to_trimesh


def check_overhangs(
    part_id: str,
    max_angle: float = 45.0,
    print_direction: str = "Z",
) -> dict[str, Any]:
    """Identify faces that overhang beyond the safe angle.

    FDM printers typically need supports for overhangs > 45 degrees.

    Args:
        part_id: Part to analyze.
        max_angle: Maximum unsupported overhang angle in degrees.
        print_direction: Build direction axis ("X", "Y", or "Z").

    Returns:
        Dict with overhang analysis results.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)

    # Build direction vector (negative = gravity direction)
    direction_map = {
        "X": np.array([1.0, 0.0, 0.0]),
        "Y": np.array([0.0, 1.0, 0.0]),
        "Z": np.array([0.0, 0.0, 1.0]),
    }
    build_dir = direction_map.get(print_direction.upper())
    if build_dir is None:
        raise ValueError(f"Invalid print_direction '{print_direction}'. Use X, Y, or Z.")

    down = -build_dir  # gravity direction
    normals = mesh.face_normals
    areas = mesh.area_faces

    # Calculate angle between each face normal and the downward direction
    # A face pointing straight down has angle=0 with 'down'
    # Overhang angle = angle from horizontal = 90 - angle_from_build_dir
    cos_angles = np.dot(normals, down)
    # Clamp for numerical stability
    cos_angles = np.clip(cos_angles, -1.0, 1.0)
    angles_from_down = np.degrees(np.arccos(cos_angles))

    # Overhang faces: those where the normal points somewhat downward
    # Specifically, angle_from_down < (90 - max_angle)
    # This means the face is more than max_angle from vertical
    overhang_threshold = 90.0 - max_angle
    overhang_mask = angles_from_down < overhang_threshold

    # Exclude bottom face (pointing straight down = needs support base, not overhang)
    # Bottom faces have angle_from_down ≈ 0, they are the base
    bottom_mask = angles_from_down < 1.0  # nearly pointing straight down
    overhang_mask = overhang_mask & ~bottom_mask

    overhang_area = float(np.sum(areas[overhang_mask]))
    total_area = float(np.sum(areas))
    overhang_pct = (overhang_area / total_area * 100) if total_area > 0 else 0.0

    max_overhang = 0.0
    if np.any(overhang_mask):
        # The actual overhang angle for each face from horizontal
        overhang_angles = 90.0 - angles_from_down[overhang_mask]
        max_overhang = float(np.max(overhang_angles))

    needs_supports = bool(np.any(overhang_mask))

    return {
        "part_id": part_id,
        "check": "overhangs",
        "print_direction": print_direction.upper(),
        "max_allowed_angle": max_angle,
        "needs_supports": needs_supports,
        "overhang_face_count": int(np.sum(overhang_mask)),
        "total_face_count": int(len(mesh.faces)),
        "overhang_area_mm2": round(overhang_area, 2),
        "overhang_percentage": round(overhang_pct, 1),
        "max_overhang_angle": round(max_overhang, 1),
        "recommendation": (
            "No supports needed."
            if not needs_supports
            else f"{round(overhang_pct, 1)}% of surface area is overhang. "
            f"Consider adding supports or reorienting the part."
        ),
    }


def estimate_support_volume(
    part_id: str,
    max_angle: float = 45.0,
    print_direction: str = "Z",
) -> dict[str, Any]:
    """Estimate the volume of support material needed.

    Uses a simplified column-based estimate: for each overhang face,
    calculates the volume of a support column from the face down to
    the build plate.

    Args:
        part_id: Part to analyze.
        max_angle: Maximum unsupported overhang angle in degrees.
        print_direction: Build direction axis.

    Returns:
        Dict with estimated support volume.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)

    direction_map = {
        "X": np.array([1.0, 0.0, 0.0]),
        "Y": np.array([0.0, 1.0, 0.0]),
        "Z": np.array([0.0, 0.0, 1.0]),
    }
    build_dir = direction_map.get(print_direction.upper())
    if build_dir is None:
        raise ValueError(f"Invalid print_direction '{print_direction}'.")

    axis_index = {"X": 0, "Y": 1, "Z": 2}[print_direction.upper()]
    down = -build_dir
    normals = mesh.face_normals
    areas = mesh.area_faces

    cos_angles = np.clip(np.dot(normals, down), -1.0, 1.0)
    angles_from_down = np.degrees(np.arccos(cos_angles))
    overhang_threshold = 90.0 - max_angle
    overhang_mask = angles_from_down < overhang_threshold
    bottom_mask = angles_from_down < 1.0
    overhang_mask = overhang_mask & ~bottom_mask

    # Estimate: for each overhang face, support volume ≈ face_area × height_above_base
    build_min = float(mesh.bounds[0][axis_index])
    face_centers = mesh.triangles_center
    support_volume = 0.0
    if np.any(overhang_mask):
        heights = face_centers[overhang_mask, axis_index] - build_min
        heights = np.maximum(heights, 0)
        support_volume = float(np.sum(areas[overhang_mask] * heights * 0.1))  # density factor

    part_volume = float(mesh.volume) if mesh.is_volume else 0.0
    ratio = (support_volume / part_volume * 100) if part_volume > 0 else 0.0

    return {
        "part_id": part_id,
        "check": "support_volume",
        "print_direction": print_direction.upper(),
        "estimated_support_volume_mm3": round(support_volume, 2),
        "part_volume_mm3": round(part_volume, 2),
        "support_to_part_ratio_pct": round(ratio, 1),
    }


def suggest_orientation(part_id: str) -> dict[str, Any]:
    """Suggest optimal print orientation to minimize supports.

    Tests X, Y, Z build directions and recommends the one with the
    least overhang area.

    Args:
        part_id: Part to analyze.

    Returns:
        Dict with recommended orientation and comparison.
    """
    results = {}
    for axis in ("X", "Y", "Z"):
        r = check_overhangs(part_id, max_angle=45.0, print_direction=axis)
        results[axis] = {
            "overhang_percentage": r["overhang_percentage"],
            "overhang_face_count": r["overhang_face_count"],
            "needs_supports": r["needs_supports"],
        }

    best = min(results.items(), key=lambda kv: kv[1]["overhang_percentage"])
    return {
        "part_id": part_id,
        "check": "orientation",
        "recommended_direction": best[0],
        "recommended_overhang_pct": best[1]["overhang_percentage"],
        "all_directions": results,
        "recommendation": (
            f"Print with build direction {best[0]} for minimum "
            f"overhang ({best[1]['overhang_percentage']}%)."
        ),
    }
