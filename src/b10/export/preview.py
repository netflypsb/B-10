"""SVG preview rendering for B-10.

Generates 2D projected views of 3D parts as SVG files using
build123d's ExportSVG with OCP hidden-line removal.
"""

from __future__ import annotations

import math
from typing import Any

from build123d import Axis, ExportSVG

from b10.core import get_bbox_dict, get_part
from b10.utils.workspace import get_file_path


# ---------------------------------------------------------------------------
# View definitions — camera direction for each named view
# ---------------------------------------------------------------------------

# Each view is a (rx, ry, rz) rotation applied to the part before
# projecting onto the XY plane (build123d ExportSVG draws the XY plane).
VIEW_ROTATIONS: dict[str, tuple[float, float, float]] = {
    "front": (0, 0, 0),
    "back": (0, 180, 0),
    "top": (-90, 0, 0),
    "bottom": (90, 0, 0),
    "right": (0, -90, 0),
    "left": (0, 90, 0),
    "isometric": (-35.264, 45, 0),
}


def _project_part(part, rx: float, ry: float, rz: float):
    """Rotate a part to orient it for 2D projection onto the XY plane."""
    rotated = part
    if rx != 0:
        rotated = rotated.rotate(axis=Axis.X, angle=rx)
    if ry != 0:
        rotated = rotated.rotate(axis=Axis.Y, angle=ry)
    if rz != 0:
        rotated = rotated.rotate(axis=Axis.Z, angle=rz)
    return rotated


def render_preview(
    part_id: str,
    view: str = "isometric",
    filename: str | None = None,
) -> dict[str, Any]:
    """Generate an SVG preview of a part.

    Args:
        part_id: The part to render.
        view: View angle — "isometric", "front", "back", "top",
              "bottom", "left", "right".
        filename: Output filename (default: {part_id}_{view}.svg).

    Returns:
        Dict with file_path, format, and view info.
    """
    if view not in VIEW_ROTATIONS:
        raise ValueError(
            f"Unknown view '{view}'. "
            f"Available: {list(VIEW_ROTATIONS.keys())}"
        )

    part = get_part(part_id)
    rx, ry, rz = VIEW_ROTATIONS[view]
    projected = _project_part(part, rx, ry, rz)

    if filename is None:
        safe_id = part_id.replace("-", "_")
        filename = f"{safe_id}_{view}.svg"

    filepath = get_file_path(filename)

    svg = ExportSVG(scale=1, margin=5)
    svg.add_layer("part")
    svg.add_shape(projected, layer="part")
    svg.write(str(filepath))

    return {
        "part_id": part_id,
        "format": "SVG",
        "view": view,
        "file_path": str(filepath),
    }


def render_orthographic(
    part_id: str,
    views: list[str] | None = None,
    prefix: str | None = None,
) -> dict[str, Any]:
    """Generate multi-view engineering drawings as separate SVG files.

    Args:
        part_id: The part to render.
        views: List of views to render (default: front, top, right).
        prefix: Filename prefix (default: part_id).

    Returns:
        Dict with list of generated file paths.
    """
    if views is None:
        views = ["front", "top", "right"]

    if prefix is None:
        prefix = part_id.replace("-", "_")

    results = []
    for v in views:
        r = render_preview(part_id, view=v, filename=f"{prefix}_{v}.svg")
        results.append(r)

    return {
        "part_id": part_id,
        "format": "SVG",
        "views": views,
        "files": results,
    }


def render_cross_section(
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

    Returns:
        Dict with file_path and section info.
    """
    from b10.core.query import get_cross_section

    section_result = get_cross_section(part_id, plane, offset)
    section_part_id = section_result["section_part_id"]
    section_part = get_part(section_part_id)

    if filename is None:
        safe_id = part_id.replace("-", "_")
        filename = f"{safe_id}_section_{plane}_{offset}.svg"

    filepath = get_file_path(filename)

    svg = ExportSVG(scale=1, margin=5)
    svg.add_layer("section")
    svg.add_shape(section_part, layer="section")
    svg.write(str(filepath))

    return {
        "part_id": part_id,
        "format": "SVG",
        "plane": plane,
        "offset": offset,
        "section_part_id": section_part_id,
        "file_path": str(filepath),
    }
