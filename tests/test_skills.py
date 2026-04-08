"""Tests for B-10 Skill System — schema, loader, base class, and builtins."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from b10.core import clear_all_parts
from b10.skills.schema import (
    SkillManifest,
    load_manifest_file,
    validate_manifest,
)
from b10.skills.base import BaseSkill
from b10.skills.loader import SkillLoader


@pytest.fixture(autouse=True)
def clean_session():
    clear_all_parts()
    yield
    clear_all_parts()


# ---------------------------------------------------------------------------
# Schema validation
# ---------------------------------------------------------------------------


class TestSchemaValidation:
    def test_valid_manifest(self):
        data = {
            "skill_id": "test-v1",
            "name": "Test Skill",
            "version": "1.0.0",
            "description": "A test skill",
            "entry_point": "test_module",
        }
        errors = validate_manifest(data)
        assert errors == []

    def test_missing_required_field(self):
        data = {
            "skill_id": "test-v1",
            "name": "Test Skill",
            # missing version, description, entry_point
        }
        errors = validate_manifest(data)
        assert len(errors) > 0
        assert any("required" in e.lower() for e in errors)

    def test_invalid_skill_id_format(self):
        data = {
            "skill_id": "Invalid ID!",
            "name": "Test",
            "version": "1.0.0",
            "description": "test",
            "entry_point": "mod",
        }
        errors = validate_manifest(data)
        assert len(errors) > 0

    def test_invalid_version_format(self):
        data = {
            "skill_id": "test-v1",
            "name": "Test",
            "version": "bad",
            "description": "test",
            "entry_point": "mod",
        }
        errors = validate_manifest(data)
        assert len(errors) > 0

    def test_valid_with_all_fields(self):
        data = {
            "skill_id": "full-v1",
            "name": "Full Skill",
            "version": "2.1.0",
            "description": "A fully specified skill",
            "author": "Tester",
            "entry_point": "my.module",
            "constraints": {
                "wall": {"min": 1.0, "max": 5.0, "unit": "mm"},
            },
            "materials": ["PLA", "ABS"],
            "manufacturing": ["FDM", "SLA"],
            "required_inputs": ["width", "height"],
            "tools": ["create_thing"],
            "prompts": ["guide_thing"],
            "dependencies": [],
        }
        errors = validate_manifest(data)
        assert errors == []


# ---------------------------------------------------------------------------
# SkillManifest dataclass
# ---------------------------------------------------------------------------


class TestSkillManifest:
    def test_from_dict(self):
        data = {
            "skill_id": "test-v1",
            "name": "Test",
            "version": "1.0.0",
            "description": "desc",
            "entry_point": "mod",
            "materials": ["PLA"],
        }
        m = SkillManifest.from_dict(data)
        assert m.skill_id == "test-v1"
        assert m.materials == ["PLA"]
        assert m.constraints == {}

    def test_to_dict_roundtrip(self):
        data = {
            "skill_id": "test-v1",
            "name": "Test",
            "version": "1.0.0",
            "description": "desc",
            "entry_point": "mod",
        }
        m = SkillManifest.from_dict(data)
        d = m.to_dict()
        assert d["skill_id"] == "test-v1"
        assert d["entry_point"] == "mod"


# ---------------------------------------------------------------------------
# Manifest file loading
# ---------------------------------------------------------------------------


class TestLoadManifestFile:
    def test_load_enclosure_manifest(self):
        path = (
            Path(__file__).parent.parent
            / "src"
            / "b10"
            / "skills"
            / "builtins"
            / "enclosure"
            / "skill.json"
        )
        m = load_manifest_file(path)
        assert m.skill_id == "enclosure-v1"
        assert "wall_thickness" in m.constraints
        assert "USB-C" not in m.tools  # tools are tool names, not ports

    def test_load_nonexistent_file(self):
        with pytest.raises(FileNotFoundError):
            load_manifest_file(Path("/nonexistent/skill.json"))

    def test_load_invalid_manifest(self, tmp_path):
        bad = tmp_path / "skill.json"
        bad.write_text(json.dumps({"skill_id": "INVALID!!!"}))
        with pytest.raises(ValueError, match="Invalid skill manifest"):
            load_manifest_file(bad)


# ---------------------------------------------------------------------------
# Skill Loader
# ---------------------------------------------------------------------------


class TestSkillLoader:
    def test_discover_builtins(self):
        loader = SkillLoader()
        manifests = loader.discover_skills()
        ids = [m.skill_id for m in manifests]
        assert "enclosure-v1" in ids
        assert "bracket-v1" in ids
        assert "pipe-fitting-v1" in ids

    def test_load_enclosure(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("enclosure-v1")
        assert isinstance(skill, BaseSkill)
        tools = skill.get_tools()
        assert "create_enclosure_base" in tools

    def test_load_bracket(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("bracket-v1")
        tools = skill.get_tools()
        assert "create_l_bracket" in tools

    def test_load_pipe_fitting(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("pipe-fitting-v1")
        tools = skill.get_tools()
        assert "create_straight_connector" in tools

    def test_load_unknown_skill(self):
        loader = SkillLoader()
        loader.discover_skills()
        with pytest.raises(ValueError, match="not found"):
            loader.load_skill("nonexistent-v99")

    def test_unload(self):
        loader = SkillLoader()
        loader.discover_skills()
        loader.load_skill("enclosure-v1")
        assert "enclosure-v1" in loader.get_active_skills()
        assert loader.unload_skill("enclosure-v1")
        assert "enclosure-v1" not in loader.get_active_skills()

    def test_idempotent_load(self):
        loader = SkillLoader()
        loader.discover_skills()
        s1 = loader.load_skill("bracket-v1")
        s2 = loader.load_skill("bracket-v1")
        assert s1 is s2


# ---------------------------------------------------------------------------
# BaseSkill constraint validation
# ---------------------------------------------------------------------------


class TestConstraintValidation:
    def test_valid_params(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("enclosure-v1")
        violations = skill.validate_constraints({"wall_thickness": 2.0})
        assert violations == []

    def test_below_min(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("enclosure-v1")
        violations = skill.validate_constraints({"wall_thickness": 0.5})
        assert len(violations) == 1
        assert "below minimum" in violations[0]

    def test_above_max(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("enclosure-v1")
        violations = skill.validate_constraints({"wall_thickness": 10.0})
        assert len(violations) == 1
        assert "above maximum" in violations[0]

    def test_unknown_param_ignored(self):
        loader = SkillLoader()
        loader.discover_skills()
        skill = loader.load_skill("enclosure-v1")
        violations = skill.validate_constraints({"unknown_param": 999})
        assert violations == []
