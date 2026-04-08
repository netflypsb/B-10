"""STL file export for B-10."""

from __future__ import annotations

from typing import Any

from build123d import export_stl as b123d_export_stl

from b10.core import get_part
from b10.utils.workspace import get_file_path


def export_stl(
    part_id: str,
    filename: str,
    tolerance: float = 0.01,
    angular_tolerance: float = 0.1,
) -> dict[str, Any]:
    """Export a part as an STL file for 3D printing.

    STL (Stereolithography) is the most widely supported format for
    3D printing slicers (PrusaSlicer, Cura, BambuStudio, etc.).

    Args:
        part_id: The part to export.
        filename: Output filename (e.g., 'my_part.stl').
        tolerance: Linear mesh tolerance in mm. Smaller = finer mesh,
            larger file. Default 0.01mm is good for most prints.
        angular_tolerance: Angular tolerance in degrees. Smaller = smoother
            curves. Default 0.1 degrees.

    Returns:
        Dict with file_path, format, file_size_bytes, and mesh quality info.
    """
    if not filename.lower().endswith(".stl"):
        filename = filename + ".stl"

    part = get_part(part_id)
    filepath = get_file_path(filename)
    b123d_export_stl(
        part,
        str(filepath),
        tolerance=tolerance,
        angular_tolerance=angular_tolerance,
    )

    return {
        "file_path": str(filepath),
        "format": "STL",
        "file_size_bytes": filepath.stat().st_size,
        "part_id": part_id,
        "mesh_settings": {
            "tolerance_mm": tolerance,
            "angular_tolerance_deg": angular_tolerance,
        },
    }
