"""
Git Operations Tool — Safe git commands
"""

import subprocess
from pathlib import Path
from typing import Optional, List

from ..tools.registry import tool, tool_registry
from ..utils.path import resolve_path, ensure_within_workspace


ALLOWED_GIT_COMMANDS = {
    "status", "diff", "log", "show", "branch", "checkout", "switch",
    "add", "commit", "push", "pull", "fetch", "merge", "rebase",
    "stash", "tag", "describe", "blame", "grep", "ls-files",
    "remote", "config", "init", "clone",
}


@tool(
    name="git",
    description="Execute git commands safely. Only allowlisted subcommands permitted.",
    category="version_control",
    requires_confirmation=True,
)
async def git_tool(
    command: str,
    args: Optional[List[str]] = None,
    repo_path: Optional[str] = None,
) -> str:
    """Execute git command.

    Args:
        command: Git subcommand (status, diff, log, add, commit, etc.)
        args: Additional arguments as a list
        repo_path: Repository path (default: workspace root)
    """
    if command not in ALLOWED_GIT_COMMANDS:
        return f"Error: Git command '{command}' not allowed. Allowed: {', '.join(sorted(ALLOWED_GIT_COMMANDS))}"

    try:
        repo = ensure_within_workspace(resolve_path(repo_path or "."))
        extra = args or []
        cmd = ["git", "-C", str(repo), command] + extra
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        output = []
        if result.stdout:
            output.append(result.stdout)
        if result.stderr:
            output.append(f"STDERR: {result.stderr}")
        if result.returncode != 0:
            output.append(f"Exit code: {result.returncode}")

        return "\n".join(output) if output else "Command completed (no output)."
    except subprocess.TimeoutExpired:
        return "Error: Git command timed out"
    except Exception as e:
        return f"Error: {str(e)}"
