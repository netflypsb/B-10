"""Tests for the Electronics Enclosure built-in skill."""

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
def enclosure_skill():
    loader = SkillLoader()
    loader.discover_skills()
    return loader.load_skill("enclosure-v1")


class TestCreateEnclosureBase:
    def test_basic_base(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        result = tools["create_enclosure_base"](
            inner_length=100, inner_width=60, inner_height=30
        )
        assert result["part_id"]
        assert result["type"] == "enclosure_base"
        assert result["volume_mm3"] > 0
        assert result["wall_thickness"] == 2.0

    def test_custom_wall(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        result = tools["create_enclosure_base"](
            inner_length=50, inner_width=50, inner_height=20, wall=3.0
        )
        assert result["wall_thickness"] == 3.0
        # Outer should be 56x56
        bb = result["bounding_box"]
        x_size = bb["size"]["x"]
        y_size = bb["size"]["y"]
        assert x_size == pytest.approx(56, abs=1)
        assert y_size == pytest.approx(56, abs=1)

    def test_invalid_wall_thickness(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        with pytest.raises(ValueError, match="Constraint violations"):
            tools["create_enclosure_base"](
                inner_length=50, inner_width=50, inner_height=20, wall=0.5
            )


class TestCreateEnclosureLid:
    def test_matching_lid(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        lid = tools["create_enclosure_lid"](base_part_id=base["part_id"])
        assert lid["part_id"]
        assert lid["type"] == "enclosure_lid"
        assert lid["volume_mm3"] > 0


class TestPortCutout:
    def test_usb_c_cutout(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        before_vol = base["volume_mm3"]
        result = tools["add_port_cutout"](
            part_id=base["part_id"], port_type="USB-C", face="front"
        )
        assert result["volume_mm3"] < before_vol
        assert result["port_type"] == "USB-C"

    def test_invalid_port_type(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        with pytest.raises(ValueError, match="Unknown port type"):
            tools["add_port_cutout"](
                part_id=base["part_id"], port_type="INVALID_PORT", face="front"
            )


class TestVentilationSlots:
    def test_add_vents(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        before_vol = base["volume_mm3"]
        result = tools["add_ventilation_slots"](
            part_id=base["part_id"], face="right", count=5
        )
        assert result["volume_mm3"] < before_vol
        assert result["slot_count"] == 5


class TestMountingPost:
    def test_add_post(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        before_vol = base["volume_mm3"]
        result = tools["add_mounting_post"](
            part_id=base["part_id"], x=-30, y=-20
        )
        # Post adds volume (minus small hole)
        assert result["volume_mm3"] != before_vol


class TestSnapFit:
    def test_add_snap_fit(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        before_vol = base["volume_mm3"]
        result = tools["add_snap_fit"](
            base_part_id=base["part_id"], y_side="front"
        )
        assert result["volume_mm3"] > before_vol  # clip adds material


class TestPcbStandoff:
    def test_add_standoff(self, enclosure_skill):
        tools = enclosure_skill.get_tools()
        base = tools["create_enclosure_base"](
            inner_length=80, inner_width=60, inner_height=25
        )
        result = tools["add_pcb_standoff"](
            part_id=base["part_id"], x=-30, y=-20, height=3
        )
        assert result["operation"] == "pcb_standoff"


class TestFullEnclosureWorkflow:
    def test_base_lid_ports_vents(self, enclosure_skill):
        """Full workflow: base → lid → ports → vents → standoffs."""
        tools = enclosure_skill.get_tools()

        base = tools["create_enclosure_base"](
            inner_length=100, inner_width=60, inner_height=30
        )
        lid = tools["create_enclosure_lid"](base_part_id=base["part_id"])

        # Add USB-C port
        base2 = tools["add_port_cutout"](
            part_id=base["part_id"], port_type="USB-C", face="front"
        )

        # Add HDMI port
        base3 = tools["add_port_cutout"](
            part_id=base2["part_id"], port_type="HDMI", face="back"
        )

        # Add ventilation
        base4 = tools["add_ventilation_slots"](
            part_id=base3["part_id"], face="right", count=6
        )

        # Add PCB standoffs at four corners
        base5 = tools["add_pcb_standoff"](
            part_id=base4["part_id"], x=-35, y=-20
        )
        base6 = tools["add_pcb_standoff"](
            part_id=base5["part_id"], x=35, y=-20
        )
        base7 = tools["add_pcb_standoff"](
            part_id=base6["part_id"], x=-35, y=20
        )
        final = tools["add_pcb_standoff"](
            part_id=base7["part_id"], x=35, y=20
        )

        assert final["volume_mm3"] > 0
        assert lid["volume_mm3"] > 0
