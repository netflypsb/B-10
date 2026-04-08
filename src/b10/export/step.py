"""STEP file export for B-10."""

from __future__ import annotations

from typing import Any

from build123d import export_step as b123d_export_step

from b10.core import get_part
from b10.utils.workspace import get_file_path


def export_step(part_id: str, filename: str) -> dict[str, Any]:
    """Export a part as a STEP file for CAD interchange.

    STEP (Standard for the Exchange of Product model data) preserves
    exact BREP geometry and can be imported into SolidWorks, Fusion 360,
    FreeCAD, and other professional CAD software.

    Args:
        part_id: The part to export.
        filename: Output filename (e.g., 'my_part.step' or 'my_part.stp').

    Returns:
        Dict with file_path, format, and file_size_bytes.
    """
    if not filename.lower().endswith((".step", ".stp")):
        filename = filename + ".step"

    part = get_part(part_id)
    filepath = get_file_path(filename)
    b123d_export_step(part, str(filepath))

    return {
        "file_path": str(filepath),
        "format": "STEP",
        "file_size_bytes": filepath.stat().st_size,
        "part_id": part_id,
    }
