# B-10: Universal CAD Engine for AI Agents

**B-10** is an MCP (Model Context Protocol) server that gives any AI agent the power to design production-ready 3D-printable parts. No GUI, no paid CAD software — just prompt your agent, and B-10 produces STEP, STL, or 3MF files ready for the printer.

**86 tools** | **5 guided prompts** | **22+ knowledge resources** | **3 built-in skills** | **277+ tests**

---

## One-Prompt Setup

**Copy the prompt below, paste it into your AI agent (Claude, Cursor, Windsurf, etc.), and B-10 will be ready in minutes.**

> ### Setup Prompt — Copy Everything Below This Line
>
> ```
> Set up the B-10 CAD Engine MCP server on my system. Follow these steps exactly:
>
> 1. CLONE: Run `git clone https://github.com/netflypsb/B-10.git` in a suitable directory (e.g., ~/tools/ or C:\tools\).
>
> 2. INSTALL: cd into the B-10 directory and run `pip install -e .`
>    - If pip fails, try: `pip install -e ".[dev]"` or `uv pip install -e .`
>    - This installs build123d (CAD kernel), FastMCP, trimesh, numpy, and lib3mf.
>
> 3. VERIFY: Run `python -c "from b10.server import mcp; print('B-10 OK')"` to confirm installation.
>
> 4. CONFIGURE MCP: Add B-10 to my MCP server configuration.
>
>    For Claude Desktop / Claude Code, add to the MCP config file:
>    {
>      "mcpServers": {
>        "b10": {
>          "command": "b10-server"
>        }
>      }
>    }
>
>    For Cursor, add to .cursor/mcp.json:
>    {
>      "mcpServers": {
>        "b10": {
>          "command": "b10-server"
>        }
>      }
>    }
>
>    For Windsurf, add to the MCP config:
>    {
>      "mcpServers": {
>        "b10": {
>          "command": "b10-server"
>        }
>      }
>    }
>
>    Alternative (using uv without global install):
>    {
>      "mcpServers": {
>        "b10": {
>          "command": "uv",
>          "args": ["run", "--directory", "<FULL_PATH_TO_B10_DIRECTORY>", "b10-server"],
>          "env": { "B10_WORKSPACE": "./b10-output" }
>        }
>      }
>    }
>    Replace <FULL_PATH_TO_B10_DIRECTORY> with the actual path where B-10 was cloned.
>
> 5. TEST: After configuring, restart your AI client and ask me to run b10_create_box(length=20, width=20, height=20) to verify B-10 tools are available.
>
> Report each step's result as you go. If any step fails, show the error and try the alternative approach.
> ```

---

## Quick Start (Manual Setup)

If you prefer to set up B-10 yourself, or if your agent needs help:

### 1. Prerequisites

- **Python 3.11+** — [Download Python](https://www.python.org/downloads/)
- **pip** or **uv** — package installer

### 2. Install B-10

```bash
git clone https://github.com/netflypsb/B-10.git
cd B-10
pip install -e .
```

Or with [uv](https://docs.astral.sh/uv/) (faster):
```bash
uv pip install -e .
```

### 3. Verify Installation

```bash
python -c "from b10.server import mcp; print('B-10 is ready')"
```

You should see `B-10 is ready`. If not, check that Python 3.11+ is on your PATH.

### 4. Configure Your MCP Client

#### Claude Desktop / Claude Code

Add to your MCP configuration file:

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **Linux**: `~/.config/claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "b10": {
      "command": "b10-server"
    }
  }
}
```

#### Cursor

Add to `.cursor/mcp.json` in your project or global config:

```json
{
  "mcpServers": {
    "b10": {
      "command": "b10-server"
    }
  }
}
```

#### Windsurf

Add to your MCP server configuration:

```json
{
  "mcpServers": {
    "b10": {
      "command": "b10-server"
    }
  }
}
```

#### Alternative: Run with uv (No Global Install)

If you don't want to install B-10 globally:

```json
{
  "mcpServers": {
    "b10": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/B-10", "b10-server"],
      "env": {
        "B10_WORKSPACE": "./b10-output"
      }
    }
  }
}
```

Replace `/path/to/B-10` with the full path to where you cloned the repository.

### 5. Restart Your Client

Restart your AI client (Claude Desktop, Cursor, Windsurf) to load the new MCP server. Then try:

> "Create a 50x30x20mm box, fillet all edges at 2mm, and export as STEP and STL."

---

## Features

### Geometry Engine (48 tools)
- **Primitives**: Box, cylinder, sphere, cone, torus, wedge
- **Boolean Operations**: Union, subtract, intersect
- **Sketches**: Rectangle, circle, polygon, rounded rectangle, slot, text, regular polygon
- **Modifiers**: Fillet, chamfer, shell, extrude, revolve, loft, sweep
- **Features**: Holes, counterbore holes, slots
- **Transforms**: Move, rotate, scale, mirror, copy
- **Patterns**: Linear, rectangular, circular, mirror

### Manufacturing Validation (14 tools)
- **Mesh Analysis**: Watertight, manifold, normals, repair, simplify
- **Wall Thickness**: Sampling-based analysis with technology-specific minimums
- **Overhang Detection**: Face-normal analysis, support volume estimation, orientation suggestion
- **Build Volume**: 10 built-in printer profiles, fit/scale/split checks
- **Printability**: Comprehensive validation orchestrating all checks

### Export (7 tools)
- **STEP**: Production CAD format
- **STL**: Universal 3D printing format
- **3MF**: Modern format with metadata, materials, and assemblies
- **SVG Preview**: 7 view angles + orthographic + cross-section

### Knowledge Resources (22+)
- **Materials**: 17 materials (PLA, ABS, PETG, Nylon, TPU, CF-Nylon, PC, PEEK, resins, metals) with properties, print settings, and guidance
- **Design Patterns**: 10 patterns (snap-fit, living hinge, press-fit, screw boss, heat insert, ventilation, cable clip, PCB guide, stacking, label recess)
- **Standards**: Metric screws (M2-M10), 16 connector/port dimensions, 11 bearing types, 13 pipe standards
- **Printer Profiles**: Ender 3, Prusa MK4, Bambu X1C/A1/P1S, Voron 2.4, Formlabs Form 4, Elegoo Mars 4, and more

### Guided Prompts (5)
- `design_part` — General part design workflow
- `design_enclosure` — Electronics enclosure with ports and ventilation
- `validate_model` — Validation and fix workflow
- `optimize_for_print` — Optimization for quality/speed/strength/material saving
- `design_from_reference` — Design from real-world measurements

### Skill System (3 built-in)
- **enclosure-v1** — Electronics enclosures with PCB standoffs, port cutouts, ventilation
- **bracket-v1** — L-brackets and T-brackets with mounting holes
- **pipe-fitting-v1** — Pipe adapters, reducers, elbows, tees

### Session Management (6 tools)
- List, rename, duplicate, undo, clear, session summary

---

## All 86 Tools

<details>
<summary>Click to expand full tool list</summary>

| Category | Tool | Description |
|---|---|---|
| **Primitives** | `b10_create_box` | Create a rectangular box |
| | `b10_create_cylinder` | Create a cylinder |
| | `b10_create_sphere` | Create a sphere |
| | `b10_create_cone` | Create a cone or frustum |
| | `b10_create_torus` | Create a torus |
| | `b10_create_wedge` | Create a wedge |
| **Boolean** | `b10_boolean_union` | Fuse two parts together |
| | `b10_boolean_subtract` | Cut one part from another |
| | `b10_boolean_intersect` | Keep only the overlapping volume |
| **Sketches** | `b10_sketch_rectangle` | Create a 2D rectangle |
| | `b10_sketch_circle` | Create a 2D circle |
| | `b10_sketch_polygon` | Create a 2D polygon from points |
| | `b10_sketch_rounded_rectangle` | Rectangle with rounded corners |
| | `b10_sketch_slot` | Slot (stadium) shape |
| | `b10_sketch_text` | Text outline for engraving |
| | `b10_sketch_regular_polygon` | Regular N-sided polygon |
| **Modifiers** | `b10_fillet` | Round edges |
| | `b10_chamfer` | Bevel edges |
| | `b10_shell` | Hollow out a solid |
| | `b10_shell_open` | Shell with specific face open |
| | `b10_extrude` | Extrude a sketch into 3D |
| | `b10_revolve` | Revolve a sketch around an axis |
| | `b10_loft` | Loft between two profiles |
| | `b10_sweep` | Sweep a profile along a path |
| | `b10_split` | Split a part with a plane |
| **Features** | `b10_add_hole` | Add a through/blind hole |
| | `b10_add_counterbore_hole` | Add a counterbore hole |
| | `b10_add_slot` | Add a slot cutout |
| **Transforms** | `b10_move` | Translate a part |
| | `b10_rotate` | Rotate a part around an axis |
| | `b10_scale` | Scale a part uniformly |
| | `b10_mirror` | Mirror across a plane |
| | `b10_copy` | Duplicate a part at position |
| **Patterns** | `b10_linear_pattern` | Repeat along a line |
| | `b10_rectangular_pattern` | 2D grid pattern |
| | `b10_circular_pattern` | Radial pattern |
| | `b10_mirror_pattern` | Mirror and union |
| **Assembly** | `b10_create_assembly` | Create a new assembly |
| | `b10_add_to_assembly` | Add part to assembly |
| | `b10_list_assembly_parts` | List assembly contents |
| | `b10_export_assembly_step` | Export assembly as STEP |
| **Query** | `b10_get_part_info` | Dimensions, volume, bounding box |
| | `b10_get_faces` | List all faces with properties |
| | `b10_get_edges` | List all edges with properties |
| | `b10_measure_distance` | Distance between two parts |
| | `b10_check_interference` | Check if parts overlap |
| | `b10_get_cross_section` | Slice part at a plane |
| **Validation** | `b10_check_watertight` | Is the mesh closed? |
| | `b10_check_manifold` | Is the mesh manifold? |
| | `b10_check_normals` | Are normals consistent? |
| | `b10_get_mesh_stats` | Face count, volume, area |
| | `b10_repair_mesh` | Auto-repair mesh issues |
| | `b10_fill_holes` | Fill open mesh holes |
| | `b10_fix_normals` | Fix inconsistent normals |
| | `b10_remove_degenerate` | Remove zero-area faces |
| | `b10_simplify_mesh` | Reduce face count |
| | `b10_check_wall_thickness` | Min wall thickness analysis |
| | `b10_get_thickness_map` | Full thickness distribution |
| | `b10_check_overhangs` | Find unsupported overhangs |
| | `b10_estimate_support_volume` | Estimate support material |
| | `b10_suggest_orientation` | Best print orientation |
| | `b10_check_build_volume` | Does it fit the printer? |
| | `b10_suggest_scaling` | Scale to fit a printer |
| | `b10_suggest_splitting` | Split oversized parts |
| | `b10_list_printer_profiles` | Available printer profiles |
| | `b10_validate_printability` | Full printability check |
| | `b10_get_print_report` | Comprehensive print report |
| **Export** | `b10_export_step` | Export as STEP file |
| | `b10_export_stl` | Export as STL file |
| | `b10_export_3mf` | Export as 3MF with metadata |
| | `b10_export_3mf_assembly` | Export assembly as 3MF |
| | `b10_list_exports` | List exported files |
| **Preview** | `b10_render_preview` | Generate SVG preview |
| | `b10_render_orthographic` | Multi-view drawings |
| | `b10_render_cross_section` | Cross-section SVG |
| **Skills** | `b10_list_skills` | List available skills |
| | `b10_load_skill` | Load a domain skill |
| | `b10_unload_skill` | Unload a skill |
| | `b10_get_skill_info` | Skill details and tools |
| | `b10_validate_against_skill` | Check constraints |
| **Session** | `b10_list_parts` | List all parts |
| | `b10_clear_session` | Clear all parts |
| | `b10_rename_part` | Name a part |
| | `b10_duplicate_part` | Copy a part |
| | `b10_get_session_summary` | Session overview |
| | `b10_undo_last` | Remove last part |

</details>

---

## Skills: Extending B-10

### What Are Skills?

Skills are pluggable domain packages that add specialized tools to B-10. Think of them as "expansion packs" for specific engineering domains.

### Built-in Skills

| Skill | Description | Key Tools |
|---|---|---|
| `enclosure-v1` | Electronics enclosures | `create_enclosure_base`, `create_enclosure_lid`, `add_port_cutout`, `add_pcb_standoff` |
| `bracket-v1` | Mounting brackets | `create_l_bracket`, `create_t_bracket`, `add_mounting_holes`, `add_gusset` |
| `pipe-fitting-v1` | Pipe fittings | `create_pipe_adapter`, `create_pipe_elbow`, `create_pipe_tee`, `create_reducer` |

### Loading a Skill

Tell your agent:
> "Load the enclosure skill"

The agent will call `b10_load_skill("enclosure-v1")`, which registers the skill's tools.

### Creating Your Own Skill

See the full guide: **[docs/SKILL_DEVELOPMENT.md](docs/SKILL_DEVELOPMENT.md)**

Quick overview:

1. **Create a directory** with `skill.json` and a Python module:

```
my-skill-v1/
├── skill.json      # Manifest with name, tools, constraints
└── my_skill.py     # Python implementation
```

2. **skill.json** defines metadata and tools:

```json
{
  "name": "my-skill-v1",
  "version": "1.0.0",
  "description": "What this skill does",
  "module": "my_skill",
  "tools": [
    {
      "name": "create_widget",
      "description": "Create a widget",
      "parameters": {
        "width": {"type": "number", "description": "Width in mm"}
      }
    }
  ]
}
```

3. **Python module** uses B-10 core functions:

```python
from b10.core.primitives import create_box
from b10.core.operations import fillet

