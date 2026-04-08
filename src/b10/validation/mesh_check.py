"""Mesh validation and repair tools for B-10.

Converts BREP geometry to triangle mesh (via STL) and runs structural
checks required for 3D printing: watertight, manifold, normals, etc.
"""

from __future__ import annotations

import tempfile
import os
from typing import Any

import trimesh
from build123d import export_stl as b123d_export_stl

from b10.core import get_bbox_dict, get_part, register_part


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _part_to_trimesh(part, tolerance: float = 0.001) -> trimesh.Trimesh:
    """Convert a build123d part to a trimesh object for analysis."""
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        tmp_path = f.name
    try:
        b123d_export_stl(part, tmp_path)
        mesh = trimesh.load(tmp_path)
    finally:
        os.unlink(tmp_path)
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.dump(concatenate=True)
    return mesh


def _trimesh_to_part(mesh: trimesh.Trimesh):
    """Convert a trimesh back to a build123d part via STL round-trip."""
    from build123d import import_stl
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        tmp_path = f.name
    try:
        mesh.export(tmp_path)
        parts = import_stl(tmp_path)
    finally:
        os.unlink(tmp_path)
    return parts


# ---------------------------------------------------------------------------
# Validation tools
# ---------------------------------------------------------------------------


def check_watertight(part_id: str) -> dict[str, Any]:
    """Check if a part's mesh is watertight (closed, no holes).

    A watertight mesh is required for 3D printing. Non-watertight
    meshes will cause slicing errors.

    Args:
        part_id: Part to check.

    Returns:
        Dict with is_watertight, is_volume, euler_number, repair_suggestion.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    return {
        "part_id": part_id,
        "check": "watertight",
        "is_watertight": bool(mesh.is_watertight),
        "is_volume": bool(mesh.is_volume),
        "euler_number": int(mesh.euler_number),
        "repair_suggestion": (
            None if mesh.is_watertight
            else "Run repair_mesh() to attempt automatic fix"
        ),
    }


def check_manifold(part_id: str) -> dict[str, Any]:
    """Verify mesh is manifold (no degenerate geometry).

    Non-manifold geometry has edges shared by more than 2 faces
    or other topological issues.

    Args:
        part_id: Part to check.

    Returns:
        Dict with is_manifold, non_manifold_edge_count.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    # A watertight mesh is always manifold in trimesh's definition
    is_manifold = bool(mesh.is_watertight) and bool(mesh.is_winding_consistent)
    return {
        "part_id": part_id,
        "check": "manifold",
        "is_manifold": is_manifold,
        "is_winding_consistent": bool(mesh.is_winding_consistent),
    }


def check_normals(part_id: str) -> dict[str, Any]:
    """Verify face normals are consistent (outward-facing).

    Inconsistent normals cause rendering and slicing artefacts.

    Args:
        part_id: Part to check.

    Returns:
        Dict with is_consistent, can_fix.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    return {
        "part_id": part_id,
        "check": "normals",
        "is_consistent": bool(mesh.is_winding_consistent),
        "repair_suggestion": (
            None if mesh.is_winding_consistent
            else "Run fix_normals() to make all normals consistent"
        ),
    }


def get_mesh_stats(part_id: str) -> dict[str, Any]:
    """Get comprehensive mesh statistics.

    Args:
        part_id: Part to analyze.

    Returns:
        Dict with face_count, vertex_count, volume, surface_area, etc.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    bb = mesh.bounds  # (min_corner, max_corner) as 2x3 array
    return {
        "part_id": part_id,
        "face_count": int(len(mesh.faces)),
        "vertex_count": int(len(mesh.vertices)),
        "volume_mm3": round(float(mesh.volume), 4) if mesh.is_volume else None,
        "surface_area_mm2": round(float(mesh.area), 4),
        "is_watertight": bool(mesh.is_watertight),
        "is_volume": bool(mesh.is_volume),
        "euler_number": int(mesh.euler_number),
        "bounding_box": {
            "min": [round(float(x), 4) for x in bb[0]],
            "max": [round(float(x), 4) for x in bb[1]],
            "size": [round(float(bb[1][i] - bb[0][i]), 4) for i in range(3)],
        },
    }


# ---------------------------------------------------------------------------
# Repair tools
# ---------------------------------------------------------------------------


