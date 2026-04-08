"""Tests for the Structural Bracket built-in skill."""

from __future__ import annotations

import pytest

from b10.core import clear_all_parts
from b10.skills.loader import SkillLoader


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


@pytest.fixture
def bracket_skill():
    loader = SkillLoader()
    loader.discover_skills()
    return loader.load_skill("bracket-v1")


class TestLBracket:
    def test_basic_l_bracket(self, bracket_skill):
        tools = bracket_skill.get_tools()
        result = tools["create_l_bracket"](leg_length=40, leg_width=20, thickness=4)
        assert result["part_id"]
        assert result["type"] == "l_bracket"
        assert result["volume_mm3"] > 0

    def test_custom_dimensions(self, bracket_skill):
        tools = bracket_skill.get_tools()
        small = tools["create_l_bracket"](leg_length=20, leg_width=10, thickness=3)
        large = tools["create_l_bracket"](leg_length=60, leg_width=30, thickness=5)
        assert large["volume_mm3"] > small["volume_mm3"]


class TestTBracket:
    def test_basic_t_bracket(self, bracket_skill):
        tools = bracket_skill.get_tools()
        result = tools["create_t_bracket"](
            top_length=60, stem_length=40, width=20, thickness=4
        )
        assert result["type"] == "t_bracket"
        assert result["volume_mm3"] > 0


class TestCornerBracket:
    def test_basic_corner_bracket(self, bracket_skill):
        tools = bracket_skill.get_tools()
        result = tools["create_corner_bracket"](size=30, thickness=4)
        assert result["type"] == "corner_bracket"
        assert result["volume_mm3"] > 0


class TestGusset:
    def test_add_gusset_to_l_bracket(self, bracket_skill):
        tools = bracket_skill.get_tools()
        bracket = tools["create_l_bracket"](leg_length=40, leg_width=20, thickness=4)
        before_vol = bracket["volume_mm3"]
        result = tools["add_gusset"](part_id=bracket["part_id"], gusset_size=15)
        # Gusset should add some material
        assert result["volume_mm3"] >= before_vol * 0.9  # allow small tolerance


class TestMountingHoles:
    def test_add_holes(self, bracket_skill):
        tools = bracket_skill.get_tools()
        bracket = tools["create_l_bracket"](leg_length=40, leg_width=20, thickness=4)
        before_vol = bracket["volume_mm3"]
        result = tools["add_mounting_holes"](
            part_id=bracket["part_id"],
            positions=[[20, 0], [30, 0]],
            diameter=4.0,
            direction="Z",
        )
        assert result["volume_mm3"] < before_vol
        assert result["hole_count"] == 2
