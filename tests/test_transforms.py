"""Tests for B-10 transform operations."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder
from b10.core.transforms import copy_part, mirror, move, rotate, scale_part


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestMove:
    def test_move_shifts_bounding_box(self):
        box = create_box(10, 10, 10, centered=True)
        result = move(box["part_id"], x=50, y=0, z=0)
        bb = result["bounding_box"]
        assert bb["min"][0] == pytest.approx(45, abs=0.1)
        assert bb["max"][0] == pytest.approx(55, abs=0.1)

    def test_move_preserves_volume(self):
        box = create_box(20, 20, 20)
        result = move(box["part_id"], x=100, y=200, z=300)
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"], rel=1e-4)

    def test_move_zero_is_identity(self):
        box = create_box(10, 10, 10, centered=True)
        result = move(box["part_id"], x=0, y=0, z=0)
        assert result["bounding_box"]["min"][0] == pytest.approx(
            box["bounding_box"]["min"][0], abs=0.1
        )


class TestRotate:
    def test_rotate_preserves_volume(self):
        box = create_box(30, 10, 5)
        result = rotate(box["part_id"], axis="Z", angle=45)
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"], rel=1e-3)

    def test_rotate_90_swaps_axes(self):
        box = create_box(100, 10, 10, centered=True)
        result = rotate(box["part_id"], axis="Z", angle=90)
        bb = result["bounding_box"]
        # After 90° around Z, the long axis (X=100) becomes Y
        assert bb["size"]["y"] == pytest.approx(100, abs=1)
        assert bb["size"]["x"] == pytest.approx(10, abs=1)

    def test_rotate_invalid_axis(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid axis"):
            rotate(box["part_id"], axis="W", angle=45)


class TestScale:
    def test_scale_double(self):
        box = create_box(10, 10, 10)
        result = scale_part(box["part_id"], 2.0)
        # Volume scales as factor^3
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"] * 8, rel=1e-2)

    def test_scale_half(self):
        box = create_box(20, 20, 20)
        result = scale_part(box["part_id"], 0.5)
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"] / 8, rel=1e-2)

    def test_scale_negative_raises(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="positive"):
            scale_part(box["part_id"], -1)


class TestMirror:
    def test_mirror_preserves_volume(self):
        box = create_box(30, 20, 10)
        result = mirror(box["part_id"], plane="YZ")
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"], rel=1e-4)

    def test_mirror_yz_flips_x(self):
        box = create_box(10, 10, 10, centered=False)  # corner at origin
        result = mirror(box["part_id"], plane="YZ")
        bb = result["bounding_box"]
        # Original was 0..10 on X; mirrored should be -10..0
        assert bb["min"][0] == pytest.approx(-10, abs=0.1)
        assert bb["max"][0] == pytest.approx(0, abs=0.1)

    def test_mirror_invalid_plane(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid plane"):
            mirror(box["part_id"], plane="AB")


class TestCopy:
    def test_copy_creates_new_id(self):
        box = create_box(10, 10, 10)
        result = copy_part(box["part_id"])
        assert result["part_id"] != box["part_id"]

    def test_copy_preserves_volume(self):
        cyl = create_cylinder(5, 20)
        result = copy_part(cyl["part_id"])
        assert result["volume_mm3"] == pytest.approx(cyl["volume_mm3"], rel=1e-4)
