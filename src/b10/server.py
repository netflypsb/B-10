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
    # Phase 2
    add_counterbore_hole,
    add_hole,
    add_slot,
    chamfer_edges,
    extrude_sketch,
    fillet_edges,
    loft_sketches,
    revolve_sketch,
    split_part,
    sweep_sketch,
)
from b10.core.transforms import (
    copy_part,
    mirror,
    move,
    rotate,
    scale_part,
    # Phase 2
    circular_pattern,
    linear_pattern,
    mirror_pattern,
    rectangular_pattern,
)
from b10.core.sketches import (
    sketch_circle,
    sketch_polygon,
    sketch_rectangle,
    sketch_regular_polygon,
    sketch_rounded_rectangle,
    sketch_slot,
    sketch_text,
)
from b10.core.assembly import (
    add_to_assembly,
    clear_assemblies,
    create_assembly,
    export_assembly_step,
    list_assembly_parts,
)
from b10.core.query import (
    check_interference,
    get_cross_section,
    get_edges,
    get_faces,
    measure_distance,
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
# Phase 2: Sketch tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_sketch_rectangle(
    width: float,
    height: float,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D rectangular sketch on the specified plane.

    Sketches are used as inputs for extrude, revolve, loft, and sweep.

    Args:
        width: Width in mm.
        height: Height in mm.
        plane: Working plane — "XY"/"top", "XZ"/"front", "YZ"/"right".
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.
    """
    return sketch_rectangle(width, height, plane, x, y, z)


@mcp.tool()
def b10_sketch_circle(
    radius: float,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D circle sketch on the specified plane.

    Args:
        radius: Circle radius in mm.
        plane: Working plane — "XY"/"top", "XZ"/"front", "YZ"/"right".
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.
    """
    return sketch_circle(radius, plane, x, y, z)


@mcp.tool()
def b10_sketch_polygon(
    points: list[list[float]],
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D polygon sketch from vertex points.

    Points are [x, y] coordinate pairs. The polygon is closed automatically.

    Args:
        points: List of [x, y] pairs in mm, e.g. [[0,0],[10,0],[5,10]].
        plane: Working plane.
        x: Position offset X in mm.
        y: Position offset Y in mm.
        z: Position offset Z in mm.
    """
    return sketch_polygon(points, plane, x, y, z)


@mcp.tool()
def b10_sketch_rounded_rectangle(
    width: float,
    height: float,
    corner_radius: float,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D rounded rectangle sketch.

    Args:
        width: Width in mm.
        height: Height in mm.
        corner_radius: Corner radius in mm.
        plane: Working plane.
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.
    """
    return sketch_rounded_rectangle(width, height, corner_radius, plane, x, y, z)


@mcp.tool()
def b10_sketch_slot(
    length: float,
    width: float,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D slot (oblong/stadium) sketch.

    A slot is a rectangle with semicircular ends.

    Args:
        length: Overall length in mm (including rounded ends).
        width: Width in mm.
        plane: Working plane.
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.
    """
    return sketch_slot(length, width, plane, x, y, z)


@mcp.tool()
def b10_sketch_text(
    text: str,
    font_size: float,
    font: str = "Arial",
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D text outline sketch that can be extruded into 3D.

    Args:
        text: The text string to create.
        font_size: Font size in mm.
        font: Font name (e.g., "Arial", "Courier").
        plane: Working plane.
        x: Position X in mm.
        y: Position Y in mm.
        z: Position Z in mm.
    """
    return sketch_text(text, font_size, font, plane, x, y, z)


@mcp.tool()
def b10_sketch_regular_polygon(
    radius: float,
    side_count: int,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a regular polygon sketch (hexagon, octagon, etc.).

    Args:
        radius: Circumscribed circle radius in mm.
        side_count: Number of sides (3=triangle, 6=hexagon, 8=octagon).
        plane: Working plane.
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.
    """
    return sketch_regular_polygon(radius, side_count, plane, x, y, z)


# ---------------------------------------------------------------------------
# Phase 2: Edge modification tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_fillet(
    part_id: str, radius: float, edge_filter: str = "all"
) -> dict[str, Any]:
    """Round edges of a part with a fillet.

    Args:
        part_id: The part to modify.
        radius: Fillet radius in mm.
        edge_filter: Which edges — "all", "top", "bottom", "vertical",
            "front", "back", "left", "right", "longest", "shortest".
    """
    return fillet_edges(part_id, radius, edge_filter)


@mcp.tool()
def b10_chamfer(
    part_id: str, length: float, edge_filter: str = "all"
) -> dict[str, Any]:
    """Bevel edges of a part with a chamfer.

    Args:
        part_id: The part to modify.
        length: Chamfer length in mm.
        edge_filter: Which edges — "all", "top", "bottom", "vertical",
            "front", "back", "left", "right", "longest", "shortest".
    """
    return chamfer_edges(part_id, length, edge_filter)


# ---------------------------------------------------------------------------
# Phase 2: Advanced shape operation tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_extrude(
    part_id: str,
    amount: float,
    taper: float = 0.0,
    both: bool = False,
) -> dict[str, Any]:
    """Extrude a 2D sketch into a 3D solid.

    Args:
        part_id: The 2D sketch part to extrude.
        amount: Extrusion distance in mm.
        taper: Taper/draft angle in degrees (0 = straight).
        both: If True, extrude in both directions.
    """
    return extrude_sketch(part_id, amount, taper, both)


@mcp.tool()
def b10_revolve(
    part_id: str, axis: str = "Y", arc: float = 360.0
) -> dict[str, Any]:
    """Revolve a 2D sketch around an axis to create a solid of revolution.

    The sketch should be offset from the axis. For example, a rectangle
    at X=10 revolved around Y creates a ring.

    Args:
        part_id: The 2D sketch part to revolve.
        axis: Revolution axis — "X", "Y", or "Z".
        arc: Revolution angle in degrees (360 = full revolution).
    """
    return revolve_sketch(part_id, axis, arc)


@mcp.tool()
def b10_loft(
    part_ids: list[str], ruled: bool = False
) -> dict[str, Any]:
    """Create a solid by lofting between cross-section profiles.

    Profiles should be 2D sketches at different positions (e.g., different
    Z heights). Minimum 2 profiles required.

    Args:
        part_ids: List of 2D sketch part_ids (at least 2).
        ruled: If True, straight transitions. If False, smooth.
    """
    return loft_sketches(part_ids, ruled)


@mcp.tool()
def b10_sweep(
    profile_part_id: str, path_part_id: str
) -> dict[str, Any]:
    """Sweep a 2D profile along a path to create a solid.

    Args:
        profile_part_id: The 2D sketch face to sweep.
        path_part_id: The path (edge/wire) to sweep along.
    """
    return sweep_sketch(profile_part_id, path_part_id)


@mcp.tool()
def b10_split(
    part_id: str, plane: str = "XZ", keep: str = "top"
) -> dict[str, Any]:
    """Split a part with a cutting plane, keeping one half.

    Args:
        part_id: The part to split.
        plane: Cutting plane — "XY", "XZ", or "YZ".
        keep: Which half to keep — "top" or "bottom".
    """
    return split_part(part_id, plane, keep)


# ---------------------------------------------------------------------------
# Phase 2: Hole & fastener tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_add_hole(
    part_id: str,
    radius: float,
    depth: float,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
    direction: str = "Z-",
) -> dict[str, Any]:
    """Drill a cylindrical hole into a part.

    Args:
        part_id: The part to drill into.
        radius: Hole radius in mm.
        depth: Hole depth in mm.
        x: Hole center X position in mm.
        y: Hole center Y position in mm.
        z: Hole top Z position in mm.
        direction: Drill direction — "Z-", "Z+", "X-", "X+", "Y-", "Y+".
    """
    return add_hole(part_id, radius, depth, x, y, z, direction)


@mcp.tool()
def b10_add_counterbore_hole(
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

    Drills downward from (x, y, z) in the -Z direction.

    Args:
        part_id: The part to drill into.
        hole_radius: Main hole radius in mm.
        hole_depth: Main hole depth in mm.
        cb_radius: Counterbore (wider) radius in mm.
        cb_depth: Counterbore depth in mm.
        x: Hole center X position in mm.
        y: Hole center Y position in mm.
        z: Hole top Z position in mm.
    """
    return add_counterbore_hole(
        part_id, hole_radius, hole_depth, cb_radius, cb_depth, x, y, z
    )


@mcp.tool()
def b10_add_slot(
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
        x: Slot center X in mm.
        y: Slot center Y in mm.
        z: Slot top Z in mm.
        direction: Slot runs along this axis — "X" or "Y".
    """
    return add_slot(part_id, length, width, depth, x, y, z, direction)


# ---------------------------------------------------------------------------
# Phase 2: Pattern tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_linear_pattern(
    part_id: str,
    direction: str = "X",
    spacing: float = 10.0,
    count: int = 3,
) -> dict[str, Any]:
    """Repeat a part in a straight line.

    Args:
        part_id: The part to pattern.
        direction: Axis — "X", "Y", or "Z".
        spacing: Distance between centers in mm.
        count: Total number of copies (including original).
    """
    return linear_pattern(part_id, direction, spacing, count)


@mcp.tool()
def b10_rectangular_pattern(
    part_id: str,
    x_spacing: float = 10.0,
    y_spacing: float = 10.0,
    x_count: int = 3,
    y_count: int = 3,
) -> dict[str, Any]:
    """Repeat a part in a rectangular grid on the XY plane.

    Args:
        part_id: The part to pattern.
        x_spacing: Spacing along X in mm.
        y_spacing: Spacing along Y in mm.
        x_count: Number of columns along X.
        y_count: Number of rows along Y.
    """
    return rectangular_pattern(part_id, x_spacing, y_spacing, x_count, y_count)


@mcp.tool()
def b10_circular_pattern(
    part_id: str,
    count: int,
    radius: float = 0.0,
    axis: str = "Z",
    full_angle: float = 360.0,
) -> dict[str, Any]:
    """Repeat a part in a circular arrangement around an axis.

    Args:
        part_id: The part to pattern.
        count: Number of copies (including original).
        radius: Distance from center axis in mm (0 = rotate in place).
        axis: Rotation axis — "X", "Y", or "Z".
        full_angle: Total angle span in degrees (360 = full circle).
    """
    return circular_pattern(part_id, count, radius, axis, full_angle)


@mcp.tool()
def b10_mirror_pattern(
    part_id: str, plane: str = "YZ"
) -> dict[str, Any]:
    """Mirror a part and fuse it with the original (symmetric design).

    Args:
        part_id: The part to mirror-pattern.
        plane: Mirror plane — "XY", "XZ", or "YZ".
    """
    return mirror_pattern(part_id, plane)


# ---------------------------------------------------------------------------
# Phase 2: Assembly tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_create_assembly(name: str) -> dict[str, Any]:
    """Create a new empty assembly to group multiple parts.

    Args:
        name: Human-readable assembly name.
    """
    return create_assembly(name)


@mcp.tool()
def b10_add_to_assembly(
    assembly_id: str,
    part_id: str,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
    rx: float = 0.0,
    ry: float = 0.0,
    rz: float = 0.0,
    label: str = "",
) -> dict[str, Any]:
    """Add a part to an assembly at a specific position and orientation.

    Args:
        assembly_id: The assembly to add to.
        part_id: The part to add.
        x: X position in mm.
        y: Y position in mm.
        z: Z position in mm.
        rx: Rotation around X in degrees.
        ry: Rotation around Y in degrees.
        rz: Rotation around Z in degrees.
        label: Optional label for this component.
    """
    return add_to_assembly(assembly_id, part_id, x, y, z, rx, ry, rz, label)


@mcp.tool()
def b10_list_assembly_parts(assembly_id: str) -> dict[str, Any]:
    """List all parts in an assembly with their positions.

    Args:
        assembly_id: The assembly to inspect.
    """
    return list_assembly_parts(assembly_id)


@mcp.tool()
def b10_export_assembly_step(
    assembly_id: str, filename: str
) -> dict[str, Any]:
    """Export a full assembly as a single STEP file.

    Args:
        assembly_id: The assembly to export.
        filename: Output filename (e.g., 'my_assembly.step').
    """
    return export_assembly_step(assembly_id, filename)


# ---------------------------------------------------------------------------
# Phase 2: Query & inspection tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_get_faces(part_id: str) -> dict[str, Any]:
    """List all faces of a part with area, center, normal, and geometry type.

    Args:
        part_id: The part to inspect.
    """
    return get_faces(part_id)


@mcp.tool()
def b10_get_edges(part_id: str) -> dict[str, Any]:
    """List all edges of a part with length, center, and geometry type.

    Args:
        part_id: The part to inspect.
    """
    return get_edges(part_id)


@mcp.tool()
def b10_measure_distance(
    part_id_a: str, part_id_b: str
) -> dict[str, Any]:
    """Measure the minimum distance between two parts.

    Args:
        part_id_a: First part.
        part_id_b: Second part.
    """
    return measure_distance(part_id_a, part_id_b)


@mcp.tool()
def b10_check_interference(
    part_id_a: str, part_id_b: str
) -> dict[str, Any]:
    """Check if two parts overlap (interfere).

    Args:
        part_id_a: First part.
        part_id_b: Second part.
    """
    return check_interference(part_id_a, part_id_b)


@mcp.tool()
def b10_get_cross_section(
    part_id: str, plane: str = "XY", offset: float = 0.0
) -> dict[str, Any]:
    """Get a 2D cross-section of a part at a specified plane.

    Args:
        part_id: The part to section.
        plane: Cutting plane — "XY", "XZ", or "YZ".
        offset: Offset from origin along the plane normal in mm.
    """
    return get_cross_section(part_id, plane, offset)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Start the B-10 MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