def create_widget(width: float) -> dict:
    box = create_box(width, width, width / 2)
    return fillet(box["part_id"], radius=1.0)
```

4. **Install** by placing in `src/b10/skills/builtin/my-skill-v1/` or publishing as a pip package (`b10-skill-my-skill`).

### Installing Community Skills

```bash
pip install b10-skill-gear-train    # Example community skill
```

Skills installed via pip are auto-discovered by B-10.

---

## Agent Guidelines

This section is for AI agents that need to set up or use B-10.

### Setting Up B-10

1. **Clone**: `git clone https://github.com/netflypsb/B-10.git`
2. **Install**: `pip install -e .` (from the B-10 directory)
3. **Verify**: `python -c "from b10.server import mcp; print('OK')"`
4. **Configure**: Add `{"mcpServers": {"b10": {"command": "b10-server"}}}` to the user's MCP config
5. **Restart** the MCP client to load B-10

### Using B-10 Effectively

- **All dimensions are in millimeters (mm)**
- Every tool that creates geometry returns a `part_id` — use it for subsequent operations
- Use `b10_get_part_info` to check dimensions and volume after operations
- Use `b10_validate_printability` before exporting to catch manufacturing issues
- Read `b10://materials/{name}` to inform material selection
- Read `b10://standards/ports/{type}` for connector cutout dimensions
- Use prompt templates (`design_part`, `design_enclosure`) for guided workflows
- **Always export as both STEP (for CAD editing) and STL/3MF (for printing)**

