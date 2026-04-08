"""Tests for B-10 query/inspection tools."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder, create_sphere
from b10.core.transforms import move
from b10.core.query import (
    check_interference,
    get_cross_section,
    get_edges,
    get_faces,
    measure_distance,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestGetFaces:
    def test_box_has_6_faces(self):
        box = create_box(10, 10, 10)
        result = get_faces(box["part_id"])
        assert result["face_count"] == 6
        for f in result["faces"]:
            assert f["area_mm2"] > 0
            assert "center" in f
            assert "normal" in f

    def test_cylinder_faces(self):
        cyl = create_cylinder(5, 20)
        result = get_faces(cyl["part_id"])
        # Cylinder: top face + bottom face + curved surface = 3 faces
        assert result["face_count"] == 3


class TestGetEdges:
    def test_box_has_12_edges(self):
        box = create_box(20, 20, 20)
        result = get_edges(box["part_id"])
        assert result["edge_count"] == 12
        for e in result["edges"]:
            assert e["length_mm"] > 0


class TestMeasureDistance:
    def test_separated_boxes(self):
        b1 = create_box(10, 10, 10, centered=True)
        b2_raw = create_box(10, 10, 10, centered=True)
        b2 = move(b2_raw["part_id"], x=50)
        result = measure_distance(b1["part_id"], b2["part_id"])
        # Centers are 50mm apart, each box is 10mm wide (5mm half)
        assert result["distance_mm"] == pytest.approx(40, abs=0.5)

    def test_touching_boxes(self):
        b1 = create_box(10, 10, 10, centered=True)
        b2_raw = create_box(10, 10, 10, centered=True)
        b2 = move(b2_raw["part_id"], x=10)
        result = measure_distance(b1["part_id"], b2["part_id"])
        assert result["distance_mm"] == pytest.approx(0, abs=0.1)


class TestCheckInterference:
    def test_overlapping_parts(self):
        b1 = create_box(20, 20, 20)
        b2 = create_box(20, 20, 20)  # same position
        result = check_interference(b1["part_id"], b2["part_id"])
        assert result["interferes"] is True
        assert result["overlap_volume_mm3"] > 0

    def test_separated_parts(self):
        b1 = create_box(10, 10, 10, centered=True)
        b2_raw = create_box(10, 10, 10, centered=True)
        b2 = move(b2_raw["part_id"], x=50)
        result = check_interference(b1["part_id"], b2["part_id"])
        assert result["interferes"] is False


class TestCrossSection:
    def test_box_cross_section(self):
        box = create_box(30, 20, 10)
        result = get_cross_section(box["part_id"], plane="XY", offset=0)
        assert result["part_id"] is not None
        assert result["area_mm2"] > 0

    def test_invalid_plane(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid plane"):
            get_cross_section(box["part_id"], plane="AB")
