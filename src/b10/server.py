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
from b10.export.threemf import export_3mf, export_3mf_assembly
from b10.utils.workspace import list_files
from b10.skills.loader import SkillLoader
from b10.validation.mesh_check import (
    check_manifold,
    check_normals,
    check_watertight,
    fill_holes,
    fix_normals,
    get_mesh_stats,
    remove_degenerate,
    repair_mesh,
    simplify_mesh,
)
from b10.validation.wall_thickness import check_wall_thickness, get_thickness_map
from b10.validation.overhang import (
    check_overhangs,
    estimate_support_volume,
    suggest_orientation,
)
from b10.validation.build_volume import (
    check_build_volume,
    list_printer_profiles,
    suggest_scaling,
    suggest_splitting,
)
from b10.validation.printability import validate_printability, get_print_report
from b10.prompts.templates import (
    design_part as design_part_prompt,
    design_enclosure as design_enclosure_prompt,
    validate_model as validate_model_prompt,
    optimize_for_print as optimize_for_print_prompt,
    design_from_reference as design_from_reference_prompt,
)
from b10.resources.materials import (
    MATERIALS,
    compare_materials,
    get_material,
    get_materials_by_technology,
    list_materials,
)
from b10.resources.patterns import PATTERNS, get_pattern, list_patterns
from b10.resources.standards import (
    BEARINGS,
    PIPES,
    PORTS,
    SCREWS,
    get_bearing,
    get_pipe,
    get_port,
    get_screw,
)
from b10.export.preview import render_cross_section, render_orthographic, render_preview
from b10.core.session import (
    clear_session,
    duplicate_part,
    get_session_summary,
    list_parts,
    rename_part,
    undo_last,
)
from b10.core.errors import wrap_geometry_error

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
        "→ export as STEP or STL. "
        "Use list_skills / load_skill to activate domain-specific skill packs."
    ),
)

# Global skill loader
_skill_loader = SkillLoader()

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
# Phase 4: Validation & mesh tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_check_watertight(part_id: str) -> dict[str, Any]:
    """Check if a part's mesh is watertight (closed, no holes).

    A watertight mesh is required for 3D printing.

    Args:
        part_id: The part to check.
    """
    return check_watertight(part_id)


@mcp.tool()
def b10_check_manifold(part_id: str) -> dict[str, Any]:
    """Verify mesh is manifold (no degenerate geometry).

    Args:
        part_id: The part to check.
    """
    return check_manifold(part_id)


@mcp.tool()
def b10_check_normals(part_id: str) -> dict[str, Any]:
    """Verify face normals are consistent (outward-facing).

    Args:
        part_id: The part to check.
    """
    return check_normals(part_id)


@mcp.tool()
def b10_get_mesh_stats(part_id: str) -> dict[str, Any]:
    """Get mesh statistics: face count, vertex count, volume, surface area.

    Args:
        part_id: The part to analyze.
    """
    return get_mesh_stats(part_id)


@mcp.tool()
def b10_repair_mesh(part_id: str) -> dict[str, Any]:
    """Auto-repair common mesh issues (holes, normals, degenerate faces).

    Returns a new part with the repaired mesh.

    Args:
        part_id: The part to repair.
    """
    return repair_mesh(part_id)


@mcp.tool()
def b10_fill_holes(part_id: str) -> dict[str, Any]:
    """Close holes in a mesh.

    Args:
        part_id: The part to repair.
    """
    return fill_holes(part_id)


@mcp.tool()
def b10_fix_normals(part_id: str) -> dict[str, Any]:
    """Make all face normals consistent (outward-facing).

    Args:
        part_id: The part to repair.
    """
    return fix_normals(part_id)


@mcp.tool()
def b10_remove_degenerate(part_id: str) -> dict[str, Any]:
    """Remove zero-area (degenerate) faces from mesh.

    Args:
        part_id: The part to repair.
    """
    return remove_degenerate(part_id)


