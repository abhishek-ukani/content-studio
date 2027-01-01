"""Local security helpers: workspace-root path traversal validation."""

from __future__ import annotations

from pathlib import Path


class PathTraversalError(ValueError):
    """Raised when a requested path escapes the configured workspace root."""


def resolve_safe_workspace_path(workspace_root: Path, relative_path: str) -> Path:
    """Resolve a relative path inside workspace_root, rejecting escapes or absolutes."""
    if not relative_path or relative_path.strip() == "":
        raise PathTraversalError("Empty path is not allowed.")
    candidate = Path(relative_path)
    if candidate.is_absolute():
        raise PathTraversalError("Absolute paths are not allowed.")

    root_resolved = workspace_root.resolve()
    target = (root_resolved / candidate).resolve()
    try:
        target.relative_to(root_resolved)
    except ValueError as exc:
        raise PathTraversalError(
            f"Path escapes workspace root: {relative_path}"
        ) from exc
    return target
