"""Tests for B-10 build volume checks."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box
from b10.validation.build_volume import (
    check_build_volume,
    list_printer_profiles,
    suggest_scaling,
    suggest_splitting,
)


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestCheckBuildVolume:
    def test_small_box_fits_ender3(self):
        r = create_box(100, 100, 100)
        result = check_build_volume(r["part_id"], printer_profile="ender3")
        assert result["fits"] is True
        assert result["printer"] == "Creality Ender 3"
        assert all(v >= 0 for v in result["margins"].values())

    def test_large_box_doesnt_fit_ender3(self):
        """A 300mm box should not fit in Ender 3 (220x220x250)."""
        r = create_box(300, 300, 300)
        result = check_build_volume(r["part_id"], printer_profile="ender3")
        assert result["fits"] is False
        assert len(result["violations"]) > 0

    def test_custom_build_volume(self):
        r = create_box(50, 50, 50)
        result = check_build_volume(r["part_id"], x=100, y=100, z=100)
        assert result["fits"] is True

    def test_custom_volume_too_small(self):
        r = create_box(50, 50, 50)
        result = check_build_volume(r["part_id"], x=30, y=30, z=30)
        assert result["fits"] is False

    def test_unknown_printer(self):
        r = create_box(50, 50, 50)
        with pytest.raises(ValueError, match="Unknown printer"):
            check_build_volume(r["part_id"], printer_profile="nonexistent")

    def test_no_profile_no_dims(self):
        r = create_box(50, 50, 50)
        with pytest.raises(ValueError):
            check_build_volume(r["part_id"])


class TestSuggestScaling:
    def test_already_fits(self):
        r = create_box(100, 100, 100)
        result = suggest_scaling(r["part_id"], printer_profile="bambu_x1c")
        assert result["already_fits"] is True
        assert result["suggested_scale"] == 1.0

    def test_needs_scaling(self):
        r = create_box(300, 300, 300)
        result = suggest_scaling(r["part_id"], printer_profile="ender3")
        assert result["already_fits"] is False
        assert result["suggested_scale"] < 1.0
        assert result["suggested_scale"] > 0


class TestSuggestSplitting:
    def test_already_fits(self):
        r = create_box(100, 100, 100)
        result = suggest_splitting(r["part_id"], printer_profile="bambu_x1c")
        assert result["already_fits"] is True
        assert len(result["suggested_splits"]) == 0

    def test_needs_splitting(self):
        r = create_box(500, 100, 100)
        result = suggest_splitting(r["part_id"], printer_profile="ender3")
        assert result["already_fits"] is False
        assert len(result["suggested_splits"]) > 0
        assert result["total_pieces"] >= 2


class TestListPrinterProfiles:
    def test_profiles_returned(self):
        result = list_printer_profiles()
        assert result["profile_count"] >= 8
        assert "ender3" in result["profiles"]
        assert "bambu_x1c" in result["profiles"]
        p = result["profiles"]["ender3"]
        assert p["name"] == "Creality Ender 3"
        assert p["build_volume"]["x"] == 220