@mcp.tool()
def b10_simplify_mesh(part_id: str, target_faces: int = 1000) -> dict[str, Any]:
    """Reduce mesh face count while preserving shape.

    Args:
        part_id: The part to simplify.
        target_faces: Target number of faces.
    """
    return simplify_mesh(part_id, target_faces)


@mcp.tool()
def b10_check_wall_thickness(
    part_id: str,
    min_thickness: float | None = None,
    technology: str = "FDM",
    sample_points: int = 500,
) -> dict[str, Any]:
    """Analyze wall thickness and flag areas below minimum.

    Args:
        part_id: Part to analyze.
        min_thickness: Minimum acceptable thickness in mm (None=tech default).
        technology: Printing technology (FDM, SLA, SLS, DMLS, SLM, MJF).
        sample_points: Number of surface sample points.
    """
    return check_wall_thickness(part_id, min_thickness, technology, sample_points)


@mcp.tool()
def b10_get_thickness_map(
    part_id: str, sample_points: int = 200
) -> dict[str, Any]:
    """Sample wall thickness at many points and return distribution.

    Args:
        part_id: Part to analyze.
        sample_points: Number of sample points.
    """
    return get_thickness_map(part_id, sample_points)


@mcp.tool()
def b10_check_overhangs(
    part_id: str, max_angle: float = 45.0, print_direction: str = "Z"
) -> dict[str, Any]:
    """Identify faces that overhang beyond the safe angle.

    Args:
        part_id: Part to analyze.
        max_angle: Maximum unsupported overhang angle in degrees.
        print_direction: Build direction axis (X, Y, or Z).
    """
    return check_overhangs(part_id, max_angle, print_direction)


@mcp.tool()
def b10_estimate_support_volume(
    part_id: str, max_angle: float = 45.0, print_direction: str = "Z"
) -> dict[str, Any]:
    """Estimate the volume of support material needed.

    Args:
        part_id: Part to analyze.
        max_angle: Max unsupported overhang angle.
        print_direction: Build direction axis.
    """
    return estimate_support_volume(part_id, max_angle, print_direction)


@mcp.tool()
def b10_suggest_orientation(part_id: str) -> dict[str, Any]:
    """Suggest optimal print orientation to minimize supports.

    Tests X, Y, Z build directions and recommends the best one.

    Args:
        part_id: Part to analyze.
    """
    return suggest_orientation(part_id)


@mcp.tool()
def b10_check_build_volume(
    part_id: str,
    printer_profile: str | None = None,
    x: float | None = None,
    y: float | None = None,
    z: float | None = None,
) -> dict[str, Any]:
    """Check if a part fits within a printer's build volume.

    Args:
        part_id: Part to check.
        printer_profile: Named printer (e.g., 'ender3', 'bambu_x1c').
        x: Custom build volume X mm (if no profile).
        y: Custom build volume Y mm.
        z: Custom build volume Z mm.
    """
    return check_build_volume(part_id, printer_profile, x, y, z)


@mcp.tool()
def b10_suggest_scaling(
    part_id: str,
    printer_profile: str | None = None,
    x: float | None = None,
    y: float | None = None,
    z: float | None = None,
) -> dict[str, Any]:
    """Suggest a uniform scale factor to fit a part in the build volume.

    Args:
        part_id: Part to check.
        printer_profile: Named printer profile.
        x, y, z: Custom build volume dimensions.
    """
    return suggest_scaling(part_id, printer_profile, x, y, z)


@mcp.tool()
def b10_suggest_splitting(
    part_id: str,
    printer_profile: str | None = None,
    x: float | None = None,
    y: float | None = None,
    z: float | None = None,
) -> dict[str, Any]:
    """Suggest split planes for an oversized part.

    Args:
        part_id: Part to check.
        printer_profile: Named printer profile.
        x, y, z: Custom build volume dimensions.
    """
    return suggest_splitting(part_id, printer_profile, x, y, z)


@mcp.tool()
def b10_list_printer_profiles() -> dict[str, Any]:
    """List all built-in printer profiles with build volumes."""
    return list_printer_profiles()


