"""Query and inspection tools for B-10.

Tools for inspecting geometry: face/edge info, measurements,
interference checks, and cross-sections.
"""

from __future__ import annotations

from typing import Any

from build123d import Axis, Plane, split as b123d_split, Keep

from b10.core import get_bbox_dict, get_part, register_part


def get_faces(part_id: str) -> dict[str, Any]:
    """List all faces of a part with their properties.

    Returns face count, and for each face: index, area, center,
    normal vector, and geometry type (planar, cylindrical, etc.).

    Args:
        part_id: The part to inspect.

    Returns:
        Dict with face_count and faces list.
    """
    part = get_part(part_id)
    faces_info = []
    for i, f in enumerate(part.faces()):
        info: dict[str, Any] = {
            "index": i,
            "area_mm2": round(f.area, 4),
            "center": (
                round(f.center().X, 4),
                round(f.center().Y, 4),
                round(f.center().Z, 4),
            ),
        }
        try:
            n = f.normal_at()
            info["normal"] = (round(n.X, 4), round(n.Y, 4), round(n.Z, 4))
        except Exception:
            info["normal"] = None
        try:
            info["geom_type"] = f.geom_type()
        except Exception:
            info["geom_type"] = "unknown"
        faces_info.append(info)
    return {
        "part_id": part_id,
        "face_count": len(faces_info),
        "faces": faces_info,
    }


def get_edges(part_id: str) -> dict[str, Any]:
    """List all edges of a part with their properties.

    Returns edge count, and for each edge: index, length, center,
    and geometry type (line, arc, circle, spline, etc.).

    Args:
        part_id: The part to inspect.

    Returns:
        Dict with edge_count and edges list.
    """
    part = get_part(part_id)
    edges_info = []
    for i, e in enumerate(part.edges()):
        info: dict[str, Any] = {
            "index": i,
            "length_mm": round(e.length, 4),
            "center": (
                round(e.center().X, 4),
                round(e.center().Y, 4),
                round(e.center().Z, 4),
            ),
        }
        try:
            info["geom_type"] = e.geom_type()
        except Exception:
            info["geom_type"] = "unknown"
        edges_info.append(info)
    return {
        "part_id": part_id,
        "edge_count": len(edges_info),
        "edges": edges_info,
    }


def measure_distance(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Measure the minimum distance between two parts.

    Args:
        part_id_a: First part.
        part_id_b: Second part.

    Returns:
        Dict with distance in mm and closest points on each part.
    """
    a = get_part(part_id_a)
    b = get_part(part_id_b)
    dist = a.distance_to(b)
    return {
        "distance_mm": round(dist, 4),
        "part_id_a": part_id_a,
        "part_id_b": part_id_b,
    }


def check_interference(part_id_a: str, part_id_b: str) -> dict[str, Any]:
    """Check if two parts overlap (interfere).

    If they overlap, returns the volume of the interference region.

    Args:
        part_id_a: First part.
        part_id_b: Second part.

    Returns:
        Dict with interference status and overlap volume.
    """
    a = get_part(part_id_a)
    b = get_part(part_id_b)
    try:
        intersection = a & b
        vol = intersection.volume
        interferes = vol > 0.001
    except Exception:
        interferes = False
        vol = 0.0
    return {
        "interferes": interferes,
        "overlap_volume_mm3": round(vol, 4),
        "part_id_a": part_id_a,
        "part_id_b": part_id_b,
    }


def get_cross_section(
    part_id: str,
    plane: str = "XY",
    offset: float = 0.0,
) -> dict[str, Any]:
    """Get a 2D cross-section of a part at a specified plane.

    Splits the part and finds the face lying on the cutting plane.
    The resulting face is registered as a new part that can be inspected.

    Args:
        part_id: The part to section.
        plane: Cutting plane — "XY", "XZ", or "YZ".
        offset: Offset from origin along the plane normal in mm.

    Returns:
        Dict with new part_id for the 2D cross-section face.
    """
    part = get_part(part_id)
    plane_map = {"XY": Plane.XY, "XZ": Plane.XZ, "YZ": Plane.YZ}
    normal_axis = {"XY": "Z", "XZ": "Y", "YZ": "X"}
    if plane.upper() not in plane_map:
        raise ValueError(f"Invalid plane '{plane}'. Use 'XY', 'XZ', or 'YZ'.")

    cut_plane = plane_map[plane.upper()]
    if offset != 0:
        cut_plane = cut_plane.offset(offset)

    # Split and find the face at the cut location
    try:
        half = b123d_split(part, bisect_by=cut_plane, keep=Keep.TOP)
    except Exception:
        return {
            "part_id": None,
            "plane": plane.upper(),
            "offset_mm": offset,
            "area_mm2": 0,
            "message": "No cross-section at this location.",
        }

    ax = normal_axis[plane.upper()]
    section_faces = [
        f for f in half.faces()
        if abs(getattr(f.center(), ax) - offset) < 0.01
    ]
    if not section_faces:
        return {
            "part_id": None,
            "plane": plane.upper(),
            "offset_mm": offset,
            "area_mm2": 0,
            "message": "No cross-section at this location.",
        }
    section = max(section_faces, key=lambda f: f.area)
    part_id_new = register_part(section)
    return {
        "part_id": part_id_new,
        "plane": plane.upper(),
        "offset_mm": offset,
        "area_mm2": round(section.area, 4),
    }
