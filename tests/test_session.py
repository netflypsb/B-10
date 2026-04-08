"""Tests for B-10 session management."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts, _parts
from b10.core.primitives import create_box, create_cylinder
from b10.core.session import (
    _part_names,
    _part_history,
    clear_session,
    duplicate_part,
    get_session_summary,
    list_parts,
    rename_part,
    undo_last,
)


@pytest.fixture(autouse=True)
def clean_session_fixture():
    clear_all_parts()
    _part_names.clear()
    _part_history.clear()
    yield
    clear_all_parts()
    _part_names.clear()
    _part_history.clear()


class TestListParts:
    def test_empty_session(self):
        result = list_parts()
        assert result["part_count"] == 0
        assert result["parts"] == []

    def test_with_parts(self):
        b = create_box(30, 20, 10)
        c = create_cylinder(5, 20)
        result = list_parts()
        assert result["part_count"] == 2
        ids = [p["part_id"] for p in result["parts"]]
        assert b["part_id"] in ids
        assert c["part_id"] in ids


class TestClearSession:
    def test_clears_all(self):
        create_box(30, 20, 10)
        create_box(20, 20, 20)
        result = clear_session()
        assert result["parts_removed"] == 2
        assert len(_parts) == 0
        assert len(_part_names) == 0
        assert len(_part_history) == 0


class TestRenamePart:
    def test_rename(self):
        b = create_box(30, 20, 10)
        result = rename_part(b["part_id"], "Main Housing")
        assert result["new_name"] == "Main Housing"
        assert result["old_name"] == ""

    def test_rename_shows_in_list(self):
        b = create_box(30, 20, 10)
        rename_part(b["part_id"], "My Box")
        result = list_parts()
        part = result["parts"][0]
        assert part["name"] == "My Box"


class TestDuplicatePart:
    def test_creates_copy(self):
        b = create_box(30, 20, 10)
        result = duplicate_part(b["part_id"])
        assert result["part_id"] != b["part_id"]
        assert result["original_part_id"] == b["part_id"]
        assert result["volume_mm3"] == pytest.approx(b["volume_mm3"], rel=0.01)

    def test_copies_name(self):
        b = create_box(30, 20, 10)
        rename_part(b["part_id"], "Original")
        result = duplicate_part(b["part_id"])
        assert _part_names[result["part_id"]] == "Original (copy)"


class TestGetSessionSummary:
    def test_empty(self):
        result = get_session_summary()
        assert result["part_count"] == 0
        assert result["total_volume_mm3"] == 0.0

    def test_with_parts(self):
        create_box(10, 10, 10)
        create_box(20, 20, 20)
        result = get_session_summary()
        assert result["part_count"] == 2
        assert result["total_volume_mm3"] == pytest.approx(1000 + 8000, rel=0.01)


class TestUndoLast:
    def test_undo_empty(self):
        result = undo_last()
        assert "empty" in result["message"].lower()

    def test_undo_removes_last(self):
        b1 = create_box(10, 10, 10)
        _part_history.append(b1["part_id"])
        b2 = create_box(20, 20, 20)
        _part_history.append(b2["part_id"])

        result = undo_last()
        assert result["removed_part_id"] == b2["part_id"]
        assert b2["part_id"] not in _parts
        assert b1["part_id"] in _parts
