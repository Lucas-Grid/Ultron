"""
Path Utilities — Cross-platform path resolution and workspace confinement
"""

import os
from pathlib import Path
from typing import Optional


def resolve_path(path: str, base: Optional[str] = None) -> Path:
    """Resolve a path relative to base or current working directory"""
    if base is None:
        base = os.getcwd()
    
    path_obj = Path(path)
    if path_obj.is_absolute():
        return path_obj.resolve()
    
    return (Path(base) / path_obj).resolve()


def ensure_within_workspace(path: Path, workspace_root: Optional[Path] = None) -> Path:
    """Ensure path is within workspace root for safety"""
    if workspace_root is None:
        workspace_root = Path(os.getcwd()).resolve()
    else:
        workspace_root = Path(workspace_root).resolve()
    
    path = Path(path).resolve()
    
    try:
        path.relative_to(workspace_root)
        return path
    except ValueError:
        raise ValueError(f"Path {path} is outside workspace root {workspace_root}")


def get_workspace_root() -> Path:
    """Get the workspace root (current directory or .ultron parent)"""
    cwd = Path(os.getcwd()).resolve()
    return cwd