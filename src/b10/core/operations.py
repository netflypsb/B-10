"""Boolean operations and shape modifiers for B-10."""

from __future__ import annotations

from typing import Any

from build123d import (
    Axis,
    Cylinder,
    Keep,
    Plane,
    Pos,
    Rot,
    Shape,
    chamfer as b123d_chamfer,
    extrude as b123d_extrude,
    fillet as b123d_fillet,
    loft as b123d_loft,
    make_face,
    offset as b123d_offset,
    revolve as b123d_revolve,
    split as b123d_split,
    sweep as b123d_sweep,
)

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


# ---------------------------------------------------------------------------
# Phase 2: Edge & face modification
# ---------------------------------------------------------------------------

_EDGE_FILTERS = {
    "all": None,
    "top": lambda part: [
        e for e in part.edges()
        if abs(e.center().Z - part.bounding_box().max.Z) < 0.01
    ],
    "bottom": lambda part: [
        e for e in part.edges()
        if abs(e.center().Z - part.bounding_box().min.Z) < 0.01
    ],
    "vertical": lambda part: [
        e for e in part.edges()
        if abs(e.center().Z - part.bounding_box().min.Z) > 0.01
        and abs(e.center().Z - part.bounding_box().max.Z) > 0.01
    ],
    "front": lambda part: [
        e for e in part.edges()
        if abs(e.center().Y - part.bounding_box().max.Y) < 0.01
    ],
    "back": lambda part: [
        e for e in part.edges()
        if abs(e.center().Y - part.bounding_box().min.Y) < 0.01
    ],
    "left": lambda part: [
        e for e in part.edges()
        if abs(e.center().X - part.bounding_box().min.X) < 0.01
    ],
    "right": lambda part: [
        e for e in part.edges()
        if abs(e.center().X - part.bounding_box().max.X) < 0.01
    ],
    "longest": lambda part: sorted(
        part.edges(), key=lambda e: e.length, reverse=True
    )[:4],
    "shortest": lambda part: sorted(
        part.edges(), key=lambda e: e.length
    )[:4],
}


def fillet_edges(
    part_id: str,
    radius: float,
    edge_filter: str = "all",
) -> dict[str, Any]:
    """Apply fillet (rounding) to edges of a part.

    Args:
        part_id: The part to modify.
        radius: Fillet radius in mm.
        edge_filter: Which edges to fillet. Options:
            - "all": All edges
            - "top": Edges on the top face (max Z)
            - "bottom": Edges on the bottom face (min Z)
            - "vertical": Edges not on top or bottom
            - "front": Edges on the front face (max Y)
            - "back": Edges on the back face (min Y)
            - "left": Edges on the left face (min X)
            - "right": Edges on the right face (max X)
            - "longest": The 4 longest edges
            - "shortest": The 4 shortest edges

    Returns:
        Dict with new part_id for the filleted part.
    """
    if edge_filter not in _EDGE_FILTERS:
        raise ValueError(
            f"Invalid edge_filter '{edge_filter}'. Options: {list(_EDGE_FILTERS.keys())}"
        )
    part = get_part(part_id)
    selector = _EDGE_FILTERS[edge_filter]
    edges = selector(part) if selector else part.edges()
    if not edges:
        raise ValueError(f"No edges found matching filter '{edge_filter}'.")
    result = b123d_fillet(edges, radius=radius)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "fillet",
        "radius_mm": radius,
        "edge_filter": edge_filter,
        "edges_filleted": len(edges),
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def chamfer_edges(
    part_id: str,
    length: float,
    edge_filter: str = "all",
) -> dict[str, Any]:
    """Apply chamfer (bevel) to edges of a part.

    Args:
        part_id: The part to modify.
        length: Chamfer length in mm.
        edge_filter: Which edges to chamfer. Same options as fillet_edges.

    Returns:
        Dict with new part_id for the chamfered part.
    """
    if edge_filter not in _EDGE_FILTERS:
        raise ValueError(
            f"Invalid edge_filter '{edge_filter}'. Options: {list(_EDGE_FILTERS.keys())}"
        )
    part = get_part(part_id)
    selector = _EDGE_FILTERS[edge_filter]
    edges = selector(part) if selector else part.edges()
    if not edges:
        raise ValueError(f"No edges found matching filter '{edge_filter}'.")
    result = b123d_chamfer(edges, length=length)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "chamfer",
        "length_mm": length,
        "edge_filter": edge_filter,
        "edges_chamfered": len(edges),
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


# ---------------------------------------------------------------------------
# Phase 2: Advanced shape operations
# ---------------------------------------------------------------------------


