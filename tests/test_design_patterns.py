"""Tests for B-10 design pattern library."""

from __future__ import annotations

from b10.resources.patterns import PATTERNS, get_pattern, list_patterns


class TestPatternLibrary:
    def test_has_minimum_patterns(self):
        assert len(PATTERNS) >= 10

    def test_snap_fit_cantilever(self):
        p = get_pattern("snap_fit_cantilever")
        assert p is not None
        assert p["name"] == "Cantilever Snap-Fit"
        assert "parameters" in p
        assert "materials" in p
        assert "implementation" in p

    def test_heat_insert_boss(self):
        p = get_pattern("heat_insert_boss")
        assert p is not None
        assert "M3" in p["notes"] or "4.0" in p["notes"]

    def test_unknown_pattern(self):
        assert get_pattern("nonexistent") is None


class TestListPatterns:
    def test_returns_list(self):
        result = list_patterns()
        assert isinstance(result, list)
        assert len(result) >= 10
        assert all("id" in p for p in result)
        assert all("name" in p for p in result)
        assert all("description" in p for p in result)
