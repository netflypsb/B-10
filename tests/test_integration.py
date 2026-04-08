"""End-to-end integration tests for B-10.

These tests simulate real agent workflows: create geometry,
modify it, validate, and export — all in sequence.
"""

from __future__ import annotations

import os

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder, create_sphere
from b10.core.operations import (
    boolean_subtract,
    boolean_union,
    fillet_edges as fillet,
    shell,
)
from b10.core.transforms import move, rotate, linear_pattern
from b10.core.assembly import create_assembly, add_to_assembly
from b10.core.query import measure_distance, get_faces
from b10.core.sketches import sketch_rectangle
from b10.export.step import export_step
from b10.export.stl import export_stl
from b10.validation.printability import validate_printability, get_print_report
from b10.core.session import (
    _part_names,
    _part_history,
    clear_session,
    list_parts,
    rename_part,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    _part_names.clear()
    _part_history.clear()
    yield
    clear_all_parts()
    _part_names.clear()
    _part_history.clear()


class TestSimpleBoxWorkflow:
    """Create box -> fillet -> validate -> export STEP + STL."""

    def test_box_design_export(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))

        # 1. Create a box
        box = create_box(50, 30, 20)
        assert box["volume_mm3"] == pytest.approx(30000, rel=0.01)

        # 2. Fillet all edges
        filleted = fillet(box["part_id"], radius=2.0)
        assert filleted["volume_mm3"] < box["volume_mm3"]  # fillets remove material

        # 3. Validate for FDM printing
        report = validate_printability(filleted["part_id"], technology="FDM")
        assert "checks" in report

        # 4. Export STEP and STL
        step_result = export_step(filleted["part_id"], "box_filleted.step")
        assert os.path.exists(step_result["file_path"])

        stl_result = export_stl(filleted["part_id"], "box_filleted.stl")
        assert os.path.exists(stl_result["file_path"])
        assert stl_result["file_size_bytes"] > 0


class TestEnclosureWorkflow:
    """Create enclosure base -> add hole -> shell -> lid -> export."""

    def test_enclosure_flow(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))

        # 1. Create base block
        base = create_box(90, 60, 25)
        assert base["volume_mm3"] > 0

        # 2. Fillet external edges (before shelling)
        base_filleted = fillet(base["part_id"], radius=2.0)

        # 3. Shell it out (2mm walls)
        shelled = shell(base_filleted["part_id"], thickness=2.0)
        assert shelled["volume_mm3"] > 0
        assert shelled["wall_thickness_mm"] == 2.0

        # 4. Create a lid
        lid = create_box(90, 60, 5)
        lid_filleted = fillet(lid["part_id"], radius=2.0)

        # 5. Export both as STEP
        base_export = export_step(shelled["part_id"], "enclosure_base.step")
        lid_export = export_step(lid_filleted["part_id"], "enclosure_lid.step")

        # 6. Both files exist
        assert os.path.exists(base_export["file_path"])
        assert os.path.exists(lid_export["file_path"])


class TestMultiPartAssembly:
    """Create multiple parts -> assemble -> export."""

    def test_assembly_workflow(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))

        # 1. Create parts
        plate = create_box(100, 60, 5)
        post = create_cylinder(5, 30)

        # 2. Create assembly
        asm = create_assembly("bracket_assy")

        # 3. Add parts
        add_to_assembly(asm["assembly_id"], plate["part_id"])
        add_to_assembly(
            asm["assembly_id"],
            post["part_id"],
            x=20, y=20, z=5,
        )

        # 4. Verify assembly
        parts_list = list_parts()
        assert parts_list["part_count"] >= 2


class TestDesignIteration:
    """Create -> validate (check) -> modify -> re-validate -> export."""

    def test_iterate_design(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))

        # 1. Create a simple box
        box = create_box(100, 100, 100)

        # 2. Get print report
        report = get_print_report(box["part_id"], technology="FDM")
        assert report["mesh_stats"]["face_count"] > 0

        # 3. Fillet for better print quality
        improved = fillet(box["part_id"], radius=3.0)

        # 4. Re-validate
        report2 = get_print_report(improved["part_id"], technology="FDM")
        assert report2["mesh_stats"]["face_count"] > 0

        # 5. Export final
        result = export_step(improved["part_id"], "iterated_box.step")
        assert os.path.exists(result["file_path"])


class TestSessionManagement:
    """Test full session lifecycle."""

    def test_session_lifecycle(self):
        # 1. Start empty
        parts = list_parts()
        assert parts["part_count"] == 0

        # 2. Create parts
        b1 = create_box(10, 10, 10)
        b2 = create_box(20, 20, 20)

        # 3. Rename
        rename_part(b1["part_id"], "Small Box")
        rename_part(b2["part_id"], "Big Box")

        # 4. Verify listing
        parts = list_parts()
        assert parts["part_count"] == 2
        names = [p["name"] for p in parts["parts"]]
        assert "Small Box" in names

        # 5. Clear
        result = clear_session()
        assert result["parts_removed"] == 2
        assert list_parts()["part_count"] == 0


class TestBooleanPipeline:
    """Test boolean operations pipeline — create mounting plate with holes."""

    def test_mounting_plate(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))

        # 1. Create plate
        plate = create_box(80, 50, 5)

        # 2. Create mounting hole
        hole = create_cylinder(3, 10)

        # 3. Move hole to corner position
        moved_hole = move(hole["part_id"], x=25, y=15, z=0)

        # 4. Subtract hole from plate
        drilled = boolean_subtract(plate["part_id"], moved_hole["part_id"])
        assert drilled["volume_mm3"] < plate["volume_mm3"]

        # 5. Export
        result = export_step(drilled["part_id"], "mounting_plate.step")
        assert os.path.exists(result["file_path"])
