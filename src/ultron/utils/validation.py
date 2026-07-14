"""
Validation Utilities — Input validation for tools
"""

from typing import Any, Dict


def validate_tool_call(tool, args: Dict[str, Any]) -> Dict[str, Any]:
    """Validate tool arguments against the tool's parameter schema.

    With SimpleTool, we just filter args to known parameters and
    apply defaults for missing optional ones.
    """
    if not hasattr(tool, 'param_schema'):
        return args

    validated = {}
    for name, schema in tool.param_schema.items():
        if name in args:
            validated[name] = args[name]
        elif 'default' in schema:
            validated[name] = schema['default']

    return validated
