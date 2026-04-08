"""B-10 MCP Server — Universal CAD Engine for AI Agents.

This is the main entry point. It registers all tools, resources, and
prompts with FastMCP and starts the server.
"""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from b10.core import clear_all_parts, get_bbox_dict, get_part, list_all_parts
from b10.core.primitives import (
    create_box,
    create_cone,
    create_cylinder,
    create_sphere,
    create_torus,
    create_wedge,
)
from b10.core.operations import (
    boolean_intersect,
    boolean_subtract,
    boolean_union,
    shell,
    shell_open,
)
from b10.core.transforms import (
    copy_part,
    mirror,
    move,
    rotate,
    scale_part,
)
from b10.export.step import export_step
from b10.export.stl import export_stl
from b10.utils.workspace import list_files

# ---------------------------------------------------------------------------
# Server instance
# ---------------------------------------------------------------------------

mcp = FastMCP(
    name="B-10 CAD Engine",
    instructions=(
        "B-10 is a universal CAD engine for designing production-ready "
        "3D-printable parts. All dimensions are in millimeters. "
        "Every tool that creates or modifies geometry returns a part_id "
        "that you must use in subsequent operations. "
        "Typical workflow: create primitives → apply booleans/transforms "
        "→ export as STEP or STL."
    ),
)

# ---------------------------------------------------------------------------
# Primitive tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_create_box(
    length: float, width: float, height: float, centered: bool = True
) -> dict[str, Any]:
    """Create a rectangular box.

    Args:
        length: Length along X axis in mm.
        width: Width along Y axis in mm.
        height: Height along Z axis in mm.
        centered: If True, center at origin. If False, corner at origin.
    """
    return create_box(length, width, height, centered)


@mcp.tool()
def b10_create_cylinder(
    radius: float, height: float, centered: bool = True
) -> dict[str, Any]:
    """Create a cylinder aligned along the Z axis.

    Args:
        radius: Radius in mm.
        height: Height along Z axis in mm.
        centered: If True, center at origin. If False, base at Z=0.
    """
    return create_cylinder(radius, height, centered)


@mcp.tool()
def b10_create_sphere(radius: float) -> dict[str, Any]:
    """Create a sphere centered at the origin.

    Args:
        radius: Radius in mm.
    """
    return create_sphere(radius)


@mcp.tool()
def b10_create_cone(
    bottom_radius: float,
    top_radius: float,
    height: float,
    centered: bool = True,
) -> dict[str, Any]:
    """Create a cone or frustum (truncated cone).

    Args:
        bottom_radius: Bottom face radius in mm.
        top_radius: Top face radius in mm. Use 0 for a pointed cone.
        height: Height along Z axis in mm.
        centered: If True, center at origin. If False, base at Z=0.
    """
    return create_cone(bottom_radius, top_radius, height, centered)


@mcp.tool()
def b10_create_torus(
    major_radius: float, minor_radius: float
) -> dict[str, Any]:
    """Create a torus (donut shape) centered at the origin.

    Args:
        major_radius: Distance from center of torus to center of tube in mm.
        minor_radius: Radius of the tube in mm.
    """
    return create_torus(major_radius, minor_radius)


@mcp.tool()
def b10_create_wedge(
    length: float, width: float, height: float, centered: bool = True
) -> dict[str, Any]:
    """Create a wedge (ramp shape). Slopes from full height to zero along X.

    Args:
        length: Length along X axis in mm.
        width: Width along Y axis in mm.
        height: Maximum height along Z axis in mm.
        centered: If True, center at origin. If False, corner at origin.
    """
    return create_wedge(length, width, height, centered)


# ---------------------------------------------------------------------------
# Boolean operation tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_boolean_union(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Fuse (union) two parts into a single solid.

    Args:
        part_id_a: First part.
        part_id_b: Second part to merge with the first.
    """
    return boolean_union(part_id_a, part_id_b)


@mcp.tool()
def b10_boolean_subtract(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Subtract part B from part A (cut B out of A).

    Use this to create holes, pockets, slots, and cutouts.

    Args:
        part_id_a: The base part to cut from.
        part_id_b: The tool part to subtract (material to remove).
    """
    return boolean_subtract(part_id_a, part_id_b)


