"""Tests for B-10 error handling."""

from __future__ import annotations

from b10.core.errors import (
    B10Error,
    ExportError,
    GeometryError,
    PartNotFoundError,
    ValidationError,
    wrap_geometry_error,
)


class TestB10Error:
    def test_base_error(self):
        e = B10Error("Something failed", "Try something else")
        assert e.message == "Something failed"
        assert e.suggestion == "Try something else"
        d = e.to_dict()
        assert d["error"] == "Something failed"
        assert d["suggestion"] == "Try something else"

    def test_no_suggestion(self):
        e = B10Error("Failed")
        d = e.to_dict()
        assert "suggestion" not in d


class TestPartNotFoundError:
    def test_with_available(self):
        e = PartNotFoundError("part_xyz", available=["part_a", "part_b"])
        assert "part_xyz" in e.message
        d = e.to_dict()
        assert "part_a" in d["suggestion"]

    def test_without_available(self):
        e = PartNotFoundError("part_xyz")
        assert e.suggestion is None


class TestGeometryError:
    def test_fillet_error(self):
        e = GeometryError("fillet", "radius too large")
        assert "fillet" in e.message.lower()
        assert "smaller" in e.suggestion.lower()

    def test_boolean_error(self):
        e = GeometryError("boolean_subtract", "no intersection")
        assert "overlap" in e.suggestion.lower()


class TestValidationError:
    def test_with_errors(self):
        e = ValidationError("Validation failed", errors=["thin walls", "overhangs"])
        assert len(e.errors) == 2


class TestExportError:
    def test_export_error(self):
        e = ExportError("STL", "mesh is empty")
        assert "STL" in e.message


class TestWrapGeometryError:
    def test_wraps_exception(self):
        d = wrap_geometry_error("fillet", ValueError("radius too big"))
        assert "error" in d
        assert "suggestion" in d
