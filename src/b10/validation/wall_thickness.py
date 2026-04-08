"""Wall thickness analysis for 3D printing validation.

Detects areas that are too thin to print reliably using face-distance
sampling on the triangle mesh.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from b10.core import get_part
from b10.validation.mesh_check import _part_to_trimesh


# ---------------------------------------------------------------------------
# Technology-specific minimum wall thicknesses (mm)
# ---------------------------------------------------------------------------

TECH_MIN_WALL: dict[str, float] = {
    "FDM": 1.2,
    "SLA": 0.5,
    "SLS": 0.7,
    "DMLS": 0.4,
    "SLM": 0.4,
    "MJF": 0.5,
}


def check_wall_thickness(
    part_id: str,
    min_thickness: float | None = None,
    technology: str = "FDM",
    sample_points: int = 500,
) -> dict[str, Any]:
    """Analyze wall thickness and flag areas below minimum.

    Uses a sampling approach: picks points on the mesh surface, then
    for each point casts inward along the inverted normal and measures
    the distance to the opposite interior wall.

    Args:
        part_id: Part to analyze.
        min_thickness: Minimum acceptable wall thickness in mm.
            If None, uses technology default.
        technology: Printing technology for default thresholds.
        sample_points: Number of surface sample points.

    Returns:
        Dict with pass/fail, min_found, violation_count, etc.
    """
    if min_thickness is None:
        min_thickness = TECH_MIN_WALL.get(technology.upper(), 1.2)

    part = get_part(part_id)
    mesh = _part_to_trimesh(part)

    # Sample points on the surface with their face normals
    points, face_indices = mesh.sample(sample_points, return_index=True)
    normals = mesh.face_normals[face_indices]

    # For each sample, estimate wall thickness by computing the distance
    # from the surface point (moved slightly inward) to the nearest
    # mesh vertex on the opposite side. This avoids rtree dependency.
    thicknesses = []
    bbox_diag = float(np.linalg.norm(mesh.bounds[1] - mesh.bounds[0]))
    all_verts = mesh.vertices  # Nx3

    for i in range(len(points)):
        pt = points[i]
        n = normals[i]

        # Move inward slightly to find the opposite wall
        inner_pt = pt - n * 0.05

        # Compute distances from inner_pt to all mesh vertices
        diffs = all_verts - inner_pt
        dists = np.linalg.norm(diffs, axis=1)

        # Filter: only consider vertices that are roughly in the inward
        # normal direction (dot product with -n > 0) and not the same point
        dots = diffs @ (-n)
        mask = (dots > 0) & (dists > 0.1)

        if np.any(mask):
            # Project distances along the inward normal for a better estimate
            projected = dots[mask]
            thickness = float(np.min(projected))
        else:
            thickness = bbox_diag

        thicknesses.append(thickness)

    thicknesses = np.array(thicknesses)
    min_found = float(np.min(thicknesses)) if len(thicknesses) > 0 else 0.0
    max_found = float(np.max(thicknesses)) if len(thicknesses) > 0 else 0.0
    avg_found = float(np.mean(thicknesses)) if len(thicknesses) > 0 else 0.0
    violations = int(np.sum(thicknesses < min_thickness))

    return {
        "part_id": part_id,
        "check": "wall_thickness",
        "technology": technology.upper(),
        "min_required_mm": min_thickness,
        "min_found_mm": round(min_found, 3),
        "max_found_mm": round(max_found, 3),
        "avg_found_mm": round(avg_found, 3),
        "sample_count": len(thicknesses),
        "violation_count": violations,
        "pass": violations == 0,
        "recommendation": (
            None if violations == 0
            else f"Found {violations} areas below {min_thickness}mm. "
            f"Minimum wall found: {round(min_found, 2)}mm. "
            f"Consider thickening walls or switching technology."
        ),
    }


def get_thickness_map(
    part_id: str,
    sample_points: int = 200,
) -> dict[str, Any]:
    """Sample wall thickness at many points and return a distribution.

    Args:
        part_id: Part to analyze.
        sample_points: Number of surface sample points.

    Returns:
        Dict with thickness statistics and histogram.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)

    points, face_indices = mesh.sample(sample_points, return_index=True)
    normals = mesh.face_normals[face_indices]

    bbox_diag = float(np.linalg.norm(mesh.bounds[1] - mesh.bounds[0]))
    all_verts = mesh.vertices

    thicknesses = []
    for i in range(len(points)):
        pt = points[i]
        n = normals[i]
        inner_pt = pt - n * 0.05

        diffs = all_verts - inner_pt
        dists = np.linalg.norm(diffs, axis=1)
        dots = diffs @ (-n)
        mask = (dots > 0) & (dists > 0.1)

        if np.any(mask):
            thickness = float(np.min(dots[mask]))
        else:
            thickness = bbox_diag
        thicknesses.append(thickness)

    thicknesses = np.array(thicknesses)

    # Build histogram with 1mm bins
    max_bin = min(float(np.max(thicknesses)), 50.0)
    bins = np.arange(0, max_bin + 1, 1.0)
    hist, bin_edges = np.histogram(thicknesses, bins=bins)

    return {
        "part_id": part_id,
        "sample_count": len(thicknesses),
        "min_mm": round(float(np.min(thicknesses)), 3),
        "max_mm": round(float(np.max(thicknesses)), 3),
        "mean_mm": round(float(np.mean(thicknesses)), 3),
        "median_mm": round(float(np.median(thicknesses)), 3),
        "histogram": {
            "bins_mm": [round(float(b), 1) for b in bin_edges.tolist()],
            "counts": hist.tolist(),
        },
    }