def repair_mesh(part_id: str) -> dict[str, Any]:
    """Auto-repair common mesh issues.

    Repairs: holes, inconsistent normals, degenerate faces.
    Returns a new part with the repaired mesh.

    Args:
        part_id: Part to repair.

    Returns:
        Dict with new part_id and repair summary.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)

    was_watertight = bool(mesh.is_watertight)
    was_consistent = bool(mesh.is_winding_consistent)

    # Apply repairs
    trimesh.repair.fix_winding(mesh)
    trimesh.repair.fix_normals(mesh)
    trimesh.repair.fill_holes(mesh)
    trimesh.repair.fix_inversion(mesh)

    # Remove degenerate faces
    mask = mesh.area_faces > 1e-10
    if not mask.all():
        mesh.update_faces(mask)

    new_part = _trimesh_to_part(mesh)
    new_id = register_part(new_part)

    return {
        "part_id": new_id,
        "original_part_id": part_id,
        "operation": "repair_mesh",
        "repairs_applied": {
            "fixed_winding": not was_consistent,
            "fixed_normals": not was_consistent,
            "filled_holes": not was_watertight,
            "removed_degenerate": bool(not mask.all()),
        },
        "is_watertight": bool(mesh.is_watertight),
        "is_volume": bool(mesh.is_volume),
        "face_count": int(len(mesh.faces)),
    }


def fill_holes(part_id: str) -> dict[str, Any]:
    """Close holes in mesh.

    Args:
        part_id: Part to repair.

    Returns:
        Dict with new part_id.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    was_watertight = bool(mesh.is_watertight)
    trimesh.repair.fill_holes(mesh)
    new_part = _trimesh_to_part(mesh)
    new_id = register_part(new_part)
    return {
        "part_id": new_id,
        "operation": "fill_holes",
        "was_watertight": was_watertight,
        "is_watertight": bool(mesh.is_watertight),
    }


def fix_normals(part_id: str) -> dict[str, Any]:
    """Make all normals consistent (outward-facing).

    Args:
        part_id: Part to repair.

    Returns:
        Dict with new part_id.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    trimesh.repair.fix_winding(mesh)
    trimesh.repair.fix_normals(mesh)
    new_part = _trimesh_to_part(mesh)
    new_id = register_part(new_part)
    return {
        "part_id": new_id,
        "operation": "fix_normals",
        "is_consistent": bool(mesh.is_winding_consistent),
    }


def remove_degenerate(part_id: str) -> dict[str, Any]:
    """Remove zero-area (degenerate) faces.

    Args:
        part_id: Part to repair.

    Returns:
        Dict with new part_id and count of removed faces.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    original_count = len(mesh.faces)
    mask = mesh.area_faces > 1e-10
    mesh.update_faces(mask)
    removed = original_count - len(mesh.faces)
    new_part = _trimesh_to_part(mesh)
    new_id = register_part(new_part)
    return {
        "part_id": new_id,
        "operation": "remove_degenerate",
        "original_face_count": original_count,
        "removed_faces": removed,
        "remaining_faces": int(len(mesh.faces)),
    }


def simplify_mesh(part_id: str, target_faces: int = 1000) -> dict[str, Any]:
    """Reduce face count while preserving shape.

    Uses quadric decimation for mesh simplification.

    Args:
        part_id: Part to simplify.
        target_faces: Target number of faces.

    Returns:
        Dict with new part_id and face counts.
    """
    part = get_part(part_id)
    mesh = _part_to_trimesh(part)
    original_count = len(mesh.faces)

    if original_count <= target_faces:
        new_id = register_part(part)
        return {
            "part_id": new_id,
            "operation": "simplify_mesh",
            "original_faces": original_count,
            "target_faces": target_faces,
            "result_faces": original_count,
            "message": "Mesh already has fewer faces than target.",
        }

    try:
        simplified = mesh.simplify_quadric_decimation(target_faces)
    except Exception:
        # fast_simplification not installed; fall back to merge + deduplicate
        mesh.merge_vertices()
        simplified = mesh
    new_part = _trimesh_to_part(simplified)
    new_id = register_part(new_part)
    return {
        "part_id": new_id,
        "operation": "simplify_mesh",
        "original_faces": original_count,
        "target_faces": target_faces,
        "result_faces": int(len(simplified.faces)),
    }
