"""2D sketch creation tools for B-10.

Sketches are 2D profiles used as inputs for extrude, revolve, loft, and sweep.
They are registered as parts (with part_id) just like 3D geometry.
"""

from __future__ import annotations

from typing import Any

from build123d import (
    Align,
    Circle,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    RectangleRounded,
    RegularPolygon,
    SlotOverall,
    Spline,
    Text,
    Vector,
    make_face,
)

from b10.core import get_bbox_dict, register_part


_PLANE_MAP = {
    "XY": Plane.XY,
    "XZ": Plane.XZ,
    "YZ": Plane.YZ,
    "top": Plane.XY,
    "front": Plane.XZ,
    "right": Plane.YZ,
}


def _resolve_plane(plane: str) -> Plane:
    """Resolve a plane string to a build123d Plane."""
    key = plane.upper() if len(plane) <= 2 else plane.lower()
    if key not in _PLANE_MAP:
        raise ValueError(
            f"Invalid plane '{plane}'. Options: {list(_PLANE_MAP.keys())}"
        )
    return _PLANE_MAP[key]


def _place_sketch(sketch, plane: str, x: float, y: float, z: float):
    """Orient sketch to the target plane and position it."""
    work_plane = _resolve_plane(plane)
    if plane.upper() not in ("XY",) and plane.lower() != "top":
        sketch = work_plane * sketch
    if x != 0 or y != 0 or z != 0:
        sketch = Pos(x, y, z) * sketch
    return sketch


def sketch_rectangle(
    width: float,
    height: float,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D rectangular sketch on the specified plane.

    Args:
        width: Width in mm.
        height: Height in mm.
        plane: Working plane — "XY"/"top", "XZ"/"front", "YZ"/"right".
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.

    Returns:
        Dict with part_id for the 2D sketch face.
    """
    raw = Rectangle(width, height)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_rectangle",
        "dimensions": {"width": width, "height": height},
        "plane": plane,
        "position": {"x": x, "y": y, "z": z},
        "area_mm2": round(face.area, 4),
    }


def sketch_circle(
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

    Returns:
        Dict with part_id for the 2D sketch face.
    """
    raw = Circle(radius)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_circle",
        "dimensions": {"radius": radius},
        "plane": plane,
        "position": {"x": x, "y": y, "z": z},
        "area_mm2": round(face.area, 4),
    }


def sketch_polygon(
    points: list[list[float]],
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D polygon sketch from a list of vertex points.

    Points define the polygon vertices in order. The polygon is automatically
    closed (last point connects to first).

    Args:
        points: List of [x, y] coordinate pairs in mm, e.g. [[0,0],[10,0],[5,10]].
        plane: Working plane — "XY"/"top", "XZ"/"front", "YZ"/"right".
        x: Position offset X in mm.
        y: Position offset Y in mm.
        z: Position offset Z in mm.

    Returns:
        Dict with part_id for the 2D sketch face.
    """
    if len(points) < 3:
        raise ValueError("Polygon requires at least 3 points.")
    tuples = [tuple(p) for p in points]
    raw = Polygon(tuples)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_polygon",
        "vertex_count": len(points),
        "plane": plane,
        "area_mm2": round(face.area, 4),
    }


def sketch_rounded_rectangle(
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

    Returns:
        Dict with part_id for the 2D sketch face.
    """
    raw = RectangleRounded(width, height, corner_radius)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_rounded_rectangle",
        "dimensions": {"width": width, "height": height, "corner_radius": corner_radius},
        "plane": plane,
        "area_mm2": round(face.area, 4),
    }


def sketch_slot(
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
        width: Width (diameter of rounded ends) in mm.
        plane: Working plane.
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.

    Returns:
        Dict with part_id for the 2D sketch face.
    """
    raw = SlotOverall(length, width)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_slot",
        "dimensions": {"length": length, "width": width},
        "plane": plane,
        "area_mm2": round(face.area, 4),
    }


def sketch_text(
    text: str,
    font_size: float,
    font: str = "Arial",
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a 2D text outline sketch.

    The text is converted to 2D outlines that can be extruded into 3D.

    Args:
        text: The text string to create.
        font_size: Font size in mm.
        font: Font name (e.g., "Arial", "Courier").
        plane: Working plane.
        x: Position X in mm.
        y: Position Y in mm.
        z: Position Z in mm.

    Returns:
        Dict with part_id for the 2D text sketch.
    """
    raw = Text(text, font_size, font=font)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_text",
        "text": text,
        "font_size": font_size,
        "font": font,
        "plane": plane,
        "area_mm2": round(face.area, 4),
    }


def sketch_regular_polygon(
    radius: float,
    side_count: int,
    plane: str = "XY",
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> dict[str, Any]:
    """Create a regular polygon sketch (e.g., hexagon, octagon).

    Args:
        radius: Circumscribed circle radius in mm.
        side_count: Number of sides (3=triangle, 6=hexagon, 8=octagon).
        plane: Working plane.
        x: Center X position in mm.
        y: Center Y position in mm.
        z: Center Z position in mm.

    Returns:
        Dict with part_id for the 2D sketch face.
    """
    if side_count < 3:
        raise ValueError("Regular polygon requires at least 3 sides.")
    raw = RegularPolygon(radius, side_count)
    sketch = _place_sketch(raw, plane, x, y, z)
    face = make_face(sketch)
    part_id = register_part(face)
    return {
        "part_id": part_id,
        "type": "sketch_regular_polygon",
        "dimensions": {"radius": radius, "side_count": side_count},
        "plane": plane,
        "area_mm2": round(face.area, 4),
    }
