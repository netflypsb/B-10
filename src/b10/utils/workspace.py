"""Workspace management for B-10 output files."""

from __future__ import annotations

import os
from pathlib import Path


_workspace: Path | None = None


def get_workspace() -> Path:
    """Return the configured workspace directory, creating it if needed.

    The workspace is determined by the B10_WORKSPACE environment variable.
    Defaults to ./b10-output relative to the current working directory.
    """
    global _workspace
    if _workspace is None:
        ws = os.environ.get("B10_WORKSPACE", "./b10-output")
        _workspace = Path(ws).resolve()
    _workspace.mkdir(parents=True, exist_ok=True)
    return _workspace


def get_file_path(filename: str) -> Path:
    """Resolve a filename to a full path within the workspace.

    Args:
        filename: The filename (e.g., 'my_part.step'). Subdirectories in
                  the filename are supported (e.g., 'exports/my_part.step').

    Returns:
        Absolute Path within the workspace.
    """
    ws = get_workspace()
    filepath = ws / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    return filepath


def list_files() -> list[dict[str, str | int]]:
    """List all files in the workspace with basic info."""
    ws = get_workspace()
    results = []
    for f in sorted(ws.rglob("*")):
        if f.is_file():
            results.append({
                "name": f.name,
                "path": str(f),
                "size_bytes": f.stat().st_size,
                "extension": f.suffix,
            })
    return results
