"""Tests for B-10 comprehensive printability validation."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_sphere
from b10.validation.printability import validate_printability, get_print_report


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestValidatePrintability:
    def test_solid_box_passes_fdm(self):
        r = create_box(30, 20, 10)
        result = validate_printability(r["part_id"], technology="FDM")
        assert result["technology"] == "FDM"
        assert result["check_count"] >= 5
        # A solid box should pass most checks
        assert result["passed_count"] >= 3

    def test_with_printer_profile(self):
        r = create_box(30, 20, 10)
        result = validate_printability(
            r["part_id"], technology="FDM", printer="ender3"
        )
        # Should include build_volume check
        check_names = [c["name"] for c in result["checks"]]
        assert "build_volume" in check_names

    def test_oversized_part_flagged(self):
        r = create_box(300, 300, 300)
        result = validate_printability(
            r["part_id"], technology="FDM", printer="ender3"
        )
        assert result["overall_pass"] is False
        assert any("build volume" in e.lower() for e in result["errors"])

    def test_sla_technology(self):
        r = create_box(30, 20, 10)
        result = validate_printability(r["part_id"], technology="SLA")
        assert result["technology"] == "SLA"

    def test_custom_min_wall(self):
        r = create_box(30, 20, 10)
        result = validate_printability(
            r["part_id"], technology="FDM", min_wall=0.5
        )
        # Should use the custom min_wall
        wall_check = next(
            c for c in result["checks"] if c["name"] == "wall_thickness"
        )
        assert wall_check["detail"]["min_required_mm"] == 0.5


class TestGetPrintReport:
    def test_report_structure(self):
        r = create_box(30, 20, 10)
        result = get_print_report(r["part_id"])
        assert "mesh_stats" in result
        assert "validation" in result
        assert "support_estimate" in result
        assert "technology_defaults" in result
        assert result["mesh_stats"]["face_count"] >= 12

    def test_report_for_sphere(self):
        r = create_sphere(15)
        result = get_print_report(r["part_id"], technology="FDM")
        assert result["mesh_stats"]["face_count"] > 0
        assert "support_estimate" in result
