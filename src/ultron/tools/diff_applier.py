"""
Safe Diff Application — Validates and applies unified diffs
"""

import subprocess
import tempfile
import os
from pathlib import Path
from typing import Optional

from ..tools.registry import tool, tool_registry
from ..utils.path import resolve_path, ensure_within_workspace


@tool(
    name="apply_diff",
    description="Apply a unified diff to the codebase. Validates with git apply --check first.",
    category="filesystem",
    requires_confirmation=True,
    dangerous=True,
)
async def apply_diff_tool(
    diff: str,
    check_only: bool = False,
    repo_path: Optional[str] = None,
) -> str:
    """Apply unified diff safely.

    Args:
        diff: Unified diff content to apply
        check_only: Only validate, don't apply (default False)
        repo_path: Repository root (optional)
    """
    try:
        repo = ensure_within_workspace(resolve_path(repo_path or "."))

        with tempfile.NamedTemporaryFile(mode='w', suffix='.diff', delete=False) as f:
            f.write(diff)
            diff_path = f.name

        try:
            check_result = subprocess.run(
                ["git", "apply", "--check", diff_path],
                cwd=repo,
                capture_output=True,
                text=True,
            )

            if check_result.returncode != 0:
                return f"Diff validation failed:\n{check_result.stderr}"

            if check_only:
                return "Diff validation passed. Ready to apply."

            apply_result = subprocess.run(
                ["git", "apply", diff_path],
                cwd=repo,
                capture_output=True,
                text=True,
            )

            if apply_result.returncode != 0:
                return f"Diff application failed:\n{apply_result.stderr}"

            return "Diff applied successfully."
        finally:
            os.unlink(diff_path)
    except Exception as e:
        return f"Error applying diff: {str(e)}"


@tool(
    name="check_diff",
    description="Validate a unified diff without applying it.",
    category="filesystem",
)
async def check_diff_tool(diff: str) -> str:
    """Check diff validity.

    Args:
        diff: Unified diff to validate
    """
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.diff', delete=False) as f:
            f.write(diff)
            diff_path = f.name

        try:
            result = subprocess.run(
                ["git", "apply", "--check", diff_path],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                return "Diff is valid and can be applied cleanly."
            else:
                return f"Diff validation failed:\n{result.stderr}"
        finally:
            os.unlink(diff_path)
    except Exception as e:
        return f"Error checking diff: {str(e)}"
