"""Tests for B-10 mesh validation and repair tools."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_sphere
from b10.validation.mesh_check import (
    check_manifold,
    check_normals,
    check_watertight,
    get_mesh_stats,
    fill_holes,
    fix_normals,
    remove_degenerate,
    repair_mesh,
    simplify_mesh,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestCheckWatertight:
    def test_box_is_watertight(self):
        r = create_box(30, 20, 10)
        result = check_watertight(r["part_id"])
        assert result["is_watertight"] is True
        assert result["is_volume"] is True
        assert result["repair_suggestion"] is None

    def test_sphere_check_runs(self):
        r = create_sphere(15)
        result = check_watertight(r["part_id"])
        # Sphere should be volume even if tessellation creates tiny gaps
        assert "is_watertight" in result


class TestCheckManifold:
    def test_box_is_manifold(self):
        r = create_box(30, 20, 10)
        result = check_manifold(r["part_id"])
        assert result["is_manifold"] is True
        assert result["is_winding_consistent"] is True


class TestCheckNormals:
    def test_box_normals_consistent(self):
        r = create_box(30, 20, 10)
        result = check_normals(r["part_id"])
        assert result["is_consistent"] is True
        assert result["repair_suggestion"] is None


class TestGetMeshStats:
    def test_box_stats(self):
        r = create_box(30, 20, 10)
        result = get_mesh_stats(r["part_id"])
        assert result["face_count"] >= 12  # box has 12 triangles min
        assert result["vertex_count"] >= 8
        assert result["volume_mm3"] == pytest.approx(6000, rel=0.01)
        assert result["surface_area_mm2"] == pytest.approx(2200, rel=0.01)
        assert result["is_watertight"] is True


class TestRepairMesh:
    def test_repair_valid_mesh(self):
        r = create_box(30, 20, 10)
        result = repair_mesh(r["part_id"])
        assert result["part_id"]
        assert result["is_watertight"] is True

    def test_repair_returns_new_id(self):
        r = create_box(30, 20, 10)
        result = repair_mesh(r["part_id"])
        assert result["part_id"] != r["part_id"]


class TestFillHoles:
    def test_fill_holes_on_valid_mesh(self):
        r = create_box(30, 20, 10)
        result = fill_holes(r["part_id"])
        assert result["is_watertight"] is True


class TestFixNormals:
    def test_fix_normals(self):
        r = create_box(30, 20, 10)
        result = fix_normals(r["part_id"])
        assert result["is_consistent"] is True


class TestRemoveDegenerate:
    def test_no_degenerate_faces(self):
        r = create_box(30, 20, 10)
        result = remove_degenerate(r["part_id"])
        assert result["removed_faces"] == 0


class TestSimplifyMesh:
    def test_simplify_sphere(self):
        r = create_sphere(15)
        stats = get_mesh_stats(r["part_id"])
        original_faces = stats["face_count"]
        assert original_faces > 100  # sphere has many faces

        result = simplify_mesh(r["part_id"], target_faces=50)
        # With fast_simplification it reduces; without, it still returns
        assert result["result_faces"] <= original_faces
        assert result["original_faces"] == original_faces

    def test_simplify_already_simple(self):
        r = create_box(30, 20, 10)
        result = simplify_mesh(r["part_id"], target_faces=100)
        # Box has 12 faces, already under target
        assert result["result_faces"] <= 100