@mcp.tool()
def b10_validate_printability(
    part_id: str,
    technology: str = "FDM",
    printer: str | None = None,
    min_wall: float | None = None,
) -> dict[str, Any]:
    """Run comprehensive printability validation on a part.

    Checks: watertight, manifold, normals, wall thickness, overhangs,
    and build volume (if printer specified).

    Args:
        part_id: Part to validate.
        technology: FDM, SLA, SLS, DMLS, SLM, or MJF.
        printer: Printer profile name (optional).
        min_wall: Override minimum wall thickness in mm.
    """
    return validate_printability(part_id, technology, printer, min_wall)


@mcp.tool()
def b10_get_print_report(
    part_id: str, technology: str = "FDM"
) -> dict[str, Any]:
    """Generate a detailed printability report with mesh stats.

    Args:
        part_id: Part to report on.
        technology: Printing technology.
    """
    return get_print_report(part_id, technology)


@mcp.tool()
def b10_export_3mf(
    part_id: str,
    filename: str,
    material: str | None = None,
    color: str | None = None,
    unit: str = "mm",
) -> dict[str, Any]:
    """Export a part as 3MF file with manufacturing metadata.

    3MF is the modern replacement for STL with material info, colors,
    and smaller file sizes.

    Args:
        part_id: Part to export.
        filename: Output filename (e.g., 'my_part.3mf').
        material: Material name (e.g., 'PLA') — stored as metadata.
        color: Hex color code (e.g., '#FF5733').
        unit: Unit of measurement.
    """
    return export_3mf(part_id, filename, material, color, unit)


@mcp.tool()
def b10_export_3mf_assembly(
    assembly_id: str,
    filename: str,
    material: str | None = None,
) -> dict[str, Any]:
    """Export a multi-part assembly as 3MF.

    Args:
        assembly_id: Assembly to export.
        filename: Output filename.
        material: Default material for all parts.
    """
    return export_3mf_assembly(assembly_id, filename, material)


# ---------------------------------------------------------------------------
# Phase 3: Skill management tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_list_skills() -> dict[str, Any]:
    """List all available B-10 skills (built-in, user, and pip-installed).

    Returns skill IDs, names, descriptions, and whether they are loaded.
    """
    manifests = _skill_loader.discover_skills()
    active = _skill_loader.get_active_skills()
    return {
        "skill_count": len(manifests),
        "skills": [
            {
                "skill_id": m.skill_id,
                "name": m.name,
                "version": m.version,
                "description": m.description,
                "loaded": m.skill_id in active,
                "tool_count": len(m.tools),
            }
            for m in manifests
        ],
    }


@mcp.tool()
def b10_load_skill(skill_id: str) -> dict[str, Any]:
    """Load a skill, registering its domain-specific tools with B-10.

    After loading, the skill's tools become available with the prefix
    'skill_{skill_id}_'. Use list_skills to see available skills.

    Args:
        skill_id: The skill to load (e.g., 'enclosure-v1').
    """
    skill = _skill_loader.load_skill(skill_id)
    tools = skill.get_tools()

    # Dynamically register each skill tool with the MCP server
    registered_names = []
    for tool_name, tool_fn in tools.items():
        # Namespace: skill_{id}_{tool} with dashes converted to underscores
        safe_id = skill_id.replace("-", "_")
        mcp_name = f"skill_{safe_id}_{tool_name}"

        # Create a wrapper that preserves docstring
        def _make_wrapper(fn):
            async def _wrapper(**kwargs):
                return fn(**kwargs)
            _wrapper.__name__ = mcp_name
            _wrapper.__doc__ = fn.__doc__
            return _wrapper

        wrapper = _make_wrapper(tool_fn)
        mcp.tool(name=mcp_name)(wrapper)
        registered_names.append(mcp_name)

    return {
        "skill_id": skill_id,
        "name": skill.manifest.name,
        "status": "loaded",
        "tools_registered": registered_names,
    }


@mcp.tool()
def b10_unload_skill(skill_id: str) -> dict[str, Any]:
    """Unload a skill, deactivating its tools.

    Note: Tools remain registered in the MCP server but the skill
    instance is released.

    Args:
        skill_id: The skill to unload.
    """
    removed = _skill_loader.unload_skill(skill_id)
    return {
        "skill_id": skill_id,
        "status": "unloaded" if removed else "not_loaded",
    }


