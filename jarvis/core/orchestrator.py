"""
JARVIS AI Orchestrator — The central brain that coordinates all AI operations.

This is the main entry point for all user interactions. It routes requests
to the appropriate services (voice, vision, automation, plugins) and
manages the conversation lifecycle with Gemini.
"""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any, AsyncGenerator

from loguru import logger

from jarvis.core.context_manager import ContextManager
from jarvis.core.memory import AIMemory
from jarvis.core.personality import Personality
from jarvis.services.ai.conversation import ConversationService
from jarvis.services.ai.function_registry import FunctionRegistry, function_registry
from jarvis.services.ai.gemini_client import GeminiClient
from jarvis.schemas.websocket import AIStatus


class Orchestrator:
    """Central AI orchestrator — the brain of JARVIS.

    Coordinates between:
    - Gemini API (AI responses, function calling)
    - Conversation service (history, persistence)
    - Function registry (tool execution)
    - Context manager (state tracking)
    - Memory system (learning, preferences)
    """

    def __init__(self) -> None:
        self.gemini = GeminiClient()
        self.conversation = ConversationService()
        self.context = ContextManager()
        self.memory = AIMemory()
        self.personality = Personality()
        self.function_registry = function_registry

        self._status: AIStatus = AIStatus.IDLE
        self._status_callbacks: list = []

        logger.info("AI Orchestrator initialized")

    @property
    def status(self) -> AIStatus:
        return self._status

    async def set_status(self, status: AIStatus, detail: str = "") -> None:
        """Update AI status and notify listeners."""
        self._status = status
        for callback in self._status_callbacks:
            try:
                await callback(status, detail)
            except Exception as e:
                logger.error("Status callback error: {}", str(e))

    def on_status_change(self, callback) -> None:
        """Register a callback for status changes."""
        self._status_callbacks.append(callback)

    async def process_message(self, message: str, user_id: int = 1) -> str:
        """Process a user message and return the AI response.

        This is the main entry point for text-based interactions.

        Args:
            message: The user's text message.
            user_id: The user's ID.

        Returns:
            The AI's text response.
        """
        await self.set_status(AIStatus.THINKING, "Processing your request...")

        try:
            # Ensure active conversation
            if not self.conversation.active_conversation_id:
                await self.conversation.create_conversation(user_id=user_id)

            # Save user message
            await self.conversation.save_message("user", message)
            self.context.increment_turn()

            # Get tool definitions for Gemini
            tools = self.function_registry.get_tool_definitions()

            # Get conversation history
            history = self.conversation.get_history(max_messages=20)

            # Build enhanced prompt with context
            enhanced_message = self._enhance_message(message)

            # Call Gemini
            response = await self.gemini.chat(
                message=enhanced_message,
                history=history[:-1] if len(history) > 1 else None,  # Exclude current message
                tools=tools if tools else None,
            )

            # Handle function calls
            if response.startswith("__FUNCTION_CALL__:"):
                response = await self._execute_function_call(response, message, history)

            # Save assistant response
            await self.conversation.save_message("assistant", response)

            # Auto-title first conversation
            if self.context.conversation.turn_count == 1:
                await self.conversation.auto_title(
                    self.conversation.active_conversation_id, message
                )

            await self.set_status(AIStatus.IDLE)
            return response

        except Exception as e:
            logger.error("Orchestrator error: {}", str(e))
            await self.set_status(AIStatus.ERROR, str(e))
            error_response = self.personality.get_error_response()
            return f"{error_response} Error: {str(e)}"

    async def process_message_stream(
        self, message: str, user_id: int = 1
    ) -> AsyncGenerator[str, None]:
        """Process a message and stream the response.

        Yields response chunks as they arrive from Gemini.
        """
        await self.set_status(AIStatus.THINKING, "Processing...")

        try:
            if not self.conversation.active_conversation_id:
                await self.conversation.create_conversation(user_id=user_id)

            await self.conversation.save_message("user", message)
            self.context.increment_turn()

            tools = self.function_registry.get_tool_definitions()
            history = self.conversation.get_history(max_messages=20)
            enhanced_message = self._enhance_message(message)

            await self.set_status(AIStatus.SPEAKING)

            full_response = []
            async for chunk in self.gemini.chat_stream(
                message=enhanced_message,
                history=history[:-1] if len(history) > 1 else None,
                tools=tools if tools else None,
            ):
                full_response.append(chunk)
                yield chunk

            response_text = "".join(full_response)

            # Handle function calls in streamed response
            if response_text.startswith("__FUNCTION_CALL__:"):
                func_response = await self._execute_function_call(
                    response_text, message, history
                )
                yield func_response
                response_text = func_response

            await self.conversation.save_message("assistant", response_text)

            if self.context.conversation.turn_count == 1:
                await self.conversation.auto_title(
                    self.conversation.active_conversation_id, message
                )

            await self.set_status(AIStatus.IDLE)

        except Exception as e:
            logger.error("Stream error: {}", str(e))
            await self.set_status(AIStatus.ERROR, str(e))
            yield self.personality.get_error_response()

    async def _execute_function_call(
        self, response: str, original_message: str, history: list
    ) -> str:
        """Execute a function call requested by Gemini.

        Parses the function call, executes it, sends the result back to
        Gemini for a natural language response.
        """
        await self.set_status(AIStatus.EXECUTING, "Executing command...")

        try:
            # Parse: __FUNCTION_CALL__:func_name:{args_dict}
            parts = response.split(":", 2)
            func_name = parts[1]
            args_str = parts[2] if len(parts) > 2 else "{}"

            # Parse args (handle Python dict notation)
            try:
                args = json.loads(args_str.replace("'", '"'))
            except json.JSONDecodeError:
                # Try eval for simple dicts (safe since we control the function registry)
                args = {}

            logger.info("Executing function: {}({})", func_name, args)

            # Execute the function
            result = await self.function_registry.execute(func_name, **args)

            # Format result for Gemini to create a natural response
            result_str = json.dumps(result, default=str) if isinstance(result, dict) else str(result)

            # Ask Gemini to respond naturally based on the function result
            followup_prompt = (
                f"I just executed the '{func_name}' function for the user's request: '{original_message}'. "
                f"The result was: {result_str}. "
                f"Please provide a brief, natural response about what was done."
            )

            natural_response = await self.gemini.chat(
                message=followup_prompt,
                history=history,
            )

            return natural_response

        except KeyError as e:
            return f"I apologize, sir, but I don't have the capability to execute that function: {e}"
        except Exception as e:
            logger.error("Function execution error: {}", str(e))
            return f"I encountered an issue executing that command, sir: {str(e)}"

    def _enhance_message(self, message: str) -> str:
        """Enhance a user message with context information."""
        context = self.context.get_context_summary()

        # Add context hints for the AI
        hints = []
        if context["turn_count"] == 0:
            hints.append("This is the start of a new conversation.")

        from datetime import datetime
        now = datetime.now()
        hints.append(f"Current time: {now.strftime('%I:%M %p, %A, %B %d, %Y')}")

        if hints:
            context_prefix = " | ".join(hints)
            return f"[Context: {context_prefix}]\n\nUser: {message}"

        return message

    async def new_conversation(self, user_id: int = 1) -> int:
        """Start a new conversation."""
        self.context.new_conversation()
        return await self.conversation.create_conversation(user_id=user_id)

    def get_greeting(self) -> str:
        """Get an appropriate greeting."""
        return self.personality.get_greeting()
