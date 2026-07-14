"""
Ultron Tools — All tools are registered on import.
Importing this module triggers registration of all available tools.
"""

# Import each tool module to trigger @tool decorator registration
from ..tools.shell import shell_tool
from ..tools.filesystem import (
    read_file_tool,
    write_file_tool,
    edit_file_tool,
    list_dir_tool,
)
from ..tools.git import git_tool
from ..tools.retrieval import codebase_retriever_tool
from ..tools.diff_applier import apply_diff_tool, check_diff_tool

from ..tools.registry import tool_registry, tool

__all__ = [
    "tool_registry",
    "tool",
    "shell_tool",
    "read_file_tool",
    "write_file_tool",
    "edit_file_tool",
    "list_dir_tool",
    "git_tool",
    "codebase_retriever_tool",
    "apply_diff_tool",
    "check_diff_tool",
]
