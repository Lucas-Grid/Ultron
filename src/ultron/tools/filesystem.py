"""
Filesystem Operations — Read, Write, Edit, Diff with safety
"""

import os
import difflib
import aiofiles
from pathlib import Path
from typing import Optional, List

from ..tools.registry import tool, tool_registry
from ..utils.path import resolve_path, ensure_within_workspace


@tool(
    name="read_file",
    description="Read a file with optional line range. Returns content with line numbers.",
    category="filesystem",
)
async def read_file_tool(
    path: str,
    offset: int = 0,
    limit: int = 200,
) -> str:
    """Read file with pagination.

    Args:
        path: File path to read
        offset: Line offset (0-indexed)
        limit: Max lines to read
    """
    try:
        safe_path = ensure_within_workspace(resolve_path(path))
        async with aiofiles.open(safe_path, 'r', encoding='utf-8') as f:
            lines = await f.readlines()

        total = len(lines)
        start = max(0, offset)
        end = min(total, start + limit) if limit > 0 else total

        selected = lines[start:end]
        result = []
        for i, line in enumerate(selected, start=start + 1):
            result.append(f"{i:4d}|{line.rstrip()}")

        header = f"File: {safe_path} (lines {start+1}-{end} of {total})"
        return header + "\n" + "\n".join(result)
    except Exception as e:
        return f"Error reading file: {str(e)}"


@tool(
    name="write_file",
    description="Write content to a file. Creates directories if needed. Overwrites existing.",
    category="filesystem",
    requires_confirmation=True,
)
async def write_file_tool(
    path: str,
    content: str,
    create_dirs: bool = True,
) -> str:
    """Write file with directory creation.

    Args:
        path: File path to write
        content: Content to write
        create_dirs: Create parent directories (default True)
    """
    try:
        safe_path = ensure_within_workspace(resolve_path(path))
        if create_dirs:
            safe_path.parent.mkdir(parents=True, exist_ok=True)

        async with aiofiles.open(safe_path, 'w', encoding='utf-8') as f:
            await f.write(content)

        return f"Successfully wrote {len(content)} chars to {safe_path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


@tool(
    name="edit_file",
    description="Edit a file by replacing exact string match. Returns unified diff.",
    category="filesystem",
    requires_confirmation=True,
)
async def edit_file_tool(
    path: str,
    old_string: str,
    new_string: str,
    replace_all: bool = False,
) -> str:
    """Edit file with precise string replacement.

    Args:
        path: File path to edit
        old_string: Exact string to replace
        new_string: Replacement string
        replace_all: Replace all occurrences (default False)
    """
    try:
        safe_path = ensure_within_workspace(resolve_path(path))

        async with aiofiles.open(safe_path, 'r', encoding='utf-8') as f:
            old_content = await f.read()

        if old_string not in old_content:
            return f"Error: String not found in file. Context:\n{old_content[:500]}..."

        if replace_all:
            new_content = old_content.replace(old_string, new_string)
        else:
            new_content = old_content.replace(old_string, new_string, 1)

        async with aiofiles.open(safe_path, 'w', encoding='utf-8') as f:
            await f.write(new_content)

        diff = difflib.unified_diff(
            old_content.splitlines(keepends=True),
            new_content.splitlines(keepends=True),
            fromfile=str(safe_path),
            tofile=str(safe_path),
        )
        diff_output = "".join(diff)

        return f"File edited successfully.\nDiff:\n{diff_output}" if diff_output else "File edited (no changes)."
    except Exception as e:
        return f"Error editing file: {str(e)}"


@tool(
    name="list_dir",
    description="List directory contents with optional filtering.",
    category="filesystem",
)
async def list_dir_tool(
    path: str = ".",
    recursive: bool = False,
    pattern: Optional[str] = None,
) -> str:
    """List directory contents.

    Args:
        path: Directory path (default current directory)
        recursive: List recursively (default False)
        pattern: Glob pattern filter (optional)
    """
    try:
        safe_path = ensure_within_workspace(resolve_path(path))

        if recursive:
            files = []
            for p in safe_path.rglob(pattern or "*"):
                if p.is_file():
                    rel = p.relative_to(safe_path)
                    files.append(f"  {rel}")
            return f"Directory: {safe_path}\n" + "\n".join(files) if files else "Empty"
        else:
            entries = []
            for p in sorted(safe_path.iterdir()):
                prefix = "[DIR]  " if p.is_dir() else "[FILE] "
                entries.append(f"{prefix}{p.name}")
            return f"Directory: {safe_path}\n" + "\n".join(entries)
    except Exception as e:
        return f"Error listing directory: {str(e)}"
