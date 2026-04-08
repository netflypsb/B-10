"""Tests for B-10 prompt templates."""

from __future__ import annotations

from b10.prompts.templates import (
    design_part,
    design_enclosure,
    validate_model,
    optimize_for_print,
    design_from_reference,
)


class TestDesignPart:
    def test_returns_message_list(self):
        result = design_part("phone stand", "FDM")
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["role"] == "user"

    def test_includes_description(self):
        result = design_part("gear box housing", "SLA")
        assert "gear box housing" in result[0]["content"]
        assert "SLA" in result[0]["content"]

    def test_includes_constraints(self):
        result = design_part("bracket", "FDM")
        content = result[0]["content"]
        assert "wall thickness" in content.lower()
        assert "overhang" in content.lower()


class TestDesignEnclosure:
    def test_basic_enclosure(self):
        result = design_enclosure(85, 56, 20)
        assert isinstance(result, list)
        content = result[0]["content"]
        assert "85" in content
        assert "56" in content

    def test_with_ports(self):
        result = design_enclosure(85, 56, 20, ports="USB-C, HDMI")
        content = result[0]["content"]
        assert "USB-C" in content
        assert "HDMI" in content

    def test_with_components(self):
        result = design_enclosure(85, 56, 20, components="Raspberry Pi 4")
        assert "Raspberry Pi 4" in result[0]["content"]


class TestValidateModel:
    def test_includes_part_id(self):
        result = validate_model("part_abc123", "FDM")
        content = result[0]["content"]
        assert "part_abc123" in content
        assert "FDM" in content

    def test_includes_fix_guidance(self):
        result = validate_model("part_abc123", "SLA")
        content = result[0]["content"]
        assert "repair_mesh" in content.lower() or "fix" in content.lower()


class TestOptimizeForPrint:
    def test_quality_priority(self):
        result = optimize_for_print("part_abc", "quality")
        content = result[0]["content"]
        assert "quality" in content.lower()
        assert "fillet" in content.lower()

    def test_strength_priority(self):
        result = optimize_for_print("part_abc", "strength")
        assert "strength" in result[0]["content"].lower()

    def test_speed_priority(self):
        result = optimize_for_print("part_abc", "speed")
        assert "speed" in result[0]["content"].lower()

    def test_material_saving(self):
        result = optimize_for_print("part_abc", "material_saving")
        assert "shell" in result[0]["content"].lower()


class TestDesignFromReference:
    def test_includes_measurements(self):
        result = design_from_reference("phone mount", "width=70, height=140")
        content = result[0]["content"]
        assert "width=70" in content
        assert "height=140" in content

    def test_includes_clearance_guidance(self):
        result = design_from_reference("bearing holder", "bore=8mm")
        content = result[0]["content"]
        assert "clearance" in content.lower()
