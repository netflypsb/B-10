"""Multi-part assembly tools for B-10.

Assemblies group multiple parts into a single entity that can be
positioned, inspected, and exported together.
"""

from __future__ import annotations

import uuid
from typing import Any

from build123d import Compound, Pos, Rot, export_step as b123d_export_step

from b10.core import get_bbox_dict, get_part, register_part

# ---------------------------------------------------------------------------
# Assembly registry (separate from part registry)
# ---------------------------------------------------------------------------

_assemblies: dict[str, dict] = {}


def _get_assembly(assembly_id: str) -> dict:
    """Retrieve an assembly by ID."""
    if assembly_id not in _assemblies:
        raise ValueError(f"Assembly '{assembly_id}' not found in session.")
    return _assemblies[assembly_id]


def create_assembly(name: str) -> dict[str, Any]:
    """Create a new empty assembly to group multiple parts.

    Args:
        name: Human-readable assembly name.

    Returns:
        Dict with assembly_id.
    """
    assembly_id = f"asm_{uuid.uuid4().hex[:8]}"
    _assemblies[assembly_id] = {
        "name": name,
        "components": [],
    }
    return {
        "assembly_id": assembly_id,
        "name": name,
        "component_count": 0,
    }


def add_to_assembly(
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
        assembly_id: The assembly to add the part to.
        part_id: The part to add.
        x: X position in mm.
        y: Y position in mm.
        z: Z position in mm.
        rx: Rotation around X axis in degrees.
        ry: Rotation around Y axis in degrees.
        rz: Rotation around Z axis in degrees.
        label: Optional label for this component.

    Returns:
        Dict with updated assembly info.
    """
    asm = _get_assembly(assembly_id)
    part = get_part(part_id)
    component = {
        "part_id": part_id,
        "position": {"x": x, "y": y, "z": z},
        "rotation": {"rx": rx, "ry": ry, "rz": rz},
        "label": label or f"component_{len(asm['components'])}",
    }
    asm["components"].append(component)
    return {
        "assembly_id": assembly_id,
        "component_added": component["label"],
        "component_count": len(asm["components"]),
    }


def list_assembly_parts(assembly_id: str) -> dict[str, Any]:
    """List all parts in an assembly with their positions.

    Args:
        assembly_id: The assembly to inspect.

    Returns:
        Dict with list of components.
    """
    asm = _get_assembly(assembly_id)
    return {
        "assembly_id": assembly_id,
        "name": asm["name"],
        "component_count": len(asm["components"]),
        "components": asm["components"],
    }


def _build_compound(assembly_id: str) -> Compound:
    """Build a build123d Compound from an assembly definition."""
    asm = _get_assembly(assembly_id)
    if not asm["components"]:
        raise ValueError(f"Assembly '{assembly_id}' has no components to build.")
    solids = []
    for comp in asm["components"]:
        part = get_part(comp["part_id"])
        pos = comp["position"]
        rot = comp["rotation"]
        placed = Pos(pos["x"], pos["y"], pos["z"]) * Rot(rot["rx"], rot["ry"], rot["rz"]) * part
        solids.append(placed)
    return Compound(solids)


def export_assembly_step(assembly_id: str, filename: str) -> dict[str, Any]:
    """Export a full assembly as a single STEP file.

    All parts are positioned according to their assembly placement.

    Args:
        assembly_id: The assembly to export.
        filename: Output filename (e.g., 'my_assembly.step').

    Returns:
        Dict with file path and info.
    """
    from b10.utils.workspace import get_file_path
    compound = _build_compound(assembly_id)
    if not filename.lower().endswith((".step", ".stp")):
        filename += ".step"
    file_path = get_file_path(filename)
    b123d_export_step(compound, str(file_path))
    file_size = file_path.stat().st_size
    return {
        "assembly_id": assembly_id,
        "format": "STEP",
        "file_path": str(file_path),
        "file_size_bytes": file_size,
        "component_count": len(_get_assembly(assembly_id)["components"]),
    }


def clear_assemblies() -> int:
    """Clear all assemblies from the session. Returns count cleared."""
    count = len(_assemblies)
    _assemblies.clear()
    return count
