"""Tests for B-10 overhang analysis."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_sphere, create_cone
from b10.validation.overhang import (
    check_overhangs,
    estimate_support_volume,
    suggest_orientation,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestCheckOverhangs:
    def test_box_no_overhangs(self):
        """A simple box printed along Z has no overhangs."""
        r = create_box(30, 20, 10)
        result = check_overhangs(r["part_id"], max_angle=45.0)
        assert result["needs_supports"] is False
        assert result["overhang_face_count"] == 0

    def test_sphere_has_overhangs(self):
        """A sphere has significant overhang area."""
        r = create_sphere(15)
        result = check_overhangs(r["part_id"], max_angle=45.0)
        # Sphere has faces at all angles, so it should have overhangs
        assert result["overhang_percentage"] > 0

    def test_invalid_direction(self):
        r = create_box(30, 20, 10)
        with pytest.raises(ValueError, match="Invalid print_direction"):
            check_overhangs(r["part_id"], print_direction="W")


class TestEstimateSupportVolume:
    def test_box_zero_support(self):
        r = create_box(30, 20, 10)
        result = estimate_support_volume(r["part_id"])
        assert result["estimated_support_volume_mm3"] == pytest.approx(0, abs=1)

    def test_sphere_support_estimate(self):
        r = create_sphere(15)
        result = estimate_support_volume(r["part_id"])
        # Volume should be present (may be 0 if mesh isn't perfect volume)
        assert "estimated_support_volume_mm3" in result


class TestSuggestOrientation:
    def test_box_any_orientation(self):
        r = create_box(30, 20, 10)
        result = suggest_orientation(r["part_id"])
        assert result["recommended_direction"] in ("X", "Y", "Z")
        assert "all_directions" in result
        assert len(result["all_directions"]) == 3

    def test_flat_box_direction(self):
        """A flat box (big X, big Y, small Z) — all directions have 0% overhang."""
        r = create_box(100, 100, 5)
        result = suggest_orientation(r["part_id"])
        # Box has no overhangs in any direction, so any is valid
        assert result["recommended_direction"] in ("X", "Y", "Z")
        assert result["recommended_overhang_pct"] == 0.0