### Creating Skills (for Agents)

1. Create a directory under `src/b10/skills/builtin/` with the skill name
2. Write `skill.json` with name, version, module, tools, and constraints
3. Write the Python module implementing each tool function
4. Each tool should return a dict with at minimum `part_id` and `volume_mm3`
5. Load with `b10_load_skill("skill-name")`

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `B10_WORKSPACE` | `./b10-output` | Directory for exported files |

---

## Technology Stack

| Component | Library | Role |
|---|---|---|
| MCP Server | [FastMCP](https://github.com/jlowin/fastmcp) | Protocol handling, tool/resource/prompt registration |
| CAD Kernel | [build123d](https://github.com/gumyr/build123d) (OpenCASCADE) | BREP solid modeling, booleans, fillets, STEP export |
| Mesh Processing | [trimesh](https://trimesh.org/) | STL export, validation, wall thickness, overhangs |
| Math | [numpy](https://numpy.org/) | Vector operations, mesh calculations |
| 3MF Export | [lib3mf](https://github.com/3MFConsortium/lib3mf) | 3MF file creation with metadata |

All dependencies are **free and open source**. No paid APIs, no cloud services, no accounts required.

---

## Examples

- [Raspberry Pi 5 Case](examples/raspberry_pi_case.md) — Full enclosure with ports, ventilation, screw posts
- [Custom Mounting Bracket](examples/custom_bracket.md) — L-bracket with M4 holes
- [Pipe Adapter](examples/pipe_adapter.md) — Transition fitting between two pipe sizes

---

## Contributing

See **[docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)** for development setup, code style, and PR process.

See **[docs/SKILL_DEVELOPMENT.md](docs/SKILL_DEVELOPMENT.md)** for creating new skills.

See **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** for system design and internals.

---

## License

[MIT](LICENSE) — Use B-10 for anything. No restrictions.