@mcp.tool()
def b10_get_skill_info(skill_id: str) -> dict[str, Any]:
    """Get the full manifest of a skill (constraints, materials, tools, etc.).

    Args:
        skill_id: The skill to inspect.
    """
    if not _skill_loader.get_all_manifests():
        _skill_loader.discover_skills()
    manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        raise ValueError(
            f"Skill '{skill_id}' not found. "
            f"Available: {list(_skill_loader.get_all_manifests().keys())}"
        )
    loaded = skill_id in _skill_loader.get_active_skills()
    info = manifest.to_dict()
    info["loaded"] = loaded
    return info


@mcp.tool()
def b10_validate_against_skill(
    part_id: str, skill_id: str, params: dict | None = None
) -> dict[str, Any]:
    """Check a part's parameters against a skill's design constraints.

    Args:
        part_id: The part to check.
        skill_id: The skill whose constraints to validate against.
        params: Design parameters to check (e.g., {'wall_thickness': 1.0}).
            If None, checks part volume/bbox against basic constraints.
    """
    from b10.core import get_part, get_bbox_dict
    part = get_part(part_id)
    skill = _skill_loader.load_skill(skill_id)

    check_params = params or {}
    violations = skill.validate_constraints(check_params)

    return {
        "part_id": part_id,
        "skill_id": skill_id,
        "valid": len(violations) == 0,
        "violations": violations,
        "constraints": skill.constraints,
        "volume_mm3": round(part.volume, 4) if hasattr(part, 'volume') else None,
        "bounding_box": get_bbox_dict(part),
    }


# ---------------------------------------------------------------------------
# Phase 3: MCP Resources for skills
# ---------------------------------------------------------------------------


@mcp.resource("b10://skills")
def resource_skills_list() -> str:
    """List of all available B-10 skills."""
    import json
    manifests = _skill_loader.discover_skills()
    data = [
        {"skill_id": m.skill_id, "name": m.name, "description": m.description}
        for m in manifests
    ]
    return json.dumps(data, indent=2)


@mcp.resource("b10://skills/{skill_id}")
def resource_skill_detail(skill_id: str) -> str:
    """Full manifest for a specific skill."""
    import json
    manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        _skill_loader.discover_skills()
        manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        return json.dumps({"error": f"Skill '{skill_id}' not found"})
    return json.dumps(manifest.to_dict(), indent=2)


@mcp.resource("b10://skills/{skill_id}/constraints")
def resource_skill_constraints(skill_id: str) -> str:
    """Design constraints for a specific skill."""
    import json
    manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        _skill_loader.discover_skills()
        manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        return json.dumps({"error": f"Skill '{skill_id}' not found"})
    return json.dumps(manifest.constraints, indent=2)


@mcp.resource("b10://skills/{skill_id}/materials")
def resource_skill_materials(skill_id: str) -> str:
    """Compatible materials for a specific skill."""
    import json
    manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        _skill_loader.discover_skills()
        manifest = _skill_loader.get_manifest(skill_id)
    if manifest is None:
        return json.dumps({"error": f"Skill '{skill_id}' not found"})
    return json.dumps(manifest.materials, indent=2)


# ---------------------------------------------------------------------------
# Phase 4: Printer profile resources
# ---------------------------------------------------------------------------


@mcp.resource("b10://printers")
def resource_printers_list() -> str:
    """List all built-in printer profiles."""
    import json
    from b10.validation.build_volume import PRINTER_PROFILES
    data = [
        {
            "id": k,
            "name": v["name"],
            "technology": v["technology"],
            "build_volume": {"x": v["build_x"], "y": v["build_y"], "z": v["build_z"]},
        }
        for k, v in PRINTER_PROFILES.items()
    ]
    return json.dumps(data, indent=2)


