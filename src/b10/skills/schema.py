"""Skill manifest schema and validation for B-10.

Every skill must have a skill.json manifest that conforms to the schema
defined here. The SkillManifest dataclass provides typed access.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import jsonschema

# ---------------------------------------------------------------------------
# JSON Schema for skill.json
# ---------------------------------------------------------------------------

SKILL_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["skill_id", "name", "version", "description", "entry_point"],
    "properties": {
        "skill_id": {
            "type": "string",
            "pattern": "^[a-z0-9-]+$",
            "description": "Unique kebab-case identifier",
        },
        "name": {
            "type": "string",
            "description": "Human-readable skill name",
        },
        "version": {
            "type": "string",
            "pattern": r"^\d+\.\d+\.\d+$",
        },
        "description": {
            "type": "string",
            "description": "What this skill enables — shown to the agent",
        },
        "author": {"type": "string"},
        "entry_point": {
            "type": "string",
            "description": "Python module path (e.g., 'b10.skills.builtins.enclosure')",
        },
        "constraints": {
            "type": "object",
            "description": "Domain-specific design constraints as key-value pairs",
            "additionalProperties": {
                "oneOf": [
                    {"type": "string"},
                    {"type": "number"},
                    {
                        "type": "object",
                        "properties": {
                            "min": {"type": "number"},
                            "max": {"type": "number"},
                            "unit": {"type": "string"},
                        },
                    },
                ]
            },
        },
        "materials": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Compatible materials for this skill",
        },
        "manufacturing": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": [
                    "FDM", "SLA", "SLS", "DMLS", "SLM", "MJF",
                    "BinderJet", "CNC",
                ],
            },
            "description": "Compatible manufacturing technologies",
        },
        "required_inputs": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Required input parameters the agent must provide",
        },
        "tools": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Tool names this skill registers",
        },
        "prompts": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Prompt template names this skill provides",
        },
        "dependencies": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Python package dependencies beyond B-10 core",
        },
    },
}


# ---------------------------------------------------------------------------
# SkillManifest dataclass
# ---------------------------------------------------------------------------


@dataclass
class SkillManifest:
    """Typed representation of a skill.json manifest."""

    skill_id: str
    name: str
    version: str
    description: str
    entry_point: str
    author: str = ""
    constraints: dict[str, Any] = field(default_factory=dict)
    materials: list[str] = field(default_factory=list)
    manufacturing: list[str] = field(default_factory=list)
    required_inputs: list[str] = field(default_factory=list)
    tools: list[str] = field(default_factory=list)
    prompts: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    _source_path: Path | None = field(default=None, repr=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any], source_path: Path | None = None) -> SkillManifest:
        """Create a SkillManifest from a validated dict."""
        return cls(
            skill_id=data["skill_id"],
            name=data["name"],
            version=data["version"],
            description=data["description"],
            entry_point=data["entry_point"],
            author=data.get("author", ""),
            constraints=data.get("constraints", {}),
            materials=data.get("materials", []),
            manufacturing=data.get("manufacturing", []),
            required_inputs=data.get("required_inputs", []),
            tools=data.get("tools", []),
            prompts=data.get("prompts", []),
            dependencies=data.get("dependencies", []),
            _source_path=source_path,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize back to a dict (for MCP resource responses)."""
        return {
            "skill_id": self.skill_id,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "entry_point": self.entry_point,
            "author": self.author,
            "constraints": self.constraints,
            "materials": self.materials,
            "manufacturing": self.manufacturing,
            "required_inputs": self.required_inputs,
            "tools": self.tools,
            "prompts": self.prompts,
            "dependencies": self.dependencies,
        }


# ---------------------------------------------------------------------------
# Validation functions
# ---------------------------------------------------------------------------


def validate_manifest(data: dict[str, Any]) -> list[str]:
    """Validate a manifest dict against the skill schema.

    Returns:
        List of error messages (empty = valid).
    """
    errors: list[str] = []
    validator = jsonschema.Draft202012Validator(SKILL_SCHEMA)
    for error in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        path = ".".join(str(p) for p in error.absolute_path) or "(root)"
        errors.append(f"{path}: {error.message}")
    return errors


def load_manifest_file(path: Path) -> SkillManifest:
    """Load and validate a skill.json file.

    Args:
        path: Path to skill.json.

    Returns:
        Validated SkillManifest.

    Raises:
        FileNotFoundError: If file doesn't exist.
        ValueError: If manifest is invalid.
    """
    if not path.exists():
        raise FileNotFoundError(f"Skill manifest not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    errors = validate_manifest(data)
    if errors:
        raise ValueError(
            f"Invalid skill manifest at {path}:\n"
            + "\n".join(f"  - {e}" for e in errors)
        )
    return SkillManifest.from_dict(data, source_path=path)
