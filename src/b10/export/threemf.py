"""3MF export for B-10.

3MF is the modern replacement for STL that carries materials, colors,
build instructions, and metadata. Uses lib3mf for writing.
"""

from __future__ import annotations

import os
import tempfile
from typing import Any

import lib3mf
import trimesh
from build123d import export_stl as b123d_export_stl

from b10.core import get_bbox_dict, get_part
from b10.core.assembly import _assemblies, _get_assembly
from b10.utils.workspace import get_file_path


def _shape_to_trimesh(shape) -> trimesh.Trimesh:
    """Convert a build123d shape to trimesh via STL."""
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        tmp_path = f.name
    try:
        b123d_export_stl(shape, tmp_path)
        mesh = trimesh.load(tmp_path)
    finally:
        os.unlink(tmp_path)
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.dump(concatenate=True)
    return mesh


def _add_mesh_to_model(
    model, mesh: trimesh.Trimesh, name: str = "part"
):
    """Add a trimesh to a lib3mf model and return the mesh object."""
    wrapper = lib3mf.Wrapper()
    mesh_obj = model.AddMeshObject()
    mesh_obj.SetName(name)

    # Add vertices
    for v in mesh.vertices:
        pos = lib3mf.Position()
        pos.Coordinates[0] = float(v[0])
        pos.Coordinates[1] = float(v[1])
        pos.Coordinates[2] = float(v[2])
        mesh_obj.AddVertex(pos)

    # Add triangles
    for tri in mesh.faces:
        t = lib3mf.Triangle()
        t.Indices[0] = int(tri[0])
        t.Indices[1] = int(tri[1])
        t.Indices[2] = int(tri[2])
        mesh_obj.AddTriangle(t)

    return mesh_obj


def export_3mf(
    part_id: str,
    filename: str,
    material: str | None = None,
    color: str | None = None,
    unit: str = "mm",
) -> dict[str, Any]:
    """Export a part as 3MF file with manufacturing metadata.

    3MF advantages over STL:
    - Stores material information
    - Stores color/texture
    - Stores build orientation
    - Smaller file size (compressed XML)
    - Supports multi-part builds

    Args:
        part_id: Part to export.
        filename: Output filename (e.g., 'my_part.3mf').
        material: Material name (e.g., 'PLA', 'ABS') — stored as metadata.
        color: Hex color code (e.g., '#FF5733').
        unit: Unit of measurement.

    Returns:
        Dict with file path, file size, and metadata summary.
    """
    part = get_part(part_id)
    mesh = _shape_to_trimesh(part)

    wrapper = lib3mf.Wrapper()
    model = wrapper.CreateModel()

    # Add metadata
    md = model.GetMetaDataGroup()
    if material:
        md.AddMetaData("b10", "Material", material, "xs:string", True)
    if unit:
        md.AddMetaData("b10", "Unit", unit, "xs:string", True)

    mesh_obj = _add_mesh_to_model(model, mesh, name=filename.replace(".3mf", ""))

    # Apply color if specified
    if color and color.startswith("#") and len(color) == 7:
        try:
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            color_group = model.AddColorGroup()
            c = lib3mf.Color()
            c.Red = r
            c.Green = g
            c.Blue = b
            c.Alpha = 255
            color_group.AddColor(c)
        except Exception:
            pass  # Color is optional, don't fail

    # Add build item
    model.AddBuildItem(mesh_obj, wrapper.GetIdentityTransform())

    # Write file
    filepath = get_file_path(filename)
    writer = model.QueryWriter("3mf")
    writer.WriteToFile(str(filepath))

    file_size = os.path.getsize(filepath)

    return {
        "part_id": part_id,
        "format": "3MF",
        "file_path": str(filepath),
        "file_size_bytes": file_size,
        "file_size_kb": round(file_size / 1024, 1),
        "material": material,
        "color": color,
        "unit": unit,
        "face_count": int(len(mesh.faces)),
        "vertex_count": int(len(mesh.vertices)),
    }


def export_3mf_assembly(
    assembly_id: str,
    filename: str,
    material: str | None = None,
) -> dict[str, Any]:
    """Export a multi-part assembly as 3MF.

    Each component in the assembly becomes a separate mesh object
    in the 3MF file with its correct position.

    Args:
        assembly_id: Assembly to export.
        filename: Output filename.
        material: Default material for all parts.

    Returns:
        Dict with file path, component count, and file size.
    """
    asm = _get_assembly(assembly_id)
    components = asm["components"]

    wrapper = lib3mf.Wrapper()
    model = wrapper.CreateModel()

    if material:
        md = model.GetMetaDataGroup()
        md.AddMetaData("b10", "Material", material, "xs:string", True)

    component_count = 0
    for comp in components:
        part = get_part(comp["part_id"])
        mesh = _shape_to_trimesh(part)
        name = comp.get("label", comp["part_id"])
        mesh_obj = _add_mesh_to_model(model, mesh, name=name)

        # Apply position transform — Fields is 4×3, row 3 = [tx, ty, tz]
        transform = wrapper.GetIdentityTransform()
        pos = comp.get("position", {})
        if pos:
            transform.Fields[3][0] = float(pos.get("x", 0))
            transform.Fields[3][1] = float(pos.get("y", 0))
            transform.Fields[3][2] = float(pos.get("z", 0))

        model.AddBuildItem(mesh_obj, transform)
        component_count += 1

    filepath = get_file_path(filename)
    writer = model.QueryWriter("3mf")
    writer.WriteToFile(str(filepath))

    file_size = os.path.getsize(filepath)

    return {
        "assembly_id": assembly_id,
        "format": "3MF",
        "file_path": str(filepath),
        "file_size_bytes": file_size,
        "file_size_kb": round(file_size / 1024, 1),
        "component_count": component_count,
        "material": material,
    }
