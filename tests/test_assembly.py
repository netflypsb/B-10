"""Tests for B-10 assembly tools."""

from __future__ import annotations

import os

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder
from b10.core.assembly import (
    add_to_assembly,
    clear_assemblies,
    create_assembly,
    export_assembly_step,
    list_assembly_parts,
)


@pytest.fixture(autouse=True)
def clean_session(tmp_path, monkeypatch):
    clear_all_parts()
    clear_assemblies()
    monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
    import b10.utils.workspace as ws_mod
    ws_mod._workspace = None
    yield tmp_path
    clear_all_parts()
    clear_assemblies()
    ws_mod._workspace = None


class TestAssemblyCreation:
    def test_create_assembly(self):
        result = create_assembly("Test Assembly")
        assert "assembly_id" in result
        assert result["name"] == "Test Assembly"
        assert result["component_count"] == 0

    def test_add_part(self):
        asm = create_assembly("Box Assembly")
        box = create_box(10, 10, 10)
        result = add_to_assembly(asm["assembly_id"], box["part_id"])
        assert result["component_count"] == 1

    def test_add_multiple_parts(self):
        asm = create_assembly("Multi")
        box = create_box(10, 10, 10)
        cyl = create_cylinder(5, 20)
        add_to_assembly(asm["assembly_id"], box["part_id"], label="base")
        result = add_to_assembly(
            asm["assembly_id"], cyl["part_id"],
            x=0, y=0, z=15, label="post"
        )
        assert result["component_count"] == 2

    def test_list_assembly_parts(self):
        asm = create_assembly("Listed")
        box = create_box(10, 10, 10)
        add_to_assembly(asm["assembly_id"], box["part_id"], label="part1")
        result = list_assembly_parts(asm["assembly_id"])
        assert result["component_count"] == 1
        assert result["components"][0]["label"] == "part1"


class TestAssemblyExport:
    def test_export_step(self, clean_session):
        asm = create_assembly("Export Test")
        box = create_box(20, 20, 20)
        cyl = create_cylinder(5, 30)
        add_to_assembly(asm["assembly_id"], box["part_id"])
        add_to_assembly(asm["assembly_id"], cyl["part_id"], z=25)
        result = export_assembly_step(asm["assembly_id"], "test_asm.step")
        assert os.path.exists(result["file_path"])
        assert result["file_size_bytes"] > 0
        assert result["component_count"] == 2

    def test_export_empty_assembly(self):
        asm = create_assembly("Empty")
        with pytest.raises(ValueError, match="no components"):
            export_assembly_step(asm["assembly_id"], "empty.step")


class TestAssemblyErrors:
    def test_invalid_assembly_id(self):
        from b10.core.assembly import _get_assembly
        with pytest.raises(ValueError, match="not found"):
            _get_assembly("nonexistent")
