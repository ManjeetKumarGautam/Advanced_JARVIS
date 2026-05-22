"""
Tests for the AI Orchestrator.
"""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestOrchestrator:
    """Test suite for the AI Orchestrator."""

    def test_orchestrator_init(self):
        """Test orchestrator initialization."""
        from jarvis.core.orchestrator import Orchestrator
        
        with patch("jarvis.services.ai.gemini_client.GeminiClient"):
            orchestrator = Orchestrator()
            assert orchestrator is not None
            assert orchestrator.status.value == "idle"

    def test_greeting(self):
        """Test that greetings are generated."""
        from jarvis.core.personality import Personality
        greeting = Personality.get_greeting()
        assert isinstance(greeting, str)
        assert len(greeting) > 0

    def test_acknowledgment(self):
        """Test random acknowledgment generation."""
        from jarvis.core.personality import Personality
        ack = Personality.get_acknowledgment()
        assert isinstance(ack, str)
        assert ack in Personality.ACKNOWLEDGMENTS

    def test_context_manager(self):
        """Test context manager operations."""
        from jarvis.core.context_manager import ContextManager
        ctx = ContextManager()

        assert ctx.user.user_id == 1
        assert ctx.conversation.turn_count == 0

        ctx.increment_turn()
        assert ctx.conversation.turn_count == 1

        ctx.add_intent("open_app")
        assert "open_app" in ctx.conversation.intent_history

        ctx.add_entity("app_name", "chrome")
        assert ctx.conversation.entities["app_name"] == "chrome"

    def test_context_summary(self):
        """Test context summary generation."""
        from jarvis.core.context_manager import ContextManager
        ctx = ContextManager()
        ctx.increment_turn()
        ctx.add_intent("greeting")

        summary = ctx.get_context_summary()
        assert summary["turn_count"] == 1
        assert "greeting" in summary["recent_intents"]


class TestFunctionRegistry:
    """Test suite for the Function Registry."""

    def test_register_function(self):
        """Test function registration."""
        from jarvis.services.ai.function_registry import FunctionRegistry
        registry = FunctionRegistry()

        @registry.register(
            name="test_func",
            description="A test function",
            parameters={"type": "object", "properties": {"x": {"type": "integer"}}},
        )
        def test_func(x: int) -> int:
            return x * 2

        assert "test_func" in registry.list_functions()

    def test_get_tool_definitions(self):
        """Test tool definition generation."""
        from jarvis.services.ai.function_registry import FunctionRegistry
        registry = FunctionRegistry()

        @registry.register(
            name="greet",
            description="Say hello",
            parameters={"type": "object", "properties": {}},
            category="general",
        )
        def greet():
            return "hello"

        tools = registry.get_tool_definitions()
        assert len(tools) == 1
        assert tools[0]["name"] == "greet"

    @pytest.mark.asyncio
    async def test_execute_function(self):
        """Test function execution."""
        from jarvis.services.ai.function_registry import FunctionRegistry
        registry = FunctionRegistry()

        @registry.register(name="add", description="Add two numbers")
        def add(a: int = 0, b: int = 0) -> int:
            return a + b

        result = await registry.execute("add", a=3, b=4)
        assert result == 7

    @pytest.mark.asyncio
    async def test_execute_missing_function(self):
        """Test executing a non-existent function raises error."""
        from jarvis.services.ai.function_registry import FunctionRegistry
        registry = FunctionRegistry()

        with pytest.raises(KeyError):
            await registry.execute("nonexistent")
