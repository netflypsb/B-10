# B-10 Architecture

## System Overview

```
┌─────────────────────────────────────────────────────┐
│                   AI Agent / IDE                     │
│          (Claude, Cursor, Windsurf, etc.)            │
└───────────────────────┬─────────────────────────────┘
                        │ MCP Protocol (stdio)
                        │ tools / resources / prompts
┌───────────────────────▼─────────────────────────────┐
│                  B-10 MCP Server                     │
│                  (FastMCP + server.py)                │
│                                                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐  │
│  │ Prompts  │ │Resources │ │  Tools   │ │ Skills │  │
│  │ (5)      │ │ (22+)    │ │ (86)     │ │ (3+)   │  │
│  └──────────┘ └──────────┘ └─────┬────┘ └────┬───┘  │
│                                  │            │      │
│  ┌───────────────────────────────▼────────────▼───┐  │
│  │              Core Engine                        │  │
│  │  ┌───────────┐ ┌──────────┐ ┌──────────────┐   │  │
│  │  │Primitives │ │Operations│ │  Transforms   │   │  │
│  │  │ Sketches  │ │ Boolean  │ │  Patterns     │   │  │
│  │  │ Assembly  │ │ Modify   │ │  Query        │   │  │
│  │  └───────────┘ └──────────┘ └──────────────┘   │  │
│  └─────────────────────┬──────────────────────────┘  │
│                        │                             │
│  ┌─────────────────────▼──────────────────────────┐  │
│  │           build123d (OpenCASCADE)               │  │
│  │         Boundary-rep geometry kernel            │  │
│  └────────────────────────────────────────────────┘  │
│                                                      │
│  ┌───────────────┐ ┌────────────┐ ┌──────────────┐  │
│  │   Validation  │ │   Export   │ │   Session    │  │
│  │  mesh_check   │ │  STEP/STL  │ │  management  │  │
│  │  wall_thick   │ │  3MF/SVG   │ │  errors      │  │
│  │  overhang     │ │  preview   │ │              │  │
│  │  build_vol    │ │            │ │              │  │
│  │  printability │ │            │ │              │  │
│  └───────────────┘ └────────────┘ └──────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Technology Stack

| Component | Library | Purpose |
|---|---|---|
| MCP Server | FastMCP 2.x | Tool, resource, prompt registration and stdio transport |
| Geometry Kernel | build123d (OpenCASCADE) | BREP solid modeling, boolean ops, fillets, export |
| Mesh Processing | trimesh | STL/mesh validation, wall thickness, overhang analysis |
| Math | numpy | Vector operations, mesh normal calculations |
| 3MF Export | lib3mf | 3MF file creation with metadata and assemblies |

## Package Structure

```
src/b10/
├── server.py              # MCP server — all tool/resource/prompt registration
├── core/
│   ├── __init__.py        # Part registry (_parts dict), register/get/clear
│   ├── primitives.py      # create_box, create_cylinder, create_sphere, etc.
│   ├── operations.py      # boolean ops, shell, fillet, chamfer, extrude, revolve, loft, sweep
│   ├── transforms.py      # move, rotate, scale, mirror, patterns
│   ├── sketches.py        # 2D sketch primitives
│   ├── query.py           # get_faces, get_edges, measure, cross_section
│   ├── assembly.py        # multi-part assembly management
│   ├── session.py         # list_parts, clear_session, rename, duplicate, undo
│   └── errors.py          # B10Error hierarchy with agent-friendly messages
├── export/
│   ├── step.py            # STEP file export
│   ├── stl.py             # STL file export
│   ├── threemf.py         # 3MF export with metadata and assemblies
│   └── preview.py         # SVG preview rendering
├── validation/
│   ├── mesh_check.py      # Watertight, manifold, normals, repair
│   ├── wall_thickness.py  # Thickness analysis via vertex-distance sampling
│   ├── overhang.py        # Overhang detection, support estimation
│   ├── build_volume.py    # Printer profiles, fit/scale/split checks
│   └── printability.py    # Orchestrates all validation checks
├── skills/
│   ├── loader.py          # Skill discovery, loading, validation
│   └── builtin/           # Built-in skills (enclosure, bracket, pipe-fitting)
├── prompts/
│   └── templates.py       # 5 MCP prompt templates for guided workflows
├── resources/
│   ├── materials.py       # 17 material property database
│   ├── patterns.py        # 10 design pattern library
│   └── standards.py       # Screws, ports, bearings, pipes dimensions
└── utils/
    └── workspace.py       # File path management, B10_WORKSPACE env
```

## Part Registry

All geometry is stored in a module-level `_parts: dict[str, Shape]` dictionary. Each tool that creates or modifies geometry returns a `part_id` (UUID) that acts as a handle. Subsequent operations reference parts by ID.

## Skill System

Skills are self-contained Python packages with a `skill.json` manifest. The `SkillLoader` discovers skills from `skills/builtin/` and any pip-installed packages with `b10-skill-*` entry points. Each skill registers additional tools, constraints, and parameters on the MCP server.

## Validation Pipeline

The `validate_printability()` function orchestrates: mesh export → watertight check → wall thickness → overhang analysis → build volume check. Results are returned as a structured dict the agent can reason about and act on.

## MCP Protocol Usage

- **Tools** (86): Stateful operations that create/modify/export geometry
- **Resources** (22+): Read-only knowledge (materials, patterns, standards, printer profiles)
- **Prompts** (5): Multi-step workflow templates that guide the agent through complex design tasks