def extrude_sketch(
    part_id: str,
    amount: float,
    taper: float = 0.0,
    both: bool = False,
) -> dict[str, Any]:
    """Extrude a 2D sketch face into a 3D solid.

    Args:
        part_id: The 2D sketch/face part to extrude.
        amount: Extrusion distance in mm (positive = along normal).
        taper: Taper/draft angle in degrees (0 = straight extrusion).
        both: If True, extrude in both directions (amount/2 each way).

    Returns:
        Dict with new part_id for the extruded solid.
    """
    sketch = get_part(part_id)
    result = b123d_extrude(sketch, amount=amount, taper=taper, both=both)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "extrude",
        "amount_mm": amount,
        "taper_degrees": taper,
        "both": both,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def revolve_sketch(
    part_id: str,
    axis: str = "Y",
    arc: float = 360.0,
) -> dict[str, Any]:
    """Revolve a 2D sketch face around an axis to create a solid of revolution.

    The sketch should be offset from the revolution axis to create a
    non-zero volume. For example, a rectangle offset from the Y axis
    revolved around Y creates a tube/ring.

    Args:
        part_id: The 2D sketch/face part to revolve.
        axis: Revolution axis — "X", "Y", or "Z".
        arc: Revolution angle in degrees (360 = full revolution).

    Returns:
        Dict with new part_id for the revolved solid.
    """
    sketch = get_part(part_id)
    axis_map = {"X": Axis.X, "Y": Axis.Y, "Z": Axis.Z}
    if axis.upper() not in axis_map:
        raise ValueError(f"Invalid axis '{axis}'. Use 'X', 'Y', or 'Z'.")
    result = b123d_revolve(sketch, axis=axis_map[axis.upper()], revolution_arc=arc)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "revolve",
        "axis": axis.upper(),
        "arc_degrees": arc,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def loft_sketches(
    part_ids: list[str],
    ruled: bool = False,
) -> dict[str, Any]:
    """Create a solid by lofting between two or more cross-section profiles.

    Profiles should be 2D sketch faces positioned at different locations
    (typically different Z heights). The loft creates smooth or ruled
    transitions between them.

    Args:
        part_ids: List of part_ids for the cross-section profiles (min 2).
        ruled: If True, use straight ruled transitions. If False, smooth.

    Returns:
        Dict with new part_id for the lofted solid.
    """
    if len(part_ids) < 2:
        raise ValueError("Loft requires at least 2 profiles.")
    sections = [get_part(pid) for pid in part_ids]
    result = b123d_loft(sections, ruled=ruled)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "loft",
        "profile_count": len(part_ids),
        "ruled": ruled,
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def sweep_sketch(
    profile_part_id: str,
    path_part_id: str,
) -> dict[str, Any]:
    """Sweep a 2D profile along a path to create a solid.

    The profile (a 2D sketch face) is swept along the path (an edge/wire)
    to generate a 3D solid.

    Args:
        profile_part_id: The 2D sketch/face to sweep.
        path_part_id: The path edge/wire to sweep along.

    Returns:
        Dict with new part_id for the swept solid.
    """
    profile = get_part(profile_part_id)
    path = get_part(path_part_id)
    result = b123d_sweep(profile, path=path)
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "sweep",
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def split_part(
    part_id: str,
    plane: str = "XZ",
    keep: str = "top",
) -> dict[str, Any]:
    """Split a part with a cutting plane, keeping one half.

    Args:
        part_id: The part to split.
        plane: Cutting plane — "XY", "XZ", or "YZ".
        keep: Which half to keep — "top" or "bottom".
            - "top": Keep the half on the positive side of the plane normal.
            - "bottom": Keep the half on the negative side.

    Returns:
        Dict with new part_id for the kept half.
    """
    part = get_part(part_id)
    plane_map = {"XY": Plane.XY, "XZ": Plane.XZ, "YZ": Plane.YZ}
    keep_map = {"top": Keep.TOP, "bottom": Keep.BOTTOM}
    if plane.upper() not in plane_map:
        raise ValueError(f"Invalid plane '{plane}'. Use 'XY', 'XZ', or 'YZ'.")
    if keep.lower() not in keep_map:
        raise ValueError(f"Invalid keep '{keep}'. Use 'top' or 'bottom'.")
    result = b123d_split(
        part,
        bisect_by=plane_map[plane.upper()],
        keep=keep_map[keep.lower()],
    )
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "split",
        "plane": plane.upper(),
        "keep": keep.lower(),
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


# ---------------------------------------------------------------------------
# Phase 2: Hole & fastener tools
# ---------------------------------------------------------------------------


