# Contributing to B-10

Thank you for contributing! B-10 is an open-source project and we welcome all contributions.

## Development Setup

```bash
# Clone the repository
git clone https://github.com/netflypsb/B-10.git
cd B-10

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Or with uv (faster)
uv pip install -e ".[dev]"

# Run tests to verify setup
python -m pytest tests/ -v
```

## Project Structure

- `src/b10/` — Main package source
- `tests/` — Test suite (277+ tests)
- `docs/` — Documentation
- `examples/` — Example workflows

## Code Style

We use **ruff** for linting and formatting:

```bash
# Check for issues
ruff check src/

# Auto-fix
ruff check --fix src/

# Format
ruff format src/
```

Key style rules:
- Line length: 100 characters
- Python 3.11+ features allowed
- Type hints on all public functions
- Docstrings on all public functions

## Adding a New Core Tool

1. **Implement** the function in the appropriate `src/b10/core/` module
2. **Return a dict** with at minimum `part_id`, `volume_mm3`, and `bounding_box`
3. **Register** as an MCP tool in `server.py`:

```python
@mcp.tool()
def b10_your_tool(param1: str, param2: float = 1.0) -> dict[str, Any]:
    """Clear description of what this tool does.

    Args:
        param1: What this parameter is.
        param2: What this parameter is. Defaults to 1.0.
    """
    return your_function(param1, param2)
```

4. **Write tests** in `tests/test_*.py`
5. **Run the full test suite**: `python -m pytest tests/ -v`

## Adding a New Resource

Resources are read-only data the agent can reference:

```python
@mcp.resource("b10://your-category/{name}")
def resource_your_thing(name: str) -> str:
    import json
    data = get_your_data(name)
    return json.dumps(data, indent=2)
```

## Creating a Skill

See [SKILL_DEVELOPMENT.md](SKILL_DEVELOPMENT.md) for the complete guide.

## Pull Request Process

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests: `python -m pytest tests/ -v`
5. Run linting: `ruff check src/`
6. Commit with a descriptive message
7. Push and open a PR against `main`

## Reporting Bugs

Use the [Bug Report template](https://github.com/netflypsb/B-10/issues/new?template=bug_report.md) and include:
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS
- MCP client used
