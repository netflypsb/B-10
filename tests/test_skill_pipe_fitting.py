"""Tests for the Pipe Fitting built-in skill."""

from __future__ import annotations

import math

import pytest

from b10.core import clear_all_parts
from b10.skills.loader import SkillLoader


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


@pytest.fixture
def pipe_skill():
    loader = SkillLoader()
    loader.discover_skills()
    return loader.load_skill("pipe-fitting-v1")


class TestStraightConnector:
    def test_basic_connector(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_straight_connector"](
            inner_diameter=20, length=50, wall_thickness=2
        )
        assert result["part_id"]
        assert result["type"] == "straight_connector"
        assert result["volume_mm3"] > 0
        assert result["inner_diameter"] == 20
        assert result["outer_diameter"] == 24  # 20 + 2*2

    def test_hollow(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_straight_connector"](
            inner_diameter=20, length=50, wall_thickness=2
        )
        # Volume should be less than a solid cylinder of outer_diameter
        solid_vol = math.pi * 12**2 * 50
        assert result["volume_mm3"] < solid_vol

    def test_invalid_wall(self, pipe_skill):
        tools = pipe_skill.get_tools()
        with pytest.raises(ValueError, match="Constraint"):
            tools["create_straight_connector"](
                inner_diameter=20, length=50, wall_thickness=0.5
            )


class TestElbow:
    def test_90_degree_elbow(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_elbow"](inner_diameter=20, angle=90)
        assert result["type"] == "elbow"
        assert result["volume_mm3"] > 0
        assert result["angle_degrees"] == 90

    def test_45_degree_elbow(self, pipe_skill):
        tools = pipe_skill.get_tools()
        r90 = tools["create_elbow"](inner_diameter=20, angle=90)
        r45 = tools["create_elbow"](inner_diameter=20, angle=45)
        assert r45["volume_mm3"] < r90["volume_mm3"]


class TestTee:
    def test_basic_tee(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_tee"](inner_diameter=20)
        assert result["type"] == "tee"
        assert result["volume_mm3"] > 0

    def test_custom_lengths(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_tee"](
            inner_diameter=15, main_length=60, branch_length=30
        )
        assert result["main_length"] == 60
        assert result["branch_length"] == 30


class TestReducer:
    def test_basic_reducer(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_reducer"](
            large_diameter=25, small_diameter=15
        )
        assert result["type"] == "reducer"
        assert result["volume_mm3"] > 0

    def test_reducer_custom_length(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_reducer"](
            large_diameter=25, small_diameter=15, length=40
        )
        assert result["length"] == 40


class TestFlange:
    def test_basic_flange(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_flange"](inner_diameter=20)
        assert result["type"] == "flange"
        assert result["volume_mm3"] > 0
        assert result["bolt_count"] == 4

    def test_custom_bolts(self, pipe_skill):
        tools = pipe_skill.get_tools()
        result = tools["create_flange"](
            inner_diameter=20, bolt_count=6, bolt_diameter=5
        )
        assert result["bolt_count"] == 6
        assert result["bolt_diameter"] == 5
