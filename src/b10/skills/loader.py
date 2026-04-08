"""Skill loader — discovers, validates, and loads B-10 skills at runtime."""

from __future__ import annotations

import importlib
import os
from pathlib import Path
from typing import Any

from b10.skills.base import BaseSkill
from b10.skills.schema import SkillManifest, load_manifest_file


# ---------------------------------------------------------------------------
# Skill discovery paths
# ---------------------------------------------------------------------------

_BUILTINS_DIR = Path(__file__).parent / "builtins"
_USER_SKILLS_DIR = Path(os.environ.get("B10_SKILLS_DIR", Path.home() / ".b10" / "skills"))


class SkillLoader:
    """Discovers and loads B-10 skills."""

    def __init__(self):
        self._loaded_skills: dict[str, BaseSkill] = {}
        self._manifests: dict[str, SkillManifest] = {}

    # ------------------------------------------------------------------
    # Discovery
    # ------------------------------------------------------------------

    def discover_skills(self) -> list[SkillManifest]:
        """Scan all skill sources and return manifests.

        Discovery order:
        1. Built-in skills in src/b10/skills/builtins/
        2. User skills directory ($B10_SKILLS_DIR or ~/.b10/skills/)
        3. Pip-installed skills via entry points (b10.skills group)
        """
        manifests: list[SkillManifest] = []
        seen_ids: set[str] = set()

        # 1. Built-in skills
        for m in self._scan_directory(_BUILTINS_DIR):
            if m.skill_id not in seen_ids:
                manifests.append(m)
                seen_ids.add(m.skill_id)

        # 2. User skills directory
        if _USER_SKILLS_DIR.exists():
            for m in self._scan_directory(_USER_SKILLS_DIR):
                if m.skill_id not in seen_ids:
                    manifests.append(m)
                    seen_ids.add(m.skill_id)

        # 3. Pip entry points
        for m in self._scan_entry_points():
            if m.skill_id not in seen_ids:
                manifests.append(m)
                seen_ids.add(m.skill_id)

        self._manifests = {m.skill_id: m for m in manifests}
        return manifests

    def _scan_directory(self, base_dir: Path) -> list[SkillManifest]:
        """Scan a directory tree for skill.json files."""
        results = []
        if not base_dir.exists():
            return results
        for skill_json in base_dir.rglob("skill.json"):
            try:
                m = load_manifest_file(skill_json)
                results.append(m)
            except (ValueError, FileNotFoundError) as e:
                # Skip invalid manifests but log
                import warnings
                warnings.warn(f"Skipping invalid skill at {skill_json}: {e}")
        return results

    def _scan_entry_points(self) -> list[SkillManifest]:
        """Discover pip-installed skills via entry points."""
        results = []
        try:
            from importlib.metadata import entry_points
            eps = entry_points()
            # Python 3.12+: eps.select(group=...)
            # Python 3.9-3.11: eps.get(group, [])
            if hasattr(eps, "select"):
                skill_eps = eps.select(group="b10.skills")
            else:
                skill_eps = eps.get("b10.skills", [])
            for ep in skill_eps:
                try:
                    mod = ep.load()
                    mod_dir = Path(mod.__file__).parent
                    skill_json = mod_dir / "skill.json"
                    if skill_json.exists():
                        m = load_manifest_file(skill_json)
                        results.append(m)
                except Exception:
                    pass
        except Exception:
            pass
        return results

    # ------------------------------------------------------------------
    # Loading / unloading
    # ------------------------------------------------------------------

    def load_skill(self, skill_id: str) -> BaseSkill:
        """Load a skill by ID, importing its Python module.

        Args:
            skill_id: The skill to load.

        Returns:
            The loaded BaseSkill instance.

        Raises:
            ValueError: If skill_id not found or module fails to load.
        """
        if skill_id in self._loaded_skills:
            return self._loaded_skills[skill_id]

        # Ensure we have discovered skills
        if not self._manifests:
            self.discover_skills()

        if skill_id not in self._manifests:
            available = list(self._manifests.keys())
            raise ValueError(
                f"Skill '{skill_id}' not found. Available: {available}"
            )

        manifest = self._manifests[skill_id]

        # Import the entry point module
        try:
            module = importlib.import_module(manifest.entry_point)
        except ImportError as e:
            raise ValueError(
                f"Failed to import skill '{skill_id}' from "
                f"'{manifest.entry_point}': {e}"
            )

        # Find the skill class (subclass of BaseSkill in the module)
        skill_class = None
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (
                isinstance(attr, type)
                and issubclass(attr, BaseSkill)
                and attr is not BaseSkill
            ):
                skill_class = attr
                break

        if skill_class is None:
            raise ValueError(
                f"No BaseSkill subclass found in '{manifest.entry_point}'"
            )

        # Instantiate
        skill = skill_class(manifest)
        self._loaded_skills[skill_id] = skill
        return skill

    def unload_skill(self, skill_id: str) -> bool:
        """Unload a skill, removing it from active skills.

        Returns True if the skill was loaded and removed.
        """
        if skill_id in self._loaded_skills:
            del self._loaded_skills[skill_id]
            return True
        return False

    def get_active_skills(self) -> list[str]:
        """List currently loaded skill IDs."""
        return list(self._loaded_skills.keys())

    def get_skill(self, skill_id: str) -> BaseSkill | None:
        """Get a loaded skill instance or None."""
        return self._loaded_skills.get(skill_id)

    def get_manifest(self, skill_id: str) -> SkillManifest | None:
        """Get a discovered manifest by skill_id."""
        return self._manifests.get(skill_id)

    def get_all_manifests(self) -> dict[str, SkillManifest]:
        """Get all discovered manifests."""
        if not self._manifests:
            self.discover_skills()
        return dict(self._manifests)
