"""Tests for B-10 pattern tools."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder
from b10.core.transforms import (
    circular_pattern,
    linear_pattern,
    mirror_pattern,
    rectangular_pattern,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestLinearPattern:
    def test_linear_3_copies(self):
        box = create_box(5, 5, 5)
        result = linear_pattern(box["part_id"], direction="X", spacing=20, count=3)
        # 3 non-overlapping copies → volume = 3 * single
        assert result["volume_mm3"] == pytest.approx(3 * box["volume_mm3"], rel=1e-2)
        assert result["count"] == 3

    def test_linear_single_copy(self):
        box = create_box(10, 10, 10)
        result = linear_pattern(box["part_id"], count=1)
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"], rel=1e-3)

    def test_linear_invalid_direction(self):
        box = create_box(5, 5, 5)
        with pytest.raises(ValueError, match="Invalid direction"):
            linear_pattern(box["part_id"], direction="W", count=2)


class TestRectangularPattern:
    def test_2x2_grid(self):
        cyl = create_cylinder(3, 10)
        result = rectangular_pattern(
            cyl["part_id"], x_spacing=20, y_spacing=20, x_count=2, y_count=2
        )
        assert result["total_copies"] == 4
        # 4 non-overlapping cylinders
        assert result["volume_mm3"] == pytest.approx(4 * cyl["volume_mm3"], rel=1e-2)


class TestCircularPattern:
    def test_circular_4_copies(self):
        box = create_box(5, 5, 5, centered=False)
        result = circular_pattern(box["part_id"], count=4, axis="Z")
        assert result["count"] == 4
        assert result["volume_mm3"] > 0

    def test_circular_with_radius(self):
        box = create_box(3, 3, 3)
        result = circular_pattern(box["part_id"], count=6, radius=30, axis="Z")
        # 6 non-overlapping copies at radius 30
        assert result["volume_mm3"] == pytest.approx(6 * box["volume_mm3"], rel=1e-2)


class TestMirrorPattern:
    def test_mirror_doubles_volume(self):
        box = create_box(10, 10, 10, centered=False)
        result = mirror_pattern(box["part_id"], plane="YZ")
        assert result["volume_mm3"] == pytest.approx(2 * box["volume_mm3"], rel=1e-2)

    def test_mirror_invalid_plane(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid plane"):
            mirror_pattern(box["part_id"], plane="AB")
