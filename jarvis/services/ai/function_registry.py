"""
JARVIS Function Registry — Registry for AI-callable tools/functions.

Functions registered here become available to Gemini for function calling,
allowing JARVIS to perform real-world actions (open apps, control system, etc.)
"""

from __future__ import annotations

import inspect
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine

from loguru import logger


@dataclass
class RegisteredFunction:
    """A function registered for AI tool calling."""
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Any | Coroutine]
    category: str = "general"
    requires_confirmation: bool = False


class FunctionRegistry:
    """Registry for AI-callable functions.

    Functions are registered with metadata that gets passed to Gemini as tool
    definitions. When Gemini decides to call a function, the orchestrator looks
    it up here and executes it.
    """

    def __init__(self) -> None:
        self._functions: dict[str, RegisteredFunction] = {}

    def register(
        self,
        name: str | None = None,
        description: str = "",
        parameters: dict[str, Any] | None = None,
        category: str = "general",
        requires_confirmation: bool = False,
    ) -> Callable:
        """Decorator to register a function for AI tool calling.

        Args:
            name: Function name (defaults to actual function name).
            description: Human-readable description for the AI.
            parameters: JSON Schema for function parameters.
            category: Function category for grouping.
            requires_confirmation: Whether to ask user before executing.

        Returns:
            The decorated function (unchanged).
        """

        def decorator(func: Callable) -> Callable:
            func_name = name or func.__name__
            func_desc = description or func.__doc__ or f"Execute {func_name}"

            # Auto-generate parameters schema from type hints if not provided
            func_params = parameters or self._infer_parameters(func)

            registered = RegisteredFunction(
                name=func_name,
                description=func_desc,
                parameters=func_params,
                handler=func,
                category=category,
                requires_confirmation=requires_confirmation,
            )

            self._functions[func_name] = registered
            logger.debug("Registered function: {} ({})", func_name, category)

            return func

        return decorator

    def get(self, name: str) -> RegisteredFunction | None:
        """Get a registered function by name."""
        return self._functions.get(name)

    async def execute(self, name: str, **kwargs: Any) -> Any:
        """Execute a registered function.

        Args:
            name: Function name.
            **kwargs: Function arguments.

        Returns:
            Function result.

        Raises:
            KeyError: If function is not registered.
        """
        func = self._functions.get(name)
        if not func:
            raise KeyError(f"Function '{name}' is not registered")

        logger.info("Executing function: {}({})", name, kwargs)

        try:
            if inspect.iscoroutinefunction(func.handler):
                result = await func.handler(**kwargs)
            else:
                result = func.handler(**kwargs)

            logger.info("Function {} completed successfully", name)
            return result

        except Exception as e:
            logger.error("Function {} failed: {}", name, str(e))
            return {"error": str(e)}

    def get_tool_definitions(self, categories: list[str] | None = None) -> list[dict[str, Any]]:
        """Get Gemini-compatible tool definitions.

        Args:
            categories: Filter by categories. None returns all.

        Returns:
            List of tool definition dicts for Gemini API.
        """
        tools = []
        for func in self._functions.values():
            if categories and func.category not in categories:
                continue
            tools.append({
                "name": func.name,
                "description": func.description,
                "parameters": func.parameters,
            })
        return tools

    def list_functions(self) -> list[str]:
        """List all registered function names."""
        return list(self._functions.keys())

    def _infer_parameters(self, func: Callable) -> dict[str, Any]:
        """Infer JSON Schema parameters from function type hints."""
        sig = inspect.signature(func)
        properties: dict[str, Any] = {}
        required: list[str] = []

        type_map = {
            str: "string",
            int: "integer",
            float: "number",
            bool: "boolean",
        }

        for param_name, param in sig.parameters.items():
            if param_name in ("self", "cls"):
                continue

            annotation = param.annotation
            param_type = type_map.get(annotation, "string")

            properties[param_name] = {"type": param_type}

            if param.default is inspect.Parameter.empty:
                required.append(param_name)

        schema: dict[str, Any] = {"type": "object", "properties": properties}
        if required:
            schema["required"] = required

        return schema


# Global function registry singleton
function_registry = FunctionRegistry()
