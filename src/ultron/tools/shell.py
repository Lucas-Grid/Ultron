"""
Shell Command Execution Tool — Safe, sandboxed, with allowlist
"""

import asyncio
import subprocess
import shlex
from typing import Optional

from ..tools.registry import tool, tool_registry


# Allowlisted commands for safety
ALLOWED_COMMANDS = {
    "git", "pytest", "python", "pip", "npm", "yarn", "pnpm",
    "cargo", "go", "node", "python3", "pip3", "uv",
    "ls", "cat", "head", "tail", "grep", "rg", "find", "tree",
    "mkdir", "cp", "mv", "rm", "chmod", "chown",
    "echo", "printf", "less", "more",
    "curl", "wget", "httpie",
    "docker", "docker-compose", "podman",
    "make", "cmake", "ninja",
    "ruff", "black", "isort", "mypy", "pylint", "flake8",
    "terraform", "ansible", "kubectl", "helm",
    "dir", "type", "where", "which",
}


def is_command_allowed(command: str) -> bool:
    """Check if command is in allowlist"""
    parts = shlex.split(command)
    if not parts:
        return False
    base_cmd = parts[0].split('/')[-1].split('\\')[-1]  # Handle paths
    return base_cmd in ALLOWED_COMMANDS


@tool(
    name="shell",
    description="Execute a shell command. Only allowlisted commands permitted. Use for git, pytest, ls, grep, etc.",
    category="system",
    dangerous=True,
    sandbox_required=True,
)
async def shell_tool(
    command: str,
    timeout: int = 30,
    working_dir: Optional[str] = None,
    allow_dangerous: bool = False,
) -> str:
    """Execute shell command safely.

    Args:
        command: Shell command to execute
        timeout: Timeout in seconds (default 30)
        working_dir: Working directory (optional)
        allow_dangerous: Allow potentially dangerous commands (default False)

    Returns:
        Command output (stdout, stderr, exit code)
    """
    if not allow_dangerous and not is_command_allowed(command):
        return f"Error: Command not in allowlist. Allowed: {', '.join(sorted(ALLOWED_COMMANDS))}"

    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=working_dir,
            )
        )

        output = []
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
        output.append(f"EXIT CODE: {result.returncode}")

        return "\n".join(output)
    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout}s"
    except Exception as e:
        return f"Error executing command: {str(e)}"


# Also register directly (the @tool decorator calls register_from_function)
