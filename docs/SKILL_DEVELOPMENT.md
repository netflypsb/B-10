# Skill Development Guide

This guide walks you through creating a B-10 skill from scratch. Skills are self-contained plugins that add domain-specific CAD tools to B-10.

## What is a Skill?

A skill is a Python package with:
- A `skill.json` manifest describing metadata and tools
- A Python module implementing the tool functions
- Optional constraints, parameters, and defaults

## Skill Anatomy

```
my-skill-v1/
├── skill.json          # Manifest (required)
└── my_skill.py         # Implementation (required)
```

### skill.json

```json
{
  "name": "my-skill-v1",
  "version": "1.0.0",
  "description": "Short description of what this skill does",
  "author": "Your Name",
  "module": "my_skill",
  "tools": [
    {
      "name": "create_widget",
      "description": "Create a widget with specified dimensions",
      "parameters": {
        "width": {"type": "number", "description": "Widget width in mm"},
        "height": {"type": "number", "description": "Widget height in mm"},
        "depth": {"type": "number", "description": "Widget depth in mm", "default": 10}
      }
    }
  ],
  "constraints": {
    "min_wall_thickness_mm": 1.5,
    "min_feature_size_mm": 0.5
  },
  "parameters": {
    "material": {
      "type": "string",
      "default": "PLA",
      "description": "Target material"
    }
  }
}
```

### Python Module

```python
"""My custom skill for B-10."""

from b10.core.primitives import create_box, create_cylinder
from b10.core.operations import boolean_subtract, fillet, shell
from b10.core.transforms import move
from b10.core import get_part, register_part, get_bbox_dict


def create_widget(width: float, height: float, depth: float = 10) -> dict:
    """Create a widget.

    Args:
        width: Widget width in mm.
        height: Widget height in mm.
        depth: Widget depth in mm.

    Returns:
        Dict with part_id, volume, bounding_box.
    """
    # Use B-10 core tools to build the geometry
    base = create_box(width, height, depth)
    result = fillet(base["part_id"], radius=1.0)

    return result
```

## Step-by-Step Tutorial: Bracket Skill

### 1. Create the Directory

```
bracket-v1/
├── skill.json
└── bracket.py
```

### 2. Write skill.json

```json
{
  "name": "bracket-v1",
  "version": "1.0.0",
  "description": "L-bracket and T-bracket creation tools",
  "author": "B-10 Community",
  "module": "bracket",
  "tools": [
    {
      "name": "create_l_bracket",
      "description": "Create an L-shaped mounting bracket",
      "parameters": {
        "width": {"type": "number", "description": "Bracket width in mm"},
        "height": {"type": "number", "description": "Vertical leg height in mm"},
        "depth": {"type": "number", "description": "Horizontal leg depth in mm"},
        "thickness": {"type": "number", "description": "Material thickness in mm", "default": 3.0}
      }
    }
  ]
}
```

### 3. Implement the Tool

```python
"""Bracket skill for B-10."""

from b10.core.primitives import create_box
from b10.core.operations import boolean_union, fillet


def create_l_bracket(
    width: float, height: float, depth: float, thickness: float = 3.0
) -> dict:
    vertical = create_box(width, thickness, height)
    horizontal = create_box(width, depth, thickness)

    # Union the two legs
    result = boolean_union(vertical["part_id"], horizontal["part_id"])

    # Fillet the inner corner
    result = fillet(result["part_id"], radius=thickness / 2)

    return result
```

### 4. Install the Skill

**Option A: Built-in (add to B-10 source)**
```
Copy your skill folder to: src/b10/skills/builtin/bracket-v1/
```

**Option B: From a local directory**
```python
# In your agent conversation:
# "Load the skill from /path/to/bracket-v1"
```

### 5. Use the Skill

```
Agent: "Load the bracket skill and create an L-bracket 40mm wide, 50mm tall, 30mm deep"

→ load_skill("bracket-v1")
→ create_l_bracket(width=40, height=50, depth=30)
```

## Using B-10 Core Functions

Skills have full access to B-10's core functions:

| Module | Functions |
|---|---|
| `b10.core.primitives` | `create_box`, `create_cylinder`, `create_sphere`, `create_cone`, `create_torus` |
| `b10.core.operations` | `boolean_union`, `boolean_subtract`, `fillet`, `chamfer`, `shell`, `extrude`, `revolve` |
| `b10.core.transforms` | `move`, `rotate`, `scale_part`, `mirror`, `linear_pattern`, `circular_pattern` |
| `b10.core.sketches` | `sketch_rectangle`, `sketch_circle`, `sketch_polygon` |
| `b10.core.query` | `get_faces`, `get_edges`, `measure_distance` |
| `b10.core` | `get_part`, `register_part`, `get_bbox_dict` |

## Constraints

Define manufacturing constraints in `skill.json`:

```json
"constraints": {
  "min_wall_thickness_mm": 1.5,
  "min_hole_diameter_mm": 2.0,
  "max_overhang_angle_deg": 45
}
```

The agent can validate against these with `validate_against_skill(part_id, skill_name)`.

## Testing Your Skill

```python
# tests/test_my_skill.py
import pytest
from b10.core import clear_all_parts
from b10.skills.loader import SkillLoader

@pytest.fixture(autouse=True)
def clean():
    clear_all_parts()
    yield
    clear_all_parts()

def test_load_skill():
    loader = SkillLoader()
    skills = loader.discover_skills()
    assert "my-skill-v1" in [s["name"] for s in skills]

def test_create_widget():
    from my_skill import create_widget
    result = create_widget(20, 15, 10)
    assert result["volume_mm3"] > 0
```

## Publishing as a pip Package

1. Create a `pyproject.toml`:
```toml
[project]
name = "b10-skill-my-skill"
version = "1.0.0"
dependencies = ["b10-mcp"]

[project.entry-points."b10.skills"]
my-skill-v1 = "my_skill"
```

2. Build and publish:
```bash
uv build
uv publish
```

Users can then install with:
```bash
pip install b10-skill-my-skill
```
