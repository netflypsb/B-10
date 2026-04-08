"""Tests for B-10 export functionality."""

from __future__ import annotations

import os
import tempfile

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder
from b10.core.operations import boolean_subtract
from b10.export.step import export_step
from b10.export.stl import export_stl


@pytest.fixture(autouse=True)
def clean_session_and_workspace(tmp_path, monkeypatch):
    """Clear session and redirect workspace to a temp directory."""
    clear_all_parts()
    monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
    # Reset cached workspace
    import b10.utils.workspace as ws_mod
    ws_mod._workspace = None
    yield tmp_path
    clear_all_parts()
    ws_mod._workspace = None


class TestExportStep:
    def test_export_step_creates_file(self, clean_session_and_workspace):
        box = create_box(30, 20, 10)
        result = export_step(box["part_id"], "test_box.step")
        assert os.path.exists(result["file_path"])
        assert result["format"] == "STEP"
        assert result["file_size_bytes"] > 0

    def test_export_step_auto_extension(self, clean_session_and_workspace):
        box = create_box(10, 10, 10)
        result = export_step(box["part_id"], "no_ext")
        assert result["file_path"].endswith(".step")

    def test_export_step_complex_part(self, clean_session_and_workspace):
        box = create_box(50, 50, 50)
        cyl = create_cylinder(5, 60)
        diff = boolean_subtract(box["part_id"], cyl["part_id"])
        result = export_step(diff["part_id"], "box_with_hole.step")
        assert result["file_size_bytes"] > 0


class TestExportStl:
    def test_export_stl_creates_file(self, clean_session_and_workspace):
        box = create_box(30, 20, 10)
        result = export_stl(box["part_id"], "test_box.stl")
        assert os.path.exists(result["file_path"])
        assert result["format"] == "STL"
        assert result["file_size_bytes"] > 0

    def test_export_stl_auto_extension(self, clean_session_and_workspace):
        box = create_box(10, 10, 10)
        result = export_stl(box["part_id"], "no_ext")
        assert result["file_path"].endswith(".stl")

    def test_export_stl_tolerance_affects_size(self, clean_session_and_workspace):
        from b10.core.primitives import create_sphere
        sph = create_sphere(25)
        coarse = export_stl(sph["part_id"], "coarse.stl", tolerance=5.0, angular_tolerance=30)
        fine = export_stl(sph["part_id"], "fine.stl", tolerance=0.001, angular_tolerance=0.1)
        # Finer tolerance should produce a larger file (more triangles)
        assert fine["file_size_bytes"] > coarse["file_size_bytes"]

    def test_export_stl_returns_mesh_settings(self, clean_session_and_workspace):
        box = create_box(10, 10, 10)
        result = export_stl(box["part_id"], "box.stl", tolerance=0.05)
        assert result["mesh_settings"]["tolerance_mm"] == 0.05
