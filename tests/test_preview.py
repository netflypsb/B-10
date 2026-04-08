"""Tests for B-10 SVG preview rendering."""

from __future__ import annotations

import os

import pytest

from b10.core import clear_all_parts
from b10.core.primitives import create_box, create_cylinder
from b10.export.preview import render_preview, render_orthographic


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


class TestRenderPreview:
    def test_isometric_view(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = render_preview(r["part_id"], view="isometric")
        assert result["format"] == "SVG"
        assert result["view"] == "isometric"
        assert os.path.exists(result["file_path"])
        assert result["file_path"].endswith(".svg")

    def test_front_view(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = render_preview(r["part_id"], view="front")
        assert result["view"] == "front"
        assert os.path.exists(result["file_path"])

    def test_top_view(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = render_preview(r["part_id"], view="top")
        assert result["view"] == "top"

    def test_custom_filename(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = render_preview(r["part_id"], filename="custom.svg")
        assert result["file_path"].endswith("custom.svg")

    def test_invalid_view(self):
        r = create_box(30, 20, 10)
        with pytest.raises(ValueError, match="Unknown view"):
            render_preview(r["part_id"], view="diagonal")


class TestRenderOrthographic:
    def test_default_views(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = render_orthographic(r["part_id"])
        assert result["views"] == ["front", "top", "right"]
        assert len(result["files"]) == 3
        for f in result["files"]:
            assert os.path.exists(f["file_path"])

    def test_custom_views(self, tmp_path, monkeypatch):
        monkeypatch.setenv("B10_WORKSPACE", str(tmp_path))
        r = create_box(30, 20, 10)
        result = render_orthographic(r["part_id"], views=["front", "top"])
        assert len(result["files"]) == 2
