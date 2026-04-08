"""Tests for B-10 2D sketch creation tools."""

from __future__ import annotations

import math

import pytest

from b10.core import clear_all_parts, get_part
from b10.core.sketches import (
    sketch_circle,
    sketch_polygon,
    sketch_rectangle,
    sketch_regular_polygon,
    sketch_rounded_rectangle,
    sketch_slot,
    sketch_text,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestSketchRectangle:
    def test_basic_rectangle(self):
        r = sketch_rectangle(30, 20)
        assert r["type"] == "sketch_rectangle"
        assert r["area_mm2"] == pytest.approx(600, rel=1e-3)

    def test_rectangle_on_xz(self):
        r = sketch_rectangle(10, 10, plane="XZ")
        assert r["plane"] == "XZ"
        assert r["area_mm2"] == pytest.approx(100, rel=1e-3)

    def test_rectangle_positioned(self):
        r = sketch_rectangle(10, 10, z=50)
        assert r["position"]["z"] == 50


class TestSketchCircle:
    def test_basic_circle(self):
        r = sketch_circle(10)
        expected = math.pi * 10**2
        assert r["area_mm2"] == pytest.approx(expected, rel=1e-2)

    def test_circle_on_yz(self):
        r = sketch_circle(5, plane="YZ")
        assert r["plane"] == "YZ"


class TestSketchPolygon:
    def test_triangle(self):
        r = sketch_polygon([[0, 0], [10, 0], [5, 10]])
        assert r["vertex_count"] == 3
        assert r["area_mm2"] > 0

    def test_too_few_points(self):
        with pytest.raises(ValueError, match="at least 3"):
            sketch_polygon([[0, 0], [10, 0]])


class TestSketchRoundedRectangle:
    def test_basic(self):
        r = sketch_rounded_rectangle(30, 20, 3)
        assert r["type"] == "sketch_rounded_rectangle"
        # Area should be less than a perfect rectangle due to rounded corners
        assert r["area_mm2"] < 600
        assert r["area_mm2"] > 0


class TestSketchSlot:
    def test_basic_slot(self):
        r = sketch_slot(30, 10)
        assert r["type"] == "sketch_slot"
        assert r["area_mm2"] > 0


class TestSketchRegularPolygon:
    def test_hexagon(self):
        r = sketch_regular_polygon(10, 6)
        assert r["type"] == "sketch_regular_polygon"
        assert r["area_mm2"] > 0

    def test_too_few_sides(self):
        with pytest.raises(ValueError, match="at least 3"):
            sketch_regular_polygon(10, 2)


class TestSketchText:
    def test_basic_text(self):
        r = sketch_text("B10", 20)
        assert r["type"] == "sketch_text"
        assert r["area_mm2"] > 0
        assert r["text"] == "B10"


class TestSketchPlanes:
    def test_invalid_plane(self):
        with pytest.raises(ValueError, match="Invalid plane"):
            sketch_rectangle(10, 10, plane="INVALID")

    def test_alias_top(self):
        r = sketch_circle(5, plane="top")
        assert r["area_mm2"] > 0

    def test_alias_front(self):
        r = sketch_rectangle(10, 10, plane="front")
        assert r["area_mm2"] > 0
