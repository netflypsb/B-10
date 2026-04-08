"""Base skill class that all B-10 skills must extend."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Callable

from b10.skills.schema import SkillManifest


class BaseSkill(ABC):
    """Base class for B-10 domain skills.

    Every skill must:
    1. Implement get_tools() returning a dict of tool_name -> callable
    2. Optionally implement get_prompts() for domain-specific prompt templates
    3. Optionally implement get_resources() for domain-specific data
    4. Have a companion skill.json manifest in the same directory
    """

    def __init__(self, manifest: SkillManifest):
        self.manifest = manifest
        self.skill_id = manifest.skill_id
        self.constraints = manifest.constraints
        self.materials = manifest.materials
        self.manufacturing = manifest.manufacturing

    @abstractmethod
    def get_tools(self) -> dict[str, Callable]:
        """Return dict of tool_name -> tool_function.

        Each function will be registered as an MCP tool with the prefix
        'skill_{skill_id}_'. For example, a tool 'create_enclosure' in
        skill 'enclosure-v1' becomes 'skill_enclosure_v1_create_enclosure'.
        """
        ...

    def get_prompts(self) -> dict[str, dict]:
        """Return dict of prompt_name -> prompt_definition.
        Optional. Override to provide domain-specific prompt templates.
        """
        return {}

    def get_resources(self) -> dict[str, Any]:
        """Return dict of resource_uri -> resource_data.
        Optional. Override to provide domain-specific data.
        """
        return {}

    def validate_constraints(self, params: dict) -> list[str]:
        """Check design parameters against skill constraints.
        Returns list of violation messages (empty = valid).
        """
        violations = []
        for key, constraint in self.constraints.items():
            if isinstance(constraint, dict) and key in params:
                value = params[key]
                if "min" in constraint and value < constraint["min"]:
                    unit = constraint.get("unit", "")
                    violations.append(
                        f"{key}={value} below minimum {constraint['min']}{unit}"
                    )
                if "max" in constraint and value > constraint["max"]:
                    unit = constraint.get("unit", "")
                    violations.append(
                        f"{key}={value} above maximum {constraint['max']}{unit}"
                    )
        return violations
