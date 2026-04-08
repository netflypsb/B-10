"""Tests for B-10 wall thickness analysis."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_sphere
from b10.core.operations import shell_open
from b10.validation.wall_thickness import check_wall_thickness, get_thickness_map


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestCheckWallThickness:
    def test_solid_box_passes(self):
        """A solid 30mm box should have no thin-wall issues."""
        r = create_box(30, 20, 10)
        result = check_wall_thickness(r["part_id"], min_thickness=1.2)
        assert result["pass"] is True
        assert result["violation_count"] == 0
        # A solid box should report thick walls
        assert result["min_found_mm"] > 1.0

    def test_technology_default(self):
        """Should use technology-specific default when min_thickness=None."""
        r = create_box(30, 20, 10)
        result = check_wall_thickness(r["part_id"], technology="SLA")
        assert result["technology"] == "SLA"
        assert result["min_required_mm"] == 0.5

    def test_thin_shell_detected(self):
        """A shelled box with 0.5mm walls should fail FDM threshold."""
        box = create_box(30, 20, 10)
        shelled = shell_open(box["part_id"], thickness=0.5, open_face="top")
        result = check_wall_thickness(
            shelled["part_id"], min_thickness=1.2, sample_points=100
        )
        # The 0.5mm wall should be detected as too thin for FDM
        assert result["min_found_mm"] < 1.2


class TestGetThicknessMap:
    def test_thickness_map_returns_histogram(self):
        r = create_box(30, 20, 10)
        result = get_thickness_map(r["part_id"], sample_points=50)
        assert result["sample_count"] == 50
        assert result["min_mm"] > 0
        assert "histogram" in result
        assert "bins_mm" in result["histogram"]
        assert "counts" in result["histogram"]