@mcp.tool()
def b10_boolean_intersect(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Keep only the overlapping volume of two parts.

    Args:
        part_id_a: First part.
        part_id_b: Second part.
    """
    return boolean_intersect(part_id_a, part_id_b)


@mcp.tool()
def b10_shell(part_id: str, thickness: float) -> dict[str, Any]:
    """Hollow out a solid, leaving thin walls. Top face is removed (open top).

    Args:
        part_id: The solid part to hollow.
        thickness: Wall thickness in mm.
    """
    return shell(part_id, thickness)


@mcp.tool()
def b10_shell_open(
    part_id: str, thickness: float, open_face: str = "top"
) -> dict[str, Any]:
    """Hollow out a solid with a specific face removed.

    Args:
        part_id: The solid part to hollow.
        thickness: Wall thickness in mm.
        open_face: Which face to remove: "top", "bottom", "front", "back",
            "right", "left", or "none" (fully closed shell).
    """
    return shell_open(part_id, thickness, open_face)


# ---------------------------------------------------------------------------
# Transform tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_move(
    part_id: str, x: float = 0.0, y: float = 0.0, z: float = 0.0
) -> dict[str, Any]:
    """Move (translate) a part by the given offset in mm.

    Args:
        part_id: The part to move.
        x: Translation along X axis in mm.
        y: Translation along Y axis in mm.
        z: Translation along Z axis in mm.
    """
    return move(part_id, x, y, z)


@mcp.tool()
def b10_rotate(
    part_id: str, axis: str = "Z", angle: float = 90.0
) -> dict[str, Any]:
    """Rotate a part around an axis through the origin.

    Args:
        part_id: The part to rotate.
        axis: Rotation axis — "X", "Y", or "Z".
        angle: Rotation angle in degrees (positive = counter-clockwise).
    """
    return rotate(part_id, axis, angle)


@mcp.tool()
def b10_scale(part_id: str, factor: float) -> dict[str, Any]:
    """Scale a part uniformly by the given factor.

    Args:
        part_id: The part to scale.
        factor: Scale factor (2.0 = double size, 0.5 = half size).
    """
    return scale_part(part_id, factor)


@mcp.tool()
def b10_mirror(part_id: str, plane: str = "YZ") -> dict[str, Any]:
    """Mirror a part across a plane through the origin.

    Args:
        part_id: The part to mirror.
        plane: Mirror plane — "XY" (flip Z), "XZ" (flip Y), or "YZ" (flip X).
    """
    return mirror(part_id, plane)


@mcp.tool()
def b10_copy(part_id: str) -> dict[str, Any]:
    """Create an independent copy (duplicate) of a part.

    Args:
        part_id: The part to duplicate.
    """
    return copy_part(part_id)


# ---------------------------------------------------------------------------
# Export tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_export_step(part_id: str, filename: str) -> dict[str, Any]:
    """Export a part as a STEP file for CAD interchange.

    STEP preserves exact geometry and can be imported into SolidWorks,
    Fusion 360, FreeCAD, and other professional CAD software.

    Args:
        part_id: The part to export.
        filename: Output filename (e.g., 'my_part.step').
    """
    return export_step(part_id, filename)


@mcp.tool()
def b10_export_stl(
    part_id: str,
    filename: str,
    tolerance: float = 0.01,
    angular_tolerance: float = 0.1,
) -> dict[str, Any]:
    """Export a part as an STL file for 3D printing.

    STL is supported by all 3D printing slicers (PrusaSlicer, Cura,
    BambuStudio, etc.).

    Args:
        part_id: The part to export.
        filename: Output filename (e.g., 'my_part.stl').
        tolerance: Linear mesh tolerance in mm. Smaller = finer mesh.
        angular_tolerance: Angular tolerance in degrees. Smaller = smoother curves.
    """
    return export_stl(part_id, filename, tolerance, angular_tolerance)


# ---------------------------------------------------------------------------
# Session management tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_get_part_info(part_id: str) -> dict[str, Any]:
    """Get detailed information about a part.

    Returns dimensions, volume, surface area, and bounding box.

    Args:
        part_id: The part to inspect.
    """
    part = get_part(part_id)
    info: dict[str, Any] = {
        "part_id": part_id,
        "volume_mm3": round(part.volume, 4),
        "bounding_box": get_bbox_dict(part),
    }
    try:
        info["surface_area_mm2"] = round(part.area, 4)
    except Exception:
        info["surface_area_mm2"] = None
    try:
        com = part.center()
        info["center_of_mass"] = (round(com.X, 4), round(com.Y, 4), round(com.Z, 4))
    except Exception:
        info["center_of_mass"] = None
    try:
        info["face_count"] = len(part.faces())
        info["edge_count"] = len(part.edges())
    except Exception:
        info["face_count"] = None
        info["edge_count"] = None
    return info


@mcp.tool()
def b10_list_parts() -> dict[str, Any]:
    """List all parts currently in the design session.

    Returns a list of all registered parts with their IDs, volumes,
    and bounding boxes.
    """
    parts = list_all_parts()
    return {
        "part_count": len(parts),
        "parts": parts,
    }


@mcp.tool()
def b10_clear_session() -> dict[str, Any]:
    """Clear all parts from the current design session.

    This removes all registered parts. Use this to start a fresh design.
    """
    count = clear_all_parts()
    return {
        "cleared_count": count,
        "message": f"Session cleared. Removed {count} part(s).",
    }


@mcp.tool()
def b10_list_exports() -> dict[str, Any]:
    """List all exported files in the B-10 workspace directory.

    Returns a list of files with names, paths, sizes, and extensions.
    """
    files = list_files()
    return {
        "file_count": len(files),
        "files": files,
    }


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Start the B-10 MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
