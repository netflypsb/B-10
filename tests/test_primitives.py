"""Tests for B-10 primitive creation tools."""

from __future__ import annotations

import math

import pytest

from b10.core import clear_all_parts, get_part, list_all_parts
from b10.core.primitives import (
    create_box,
    create_cone,
    create_cylinder,
    create_sphere,
    create_torus,
    create_wedge,
)


@pytest.fixture(autouse=True)
def clean_session():
    """Clear all parts before and after each test."""
    clear_all_parts()
    yield
    clear_all_parts()


class TestCreateBox:
    def test_basic_box(self):
        result = create_box(50, 30, 20)
        assert "part_id" in result
        assert result["type"] == "box"
        assert result["dimensions"] == {"length": 50, "width": 30, "height": 20}
        assert result["volume_mm3"] == pytest.approx(50 * 30 * 20, rel=1e-3)

    def test_box_centered(self):
        result = create_box(100, 100, 100, centered=True)
        bb = result["bounding_box"]
        assert bb["min"][0] == pytest.approx(-50, abs=0.1)
        assert bb["max"][0] == pytest.approx(50, abs=0.1)

    def test_box_corner_at_origin(self):
        result = create_box(100, 100, 100, centered=False)
        bb = result["bounding_box"]
        assert bb["min"][0] == pytest.approx(0, abs=0.1)
        assert bb["min"][1] == pytest.approx(0, abs=0.1)
        assert bb["min"][2] == pytest.approx(0, abs=0.1)

    def test_box_registered(self):
        result = create_box(10, 10, 10)
        part = get_part(result["part_id"])
        assert part is not None


class TestCreateCylinder:
    def test_basic_cylinder(self):
        result = create_cylinder(10, 50)
        expected_vol = math.pi * 10**2 * 50
        assert result["volume_mm3"] == pytest.approx(expected_vol, rel=1e-2)

    def test_cylinder_centered(self):
        result = create_cylinder(10, 100, centered=True)
        bb = result["bounding_box"]
        assert bb["min"][2] == pytest.approx(-50, abs=0.1)
        assert bb["max"][2] == pytest.approx(50, abs=0.1)

    def test_cylinder_base_at_origin(self):
        result = create_cylinder(10, 100, centered=False)
        bb = result["bounding_box"]
        assert bb["min"][2] == pytest.approx(0, abs=0.1)


class TestCreateSphere:
    def test_basic_sphere(self):
        result = create_sphere(25)
        expected_vol = (4 / 3) * math.pi * 25**3
        assert result["volume_mm3"] == pytest.approx(expected_vol, rel=1e-2)

    def test_sphere_centered(self):
        result = create_sphere(10)
        bb = result["bounding_box"]
        assert bb["min"][0] == pytest.approx(-10, abs=0.1)
        assert bb["max"][0] == pytest.approx(10, abs=0.1)


class TestCreateCone:
    def test_pointed_cone(self):
        result = create_cone(10, 0, 30)
        expected_vol = (1 / 3) * math.pi * 10**2 * 30
        assert result["volume_mm3"] == pytest.approx(expected_vol, rel=1e-2)

    def test_frustum(self):
        result = create_cone(20, 10, 40)
        assert result["volume_mm3"] > 0
        assert result["type"] == "cone"


class TestCreateTorus:
    def test_basic_torus(self):
        result = create_torus(20, 5)
        expected_vol = 2 * math.pi**2 * 20 * 5**2
        assert result["volume_mm3"] == pytest.approx(expected_vol, rel=1e-2)


class TestCreateWedge:
    def test_basic_wedge(self):
        result = create_wedge(40, 20, 15)
        assert result["volume_mm3"] > 0
        assert result["type"] == "wedge"


class TestPartRegistry:
    def test_multiple_parts_listed(self):
        create_box(10, 10, 10)
        create_cylinder(5, 20)
        create_sphere(8)
        parts = list_all_parts()
        assert len(parts) == 3

    def test_clear_session(self):
        create_box(10, 10, 10)
        create_box(20, 20, 20)
        count = clear_all_parts()
        assert count == 2
        assert len(list_all_parts()) == 0

    def test_get_nonexistent_part(self):
        with pytest.raises(ValueError, match="not found"):
            get_part("nonexistent_id")