@mcp.resource("b10://printers/{name}")
def resource_printer_detail(name: str) -> str:
    """Full profile for a specific printer."""
    import json
    from b10.validation.build_volume import PRINTER_PROFILES
    key = name.lower().replace(" ", "_").replace("-", "_")
    profile = PRINTER_PROFILES.get(key)
    if profile is None:
        return json.dumps({"error": f"Printer '{name}' not found"})
    return json.dumps(profile, indent=2)


# ---------------------------------------------------------------------------
# Phase 5: Prompt templates
# ---------------------------------------------------------------------------


@mcp.prompt("design_part")
def prompt_design_part(description: str, manufacturing: str = "FDM") -> list:
    """Guide the agent through designing a general 3D-printable part.

    Args:
        description: Natural language description of the desired part.
        manufacturing: Target manufacturing technology.
    """
    return design_part_prompt(description, manufacturing)


@mcp.prompt("design_enclosure")
def prompt_design_enclosure(
    pcb_length: float,
    pcb_width: float,
    pcb_height: float,
    ports: str = "",
    components: str = "",
) -> list:
    """Guide through designing an electronics enclosure.

    Args:
        pcb_length: PCB length in mm.
        pcb_width: PCB width in mm.
        pcb_height: Total component height above PCB in mm.
        ports: Comma-separated port types (e.g., "USB-C, HDMI").
        components: Description of major components.
    """
    return design_enclosure_prompt(pcb_length, pcb_width, pcb_height, ports, components)


@mcp.prompt("validate_model")
def prompt_validate_model(part_id: str, technology: str = "FDM") -> list:
    """Guide through validating and fixing a model for manufacturing.

    Args:
        part_id: The part to validate.
        technology: Target manufacturing technology.
    """
    return validate_model_prompt(part_id, technology)


@mcp.prompt("optimize_for_print")
def prompt_optimize_for_print(part_id: str, priority: str = "quality") -> list:
    """Guide through optimizing a part for best print results.

    Args:
        part_id: The part to optimize.
        priority: "quality", "speed", "strength", or "material_saving".
    """
    return optimize_for_print_prompt(part_id, priority)


@mcp.prompt("design_from_reference")
def prompt_design_from_reference(description: str, measurements: str) -> list:
    """Guide through designing a part based on real-world measurements.

    Args:
        description: What the part is and what it's for.
        measurements: Key measurements in mm.
    """
    return design_from_reference_prompt(description, measurements)


# ---------------------------------------------------------------------------
# Phase 5: Material, pattern, and standard resources
# ---------------------------------------------------------------------------


@mcp.resource("b10://materials")
def resource_materials_list() -> str:
    """List all materials with basic properties."""
    import json
    return json.dumps(list_materials(), indent=2)


@mcp.resource("b10://materials/{name}")
def resource_material_detail(name: str) -> str:
    """Full properties for a specific material."""
    import json
    mat = get_material(name)
    if mat is None:
        return json.dumps({"error": f"Material '{name}' not found", "available": list(MATERIALS.keys())})
    return json.dumps(mat, indent=2)


@mcp.resource("b10://materials/by-technology/{tech}")
def resource_materials_by_tech(tech: str) -> str:
    """Materials compatible with a manufacturing technology."""
    import json
    return json.dumps(get_materials_by_technology(tech), indent=2)


@mcp.resource("b10://materials/compare/{mat1}/{mat2}")
def resource_materials_compare(mat1: str, mat2: str) -> str:
    """Side-by-side comparison of two materials."""
    import json
    return json.dumps(compare_materials(mat1, mat2), indent=2)


@mcp.resource("b10://patterns")
def resource_patterns_list() -> str:
    """List all design patterns."""
    import json
    return json.dumps(list_patterns(), indent=2)


@mcp.resource("b10://patterns/{name}")
def resource_pattern_detail(name: str) -> str:
    """Details for a specific design pattern."""
    import json
    pat = get_pattern(name)
    if pat is None:
        return json.dumps({"error": f"Pattern '{name}' not found", "available": list(PATTERNS.keys())})
    return json.dumps(pat, indent=2)


