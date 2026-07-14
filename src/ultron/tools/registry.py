"""
Tool Registry — Central registry for all tools

Bypasses LangChain's StructuredTool.from_function() to avoid Pydantic v1/v2
schema generation conflicts. Tools are stored as plain metadata and invoked
directly with keyword arguments extracted from the LLM's JSON output.
"""

import inspect
import json
from typing import Dict, List, Optional, Callable, Any, get_type_hints


class SimpleTool:
    """Lightweight tool wrapper that avoids Pydantic v1/v2 schema conflicts."""

    def __init__(
        self,
        name: str,
        description: str,
        func: Callable,
        async_func: Optional[Callable] = None,
        category: str = "general",
        dangerous: bool = False,
        sandbox_required: bool = False,
        requires_confirmation: bool = False,
    ):
        self.name = name
        self.description = description
        self.func = func
        self.async_func = async_func
        self.category = category
        self.dangerous = dangerous
        self.sandbox_required = sandbox_required
        self.requires_confirmation = requires_confirmation
        self.is_async = inspect.iscoroutinefunction(async_func or func)

        # Extract parameter schema from function signature
        self.param_schema = self._extract_schema()

    def _extract_schema(self) -> dict:
        """Extract parameter names, types, and defaults from the function signature."""
        sig = inspect.signature(self.async_func or self.func)
        hints = get_type_hints(self.async_func or self.func)
        schema = {}

        for name, param in sig.parameters.items():
            if name in ("self", "cls"):
                continue
            ptype = hints.get(name, str)
            # Map Python types to simple strings for the LLM
            type_map = {str: "string", int: "integer", float: "float",
                        bool: "boolean", list: "array", dict: "object"}
            type_str = type_map.get(ptype, "string")

            entry = {"type": type_str, "description": ""}
            if param.default is not inspect.Parameter.empty:
                entry["default"] = param.default
            else:
                entry["required"] = True

            schema[name] = entry

        return schema

    @property
    def input_schema(self) -> dict:
        """Return a JSON-schema-like dict for the LLM prompt."""
        return {
            "type": "object",
            "properties": self.param_schema,
            "required": [k for k, v in self.param_schema.items() if v.get("required")],
        }

    async def ainvoke(self, args: dict) -> str:
        """Invoke the tool asynchronously with keyword arguments."""
        # Filter to only known params
        filtered = {k: v for k, v in args.items() if k in self.param_schema}
        if self.is_async:
            return await (self.async_func or self.func)(**filtered)
        else:
            import asyncio
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, lambda: self.func(**filtered))

    def invoke(self, args: dict) -> str:
        """Invoke the tool synchronously with keyword arguments."""
        filtered = {k: v for k, v in args.items() if k in self.param_schema}
        return (self.async_func or self.func)(**filtered)


class ToolRegistry:
    """Central tool registry."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._tools = {}
            cls._instance._categories = {}
        return cls._instance

    def register(
        self,
        name: str,
        description: str,
        func: Callable,
        async_func: Optional[Callable] = None,
        category: str = "general",
        dangerous: bool = False,
        sandbox_required: bool = False,
        requires_confirmation: bool = False,
    ) -> None:
        """Register a tool from a function."""
        if name in self._tools:
            raise ValueError(f"Tool '{name}' already registered")

        tool = SimpleTool(
            name=name,
            description=description,
            func=func,
            async_func=async_func,
            category=category,
            dangerous=dangerous,
            sandbox_required=sandbox_required,
            requires_confirmation=requires_confirmation,
        )

        self._tools[name] = tool
        if category not in self._categories:
            self._categories[category] = []
        self._categories[category].append(name)

    def register_from_function(
        self,
        func: Callable,
        name: Optional[str] = None,
        description: Optional[str] = None,
        category: str = "general",
        dangerous: bool = False,
        sandbox_required: bool = False,
        requires_confirmation: bool = False,
    ) -> None:
        """Register a tool from a function (auto-generates name/description)."""
        tool_name = name or func.__name__
        tool_desc = description or (func.__doc__ or "").strip().split("\n")[0] or tool_name
        is_async = inspect.iscoroutinefunction(func)

        self.register(
            name=tool_name,
            description=tool_desc,
            func=func if not is_async else (lambda **kwargs: None),
            async_func=func if is_async else None,
            category=category,
            dangerous=dangerous,
            sandbox_required=sandbox_required,
            requires_confirmation=requires_confirmation,
        )

    def get_tool(self, name: str) -> Optional[SimpleTool]:
        """Get a tool by name."""
        return self._tools.get(name)

    def get_all_tools(self) -> List[SimpleTool]:
        """Get all registered tools."""
        return list(self._tools.values())

    def get_tools_by_category(self, category: str) -> List[SimpleTool]:
        """Get tools filtered by category."""
        names = self._categories.get(category, [])
        return [self._tools[n] for n in names]

    def list_tools(self) -> List[SimpleTool]:
        """List all tool metadata."""
        return list(self._tools.values())

    def unregister(self, name: str) -> bool:
        """Remove a tool."""
        if name in self._tools:
            tool = self._tools.pop(name)
            if tool.category in self._categories:
                self._categories[tool.category].remove(name)
            return True
        return False

    @property
    def tools(self):
        """Alias for get_all_tools for compatibility."""
        return self.get_all_tools()


# Global registry
tool_registry = ToolRegistry()


# Decorator for easy registration
def tool(
    name: Optional[str] = None,
    description: Optional[str] = None,
    category: str = "general",
    requires_confirmation: bool = False,
    dangerous: bool = False,
    sandbox_required: bool = False,
):
    """Decorator to register a function as a tool."""
    def decorator(func: Callable):
        tool_registry.register_from_function(
            func=func,
            name=name,
            description=description,
            category=category,
            dangerous=dangerous,
            sandbox_required=sandbox_required,
            requires_confirmation=requires_confirmation,
        )
        return func
    return decorator
