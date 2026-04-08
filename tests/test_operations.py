"""Tests for B-10 boolean operations and modifiers."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts, get_part
from b10.core.primitives import create_box, create_cylinder, create_sphere
from b10.core.operations import (
    boolean_intersect,
    boolean_subtract,
    boolean_union,
    shell,
    shell_open,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestBooleanUnion:
    def test_union_overlapping_boxes(self):
        a = create_box(20, 20, 20)
        b = create_box(20, 20, 20)  # same position, fully overlapping
        result = boolean_union(a["part_id"], b["part_id"])
        # Union of two identical boxes = same volume as one box
        assert result["volume_mm3"] == pytest.approx(20 * 20 * 20, rel=1e-2)

    def test_union_produces_new_part(self):
        a = create_box(10, 10, 10)
        b = create_sphere(5)
        result = boolean_union(a["part_id"], b["part_id"])
        assert result["part_id"] != a["part_id"]
        assert result["part_id"] != b["part_id"]
        # Volume should be >= max of either input
        assert result["volume_mm3"] >= a["volume_mm3"]


class TestBooleanSubtract:
    def test_subtract_creates_hole(self):
        box = create_box(50, 50, 50)
        cyl = create_cylinder(5, 60)  # cylinder taller than box, through-hole
        result = boolean_subtract(box["part_id"], cyl["part_id"])
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["operation"] == "subtract"

    def test_subtract_volume_reduction(self):
        box = create_box(100, 100, 100)
        small_box = create_box(10, 10, 10)
        result = boolean_subtract(box["part_id"], small_box["part_id"])
        expected = 100**3 - 10**3
        assert result["volume_mm3"] == pytest.approx(expected, rel=1e-2)


class TestBooleanIntersect:
    def test_intersect_identical(self):
        a = create_box(30, 30, 30)
        b = create_box(30, 30, 30)
        result = boolean_intersect(a["part_id"], b["part_id"])
        assert result["volume_mm3"] == pytest.approx(30**3, rel=1e-2)

    def test_intersect_smaller_than_either(self):
        a = create_box(40, 40, 40)
        b = create_sphere(15)
        result = boolean_intersect(a["part_id"], b["part_id"])
        assert result["volume_mm3"] <= a["volume_mm3"]
        assert result["volume_mm3"] <= b["volume_mm3"]
        assert result["volume_mm3"] > 0


class TestShell:
    def test_shell_reduces_volume(self):
        box = create_box(50, 50, 50)
        result = shell(box["part_id"], 2.0)
        # Shelled box should have less volume (material removed from inside)
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["wall_thickness_mm"] == 2.0

    def test_shell_invalid_part(self):
        with pytest.raises(ValueError, match="not found"):
            shell("nonexistent", 2.0)


class TestShellOpen:
    def test_shell_open_top(self):
        box = create_box(40, 40, 40)
        result = shell_open(box["part_id"], 2.0, "top")
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["open_face"] == "top"

    def test_shell_open_bottom(self):
        box = create_box(40, 40, 40)
        result = shell_open(box["part_id"], 2.0, "bottom")
        assert result["open_face"] == "bottom"
        assert result["volume_mm3"] > 0

    def test_shell_invalid_face(self):
        box = create_box(40, 40, 40)
        with pytest.raises(ValueError, match="Invalid open_face"):
            shell_open(box["part_id"], 2.0, "invalid")