@mcp.resource("b10://standards/screws/{screw_type}")
def resource_screw(screw_type: str) -> str:
    """Dimensions for a metric screw size."""
    import json
    s = get_screw(screw_type)
    if s is None:
        return json.dumps({"error": f"Screw '{screw_type}' not found", "available": list(SCREWS.keys())})
    return json.dumps(s, indent=2)


@mcp.resource("b10://standards/ports/{port_type}")
def resource_port(port_type: str) -> str:
    """Cutout dimensions for a connector/port type."""
    import json
    p = get_port(port_type)
    if p is None:
        return json.dumps({"error": f"Port '{port_type}' not found", "available": list(PORTS.keys())})
    return json.dumps(p, indent=2)


@mcp.resource("b10://standards/bearings/{bearing_type}")
def resource_bearing(bearing_type: str) -> str:
    """Dimensions for a ball bearing type."""
    import json
    b = get_bearing(bearing_type)
    if b is None:
        return json.dumps({"error": f"Bearing '{bearing_type}' not found", "available": list(BEARINGS.keys())})
    return json.dumps(b, indent=2)


@mcp.resource("b10://standards/pipes/{pipe_standard}")
def resource_pipe(pipe_standard: str) -> str:
    """Dimensions for a pipe standard."""
    import json
    p = get_pipe(pipe_standard)
    if p is None:
        return json.dumps({"error": f"Pipe '{pipe_standard}' not found", "available": list(PIPES.keys())})
    return json.dumps(p, indent=2)


# ---------------------------------------------------------------------------
# Phase 5: Preview rendering tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_render_preview(
    part_id: str, view: str = "isometric", filename: str | None = None
) -> dict[str, Any]:
    """Generate an SVG preview of a part.

    Args:
        part_id: The part to render.
        view: View angle — "isometric", "front", "back", "top",
              "bottom", "left", "right".
        filename: Output filename (default: auto-generated).
    """
    return render_preview(part_id, view, filename)


@mcp.tool()
def b10_render_orthographic(
    part_id: str,
    views: list[str] | None = None,
    prefix: str | None = None,
) -> dict[str, Any]:
    """Generate multi-view engineering drawings as SVG files.

    Args:
        part_id: The part to render.
        views: List of views (default: ["front", "top", "right"]).
        prefix: Filename prefix.
    """
    return render_orthographic(part_id, views, prefix)


@mcp.tool()
def b10_render_cross_section(
    part_id: str,
    plane: str = "XZ",
    offset: float = 0.0,
    filename: str | None = None,
) -> dict[str, Any]:
    """Render a cross-section view as SVG.

    Args:
        part_id: The part to section.
        plane: Cutting plane — "XY", "XZ", or "YZ".
        offset: Offset from origin in mm.
        filename: Output filename.
    """
    return render_cross_section(part_id, plane, offset, filename)


# ---------------------------------------------------------------------------
# Phase 5: Session management tools
# ---------------------------------------------------------------------------


@mcp.tool()
def b10_list_parts() -> dict[str, Any]:
    """List all parts in the current session with names, volumes, and bounding boxes."""
    return list_parts()


@mcp.tool()
def b10_clear_session() -> dict[str, Any]:
    """Remove all parts and reset the design session."""
    return clear_session()


@mcp.tool()
def b10_rename_part(part_id: str, new_name: str) -> dict[str, Any]:
    """Give a part a descriptive name.

    Args:
        part_id: The part to rename.
        new_name: Human-readable name.
    """
    return rename_part(part_id, new_name)


@mcp.tool()
def b10_duplicate_part(part_id: str) -> dict[str, Any]:
    """Create an independent copy of a part.

    Args:
        part_id: The part to duplicate.
    """
    return duplicate_part(part_id)


@mcp.tool()
def b10_get_session_summary() -> dict[str, Any]:
    """Get an overview of the current session: part count, total volume, history."""
    return get_session_summary()


@mcp.tool()
def b10_undo_last() -> dict[str, Any]:
    """Remove the last created part from the session."""
    return undo_last()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main():
    """Start the B-10 MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
