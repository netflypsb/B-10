"""Tests for B-10 Phase 2 advanced operations."""

from __future__ import annotations

import math

import pytest

from b10.core import clear_all_parts, get_part
from b10.core.primitives import create_box, create_cylinder, create_sphere
from b10.core.sketches import sketch_circle, sketch_rectangle
from b10.core.operations import (
    add_counterbore_hole,
    add_hole,
    add_slot,
    chamfer_edges,
    extrude_sketch,
    fillet_edges,
    loft_sketches,
    revolve_sketch,
    split_part,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


# ---------------------------------------------------------------------------
# Fillet / Chamfer
# ---------------------------------------------------------------------------


class TestFillet:
    def test_fillet_all_edges(self):
        box = create_box(50, 30, 20)
        result = fillet_edges(box["part_id"], radius=2, edge_filter="all")
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["edges_filleted"] == 12  # box has 12 edges

    def test_fillet_top_edges(self):
        box = create_box(50, 30, 20)
        result = fillet_edges(box["part_id"], radius=3, edge_filter="top")
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["edges_filleted"] == 4

    def test_fillet_bottom_edges(self):
        box = create_box(50, 30, 20)
        result = fillet_edges(box["part_id"], radius=2, edge_filter="bottom")
        assert result["edges_filleted"] == 4

    def test_fillet_invalid_filter(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid edge_filter"):
            fillet_edges(box["part_id"], radius=1, edge_filter="invalid")


class TestChamfer:
    def test_chamfer_all_edges(self):
        box = create_box(50, 30, 20)
        result = chamfer_edges(box["part_id"], length=2, edge_filter="all")
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["edges_chamfered"] == 12

    def test_chamfer_top_edges(self):
        box = create_box(50, 30, 20)
        result = chamfer_edges(box["part_id"], length=2, edge_filter="top")
        assert result["edges_chamfered"] == 4


# ---------------------------------------------------------------------------
# Extrude
# ---------------------------------------------------------------------------


class TestExtrude:
    def test_extrude_rectangle(self):
        sk = sketch_rectangle(30, 20)
        result = extrude_sketch(sk["part_id"], amount=10)
        assert result["volume_mm3"] == pytest.approx(6000, rel=1e-2)

    def test_extrude_circle(self):
        sk = sketch_circle(10)
        result = extrude_sketch(sk["part_id"], amount=50)
        expected = math.pi * 10**2 * 50
        assert result["volume_mm3"] == pytest.approx(expected, rel=1e-2)

    def test_extrude_with_taper(self):
        sk = sketch_rectangle(30, 30)
        result = extrude_sketch(sk["part_id"], amount=20, taper=5)
        # Tapered extrusion should have less volume than straight
        straight = extrude_sketch(
            sketch_rectangle(30, 30)["part_id"], amount=20
        )
        assert result["volume_mm3"] < straight["volume_mm3"]

    def test_extrude_both(self):
        sk = sketch_rectangle(20, 20)
        result = extrude_sketch(sk["part_id"], amount=10, both=True)
        assert result["volume_mm3"] > 0
        bb = result["bounding_box"]
        # Should extend in both directions
        assert bb["min"][2] < 0
        assert bb["max"][2] > 0


# ---------------------------------------------------------------------------
# Revolve
# ---------------------------------------------------------------------------


class TestRevolve:
    def test_revolve_full(self):
        sk = sketch_rectangle(5, 10, x=10)
        result = revolve_sketch(sk["part_id"], axis="Y", arc=360)
        assert result["volume_mm3"] > 0

    def test_revolve_half(self):
        sk = sketch_rectangle(5, 10, x=10)
        full = revolve_sketch(sk["part_id"], axis="Y", arc=360)
        sk2 = sketch_rectangle(5, 10, x=10)
        half = revolve_sketch(sk2["part_id"], axis="Y", arc=180)
        assert half["volume_mm3"] == pytest.approx(full["volume_mm3"] / 2, rel=0.05)

    def test_revolve_invalid_axis(self):
        sk = sketch_rectangle(5, 5, x=10)
        with pytest.raises(ValueError, match="Invalid axis"):
            revolve_sketch(sk["part_id"], axis="W")


# ---------------------------------------------------------------------------
# Loft
# ---------------------------------------------------------------------------


class TestLoft:
    def test_loft_two_circles(self):
        c1 = sketch_circle(10, z=0)
        c2 = sketch_circle(5, z=30)
        result = loft_sketches([c1["part_id"], c2["part_id"]])
        assert result["volume_mm3"] > 0
        assert result["profile_count"] == 2

    def test_loft_ruled(self):
        c1 = sketch_circle(10, z=0)
        c2 = sketch_circle(5, z=30)
        smooth = loft_sketches([c1["part_id"], c2["part_id"]], ruled=False)
        c3 = sketch_circle(10, z=0)
        c4 = sketch_circle(5, z=30)
        ruled = loft_sketches([c3["part_id"], c4["part_id"]], ruled=True)
        # Both should produce non-zero volume
        assert smooth["volume_mm3"] > 0
        assert ruled["volume_mm3"] > 0

    def test_loft_too_few_profiles(self):
        c = sketch_circle(10)
        with pytest.raises(ValueError, match="at least 2"):
            loft_sketches([c["part_id"]])


# ---------------------------------------------------------------------------
# Split
# ---------------------------------------------------------------------------


class TestSplit:
    def test_split_box_in_half(self):
        box = create_box(50, 30, 20)
        result = split_part(box["part_id"], plane="XZ", keep="top")
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"] / 2, rel=1e-2)

    def test_split_keep_bottom(self):
        box = create_box(50, 30, 20)
        result = split_part(box["part_id"], plane="XZ", keep="bottom")
        assert result["volume_mm3"] == pytest.approx(box["volume_mm3"] / 2, rel=1e-2)

    def test_split_invalid_plane(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid plane"):
            split_part(box["part_id"], plane="AB")

    def test_split_invalid_keep(self):
        box = create_box(10, 10, 10)
        with pytest.raises(ValueError, match="Invalid keep"):
            split_part(box["part_id"], plane="XY", keep="middle")


# ---------------------------------------------------------------------------
# Holes & slots
# ---------------------------------------------------------------------------


class TestHoles:
    def test_add_hole_reduces_volume(self):
        box = create_box(50, 50, 50)
        result = add_hole(box["part_id"], radius=5, depth=60, z=25)
        hole_vol = math.pi * 5**2 * 50  # only 50mm actually intersects box
        assert result["volume_mm3"] < box["volume_mm3"]

    def test_add_hole_invalid_direction(self):
        box = create_box(50, 50, 50)
        with pytest.raises(ValueError, match="Invalid direction"):
            add_hole(box["part_id"], radius=5, depth=20, direction="W")

    def test_counterbore_hole(self):
        box = create_box(50, 50, 50)
        result = add_counterbore_hole(
            box["part_id"],
            hole_radius=2.5,
            hole_depth=50,
            cb_radius=5,
            cb_depth=5,
            z=25,
        )
        assert result["volume_mm3"] < box["volume_mm3"]

    def test_add_slot(self):
        box = create_box(50, 50, 50)
        result = add_slot(
            box["part_id"],
            length=30, width=5, depth=3,
            z=25,
        )
        assert result["volume_mm3"] < box["volume_mm3"]
        assert result["operation"] == "slot"
