"""Tests for B-10 3MF export."""

from __future__ import annotations

import os

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder
from b10.core.assembly import create_assembly, add_to_assembly, _assemblies
from b10.export.threemf import export_3mf, export_3mf_assembly


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    _assemblies.clear()
    yield
    clear_all_parts()
    _assemblies.clear()


class TestExport3MF:
    def test_basic_export(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = export_3mf(r["part_id"], "test_box.3mf")
        assert result["format"] == "3MF"
        assert result["file_size_bytes"] > 0
        assert os.path.exists(result["file_path"])

    def test_export_with_material(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = export_3mf(
            r["part_id"], "test_pla.3mf", material="PLA"
        )
        assert result["material"] == "PLA"
        assert result["file_size_bytes"] > 0

    def test_export_with_color(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = export_3mf(
            r["part_id"], "test_color.3mf", color="#FF5733"
        )
        assert result["color"] == "#FF5733"

    def test_export_has_mesh_info(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = export_3mf(r["part_id"], "test_info.3mf")
        assert result["face_count"] >= 12
        assert result["vertex_count"] >= 8


class TestExport3MFAssembly:
    def test_assembly_export(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        box = create_box(30, 20, 10)
        cyl = create_cylinder(5, 20)
        asm = create_assembly("test_asm")
        asm_id = asm["assembly_id"]
        add_to_assembly(asm_id, box["part_id"], x=0, y=0, z=0)
        add_to_assembly(asm_id, cyl["part_id"], x=10, y=0, z=5)
        result = export_3mf_assembly(asm_id, "test_assembly.3mf")
        assert result["component_count"] == 2
        assert result["file_size_bytes"] > 0
        assert os.path.exists(result["file_path"])
