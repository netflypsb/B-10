"""Agent-friendly error hierarchy for B-10.

When tools fail, these exceptions carry structured error information
with actionable suggestions instead of raw stack traces.
"""

from __future__ import annotations


class B10Error(Exception):
    """Base exception with agent-friendly message and suggestion."""

    def __init__(self, message: str, suggestion: str | None = None):
        self.message = message
        self.suggestion = suggestion
        super().__init__(message)

    def to_dict(self) -> dict:
        result = {"error": self.message}
        if self.suggestion:
            result["suggestion"] = self.suggestion
        return result


class PartNotFoundError(B10Error):
    """Raised when a part_id does not exist."""

    def __init__(self, part_id: str, available: list[str] | None = None):
        msg = f"Part '{part_id}' not found in session."
        suggestion = None
        if available:
            suggestion = f"Available parts: {', '.join(available[:5])}"
            if len(available) > 5:
                suggestion += f" (and {len(available) - 5} more)"
        super().__init__(msg, suggestion)
        self.part_id = part_id


class GeometryError(B10Error):
    """Raised when a geometry operation fails."""

    def __init__(self, operation: str, message: str, suggestion: str | None = None):
        self.operation = operation
        if suggestion is None:
            suggestion = _default_geo_suggestion(operation, message)
        super().__init__(f"{operation} failed: {message}", suggestion)


class ValidationError(B10Error):
    """Raised when validation finds critical issues."""

    def __init__(self, message: str, errors: list[str] | None = None):
        self.errors = errors or []
        suggestion = "Fix the issues listed above and re-validate."
        super().__init__(message, suggestion)


class ExportError(B10Error):
    """Raised when export fails."""

    def __init__(self, format_name: str, message: str):
        suggestion = f"Check the part is valid before exporting as {format_name}."
        super().__init__(f"{format_name} export failed: {message}", suggestion)


def _default_geo_suggestion(operation: str, message: str) -> str:
    """Generate a default suggestion based on the operation and error."""
    msg_lower = message.lower()

    if "fillet" in operation.lower():
        if "radius" in msg_lower or "too large" in msg_lower:
            return "Try a smaller fillet radius, or select different edges."
        return "Check that the edges exist and the radius is appropriate."

    if "chamfer" in operation.lower():
        return "Try a smaller chamfer distance."

    if "shell" in operation.lower():
        if "thickness" in msg_lower:
            return "Try a smaller wall thickness, or select a different face to open."
        return "Ensure the part is a solid before shelling."

    if "boolean" in operation.lower() or "subtract" in msg_lower or "intersect" in msg_lower:
        return "Ensure both parts overlap. Check positions and dimensions."

    if "extrude" in operation.lower():
        return "Ensure the sketch is closed and valid."

    return "Check the input parameters and part geometry."


def wrap_geometry_error(operation: str, exc: Exception) -> dict:
    """Convert any exception into an agent-friendly error dict.

    Use this in tool implementations to catch OCCT errors and return
    structured feedback instead of raw tracebacks.
    """
    message = str(exc)
    geo_err = GeometryError(operation, message)
    return geo_err.to_dict()