def add_hole(
    part_id: str,
    radius: float,
    depth: float,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
    direction: str = "Z-",
) -> dict[str, Any]:
    """Drill a cylindrical hole into a part.

    Creates a cylinder at the specified position and subtracts it from
    the part. This is a convenience tool — equivalent to creating a
    cylinder and using boolean_subtract.

    Args:
        part_id: The part to drill into.
        radius: Hole radius in mm.
        depth: Hole depth in mm.
        x: Hole center X position in mm.
        y: Hole center Y position in mm.
        z: Hole center Z position in mm (top of hole).
        direction: Drill direction — "Z-" (down), "Z+" (up),
            "X-", "X+", "Y-", "Y+".

    Returns:
        Dict with new part_id for the part with hole.
    """
    part = get_part(part_id)
    dir_map = {
        "Z-": (0, 0, -1),
        "Z+": (0, 0, 1),
        "X-": (-1, 0, 0),
        "X+": (1, 0, 0),
        "Y-": (0, -1, 0),
        "Y+": (0, 1, 0),
    }
    if direction.upper() not in dir_map:
        raise ValueError(
            f"Invalid direction '{direction}'. Options: {list(dir_map.keys())}"
        )
    dx, dy, dz = dir_map[direction.upper()]
    cx = x + dx * depth / 2
    cy = y + dy * depth / 2
    cz = z + dz * depth / 2

    # Determine rotation to align cylinder with the hole direction
    if direction.upper() in ("Z-", "Z+"):
        hole_cyl = Pos(cx, cy, cz) * Cylinder(radius, depth)
    elif direction.upper() in ("X-", "X+"):
        hole_cyl = Pos(cx, cy, cz) * Rot(0, 90, 0) * Cylinder(radius, depth)
    else:
        hole_cyl = Pos(cx, cy, cz) * Rot(90, 0, 0) * Cylinder(radius, depth)

    result = part - hole_cyl
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "hole",
        "radius_mm": radius,
        "depth_mm": depth,
        "position": {"x": x, "y": y, "z": z},
        "direction": direction.upper(),
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def add_counterbore_hole(
    part_id: str,
    hole_radius: float,
    hole_depth: float,
    cb_radius: float,
    cb_depth: float,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Add a counterbore hole (stepped hole for socket head cap screws).

    The counterbore is a wider, shallower hole at the top of a narrower,
    deeper through hole. Drills downward from (x, y, z) in the -Z direction.

    Args:
        part_id: The part to drill into.
        hole_radius: Main hole radius in mm.
        hole_depth: Main hole depth in mm.
        cb_radius: Counterbore (wider) radius in mm.
        cb_depth: Counterbore depth in mm.
        x: Hole center X position in mm.
        y: Hole center Y position in mm.
        z: Hole top Z position in mm.

    Returns:
        Dict with new part_id.
    """
    part = get_part(part_id)
    # Main through-hole
    main_hole = Pos(x, y, z - hole_depth / 2) * Cylinder(hole_radius, hole_depth)
    # Counterbore (wider, at top)
    cb = Pos(x, y, z - cb_depth / 2) * Cylinder(cb_radius, cb_depth)
    result = part - main_hole - cb
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "counterbore_hole",
        "hole_radius_mm": hole_radius,
        "hole_depth_mm": hole_depth,
        "counterbore_radius_mm": cb_radius,
        "counterbore_depth_mm": cb_depth,
        "position": {"x": x, "y": y, "z": z},
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }


def add_slot(
    part_id: str,
    length: float,
    width: float,
    depth: float,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
    direction: str = "X",
) -> dict[str, Any]:
    """Cut a rectangular slot (channel) into a part.

    Args:
        part_id: The part to cut into.
        length: Slot length in mm.
        width: Slot width in mm.
        depth: Slot depth in mm.
        x: Slot center X position in mm.
        y: Slot center Y position in mm.
        z: Slot top Z position in mm.
        direction: Slot runs along this axis — "X" or "Y".

    Returns:
        Dict with new part_id.
    """
    from build123d import Box
    part = get_part(part_id)
    if direction.upper() == "X":
        slot_tool = Pos(x, y, z - depth / 2) * Box(length, width, depth)
    elif direction.upper() == "Y":
        slot_tool = Pos(x, y, z - depth / 2) * Box(width, length, depth)
    else:
        raise ValueError(f"Invalid direction '{direction}'. Use 'X' or 'Y'.")
    result = part - slot_tool
    new_id = register_part(result)
    return {
        "part_id": new_id,
        "operation": "slot",
        "dimensions": {"length": length, "width": width, "depth": depth},
        "position": {"x": x, "y": y, "z": z},
        "direction": direction.upper(),
        "volume_mm3": round(result.volume, 4),
        "bounding_box": get_bbox_dict(result),
    }
