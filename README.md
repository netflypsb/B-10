# B-10: Universal CAD Engine for AI Agents

**B-10** is an MCP (Model Context Protocol) server that gives any AI agent the ability to design production-ready CAD models for 3D printing. No GUI, no paid CAD software — just prompt your agent, and B-10 produces STEP, STL, or 3MF files ready for the printer.

## Quick Start

### 1. Install

```bash
git clone https://github.com/user/b10-mcp.git
cd b10-mcp
pip install -e .
```

Or with `uv`:
```bash
uv pip install -e .
```

### 2. Configure Your MCP Client

Add B-10 to your MCP client configuration.

**Claude Code / Claude Desktop** (`mcpServers` config):
```json
{
  "mcpServers": {
    "b10": {
      "command": "b10-server"
    }
  }
}
```

**With uv (no install needed):**
```json
{
  "mcpServers": {
    "b10": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/b10-mcp", "b10-server"],
      "env": {
        "B10_WORKSPACE": "./b10-output"
      }
    }
  }
}
```

### 3. Design Your First Part

Ask your agent:

> "Create a box 50x30x20mm, round all edges with a 2mm fillet, and export as STEP and STL."

## Features

- **Primitive Creation**: Box, cylinder, sphere, cone, torus
- **Boolean Operations**: Union, subtract, intersect
- **Transforms**: Move, rotate, scale, mirror
- **Modifiers**: Shell (hollow), fillet (round edges), chamfer (bevel edges)
- **Export**: STEP (production CAD), STL (3D printing), 3MF (modern printing format)
- **Manufacturing Validation**: Wall thickness, overhangs, watertight checks
- **Skill System**: Pluggable domain skills for enclosures, brackets, medical parts, etc.

## Supported AI Clients

Any MCP-compatible client, including:
- Claude Code / Claude Desktop
- Cursor
- Windsurf
- VS Code (with MCP support)

## Available Tools

| Tool | Description |
|---|---|
| `create_box` | Create a rectangular box |
| `create_cylinder` | Create a cylinder |
| `create_sphere` | Create a sphere |
| `create_cone` | Create a cone or frustum |
| `create_torus` | Create a torus |
| `boolean_union` | Fuse two parts |
| `boolean_subtract` | Cut one part from another |
| `boolean_intersect` | Keep only the intersection |
| `move` | Translate a part |
| `rotate` | Rotate a part |
| `scale_part` | Scale a part uniformly |
| `mirror` | Mirror across a plane |
| `copy_part` | Duplicate a part |
| `shell` | Hollow out a solid |
| `export_step` | Export as STEP file |
| `export_stl` | Export as STL file |
| `get_part_info` | Get dimensions, volume, bounding box |
| `list_parts` | List all parts in session |
| `clear_session` | Clear all parts |

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `B10_WORKSPACE` | `./b10-output` | Directory for exported files |

## Technology Stack

- **[build123d](https://github.com/gumyr/build123d)** — Python CAD engine (OpenCASCADE kernel)
- **[FastMCP](https://github.com/jlowin/fastmcp)** — MCP server framework
- **[trimesh](https://trimesh.org/)** — Mesh processing & validation
- **[numpy](https://numpy.org/)** — Mathematical operations

All dependencies are free and open source. No paid APIs or external services required.

## License

MIT
