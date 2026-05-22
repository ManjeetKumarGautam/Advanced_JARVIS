"""
JARVIS Gemini Client — Google Gemini API integration with function calling.

This is the primary AI brain of JARVIS, handling all LLM interactions including
conversation, tool use, and multimodal understanding.
"""

from __future__ import annotations

import asyncio
from typing import Any, AsyncGenerator

from google import genai
from google.genai import types
from loguru import logger

from config.constants import JARVIS_SYSTEM_PROMPT
from config.settings import get_settings


class GeminiClient:
    """Google Gemini API client with function calling support."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client: genai.Client | None = None
        self._model_name: str = self._settings.gemini_model

    @property
    def client(self) -> genai.Client:
        """Lazy-initialize the Gemini client."""
        if self._client is None:
            if not self._settings.google_api_key:
                raise ValueError(
                    "GOOGLE_API_KEY is not set. Please set it in your .env file."
                )
            self._client = genai.Client(api_key=self._settings.google_api_key)
            logger.info("Gemini client initialized | model={}", self._model_name)
        return self._client

    async def chat(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        tools: list[dict[str, Any]] | None = None,
        system_prompt: str | None = None,
    ) -> str:
        """Send a message and get a complete response.

        Args:
            message: The user's message.
            history: Previous conversation messages [{role, content}, ...].
            tools: Function definitions for tool calling.
            system_prompt: Custom system prompt (defaults to JARVIS personality).

        Returns:
            The AI's text response.
        """
        contents = self._build_contents(message, history)
        config = self._build_config(system_prompt, tools)

        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self._model_name,
                contents=contents,
                config=config,
            )

            if response.text:
                return response.text

            # Handle function calls
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if part.function_call:
                        return await self._handle_function_call(
                            part.function_call, contents, config, tools
                        )

            return "I apologize, sir. I wasn't able to generate a response."

        except Exception as e:
            logger.error("Gemini API error: {}", str(e))
            raise

    async def chat_stream(
        self,
        message: str,
        history: list[dict[str, str]] | None = None,
        tools: list[dict[str, Any]] | None = None,
        system_prompt: str | None = None,
    ) -> AsyncGenerator[str, None]:
        """Stream a response token by token.

        Args:
            message: The user's message.
            history: Previous conversation messages.
            tools: Function definitions for tool calling.
            system_prompt: Custom system prompt.

        Yields:
            Response text chunks as they arrive.
        """
        contents = self._build_contents(message, history)
        config = self._build_config(system_prompt, tools)

        try:
            response_stream = await asyncio.to_thread(
                lambda: self.client.models.generate_content_stream(
                    model=self._model_name,
                    contents=contents,
                    config=config,
                )
            )

            for chunk in response_stream:
                if chunk.text:
                    yield chunk.text

        except Exception as e:
            logger.error("Gemini streaming error: {}", str(e))
            yield f"I encountered an error, sir: {str(e)}"

    async def _handle_function_call(
        self,
        function_call: Any,
        contents: list,
        config: Any,
        tools: list[dict[str, Any]] | None,
    ) -> str:
        """Handle a function call from the model.

        This method is called when Gemini wants to use a tool. The actual
        tool execution is handled by the orchestrator — this just extracts
        the function call details.
        """
        func_name = function_call.name
        func_args = dict(function_call.args) if function_call.args else {}

        logger.info("Gemini requested function call: {}({})", func_name, func_args)

        # Return the function call details for the orchestrator to handle
        return f"__FUNCTION_CALL__:{func_name}:{str(func_args)}"

    def _build_contents(
        self, message: str, history: list[dict[str, str]] | None
    ) -> list:
        """Build the contents list from message and history."""
        contents = []

        if history:
            for msg in history:
                role = "user" if msg["role"] == "user" else "model"
                contents.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=msg["content"])],
                    )
                )

        # Add current message
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=message)],
            )
        )

        return contents

    def _build_config(
        self,
        system_prompt: str | None,
        tools: list[dict[str, Any]] | None,
    ) -> types.GenerateContentConfig:
        """Build the generation config."""
        config_params: dict[str, Any] = {
            "system_instruction": system_prompt or JARVIS_SYSTEM_PROMPT,
            "temperature": self._settings.gemini_temperature,
            "max_output_tokens": self._settings.gemini_max_tokens,
        }

        if tools:
            tool_declarations = []
            for tool in tools:
                tool_declarations.append(
                    types.Tool(
                        function_declarations=[
                            types.FunctionDeclaration(
                                name=tool["name"],
                                description=tool["description"],
                                parameters=tool.get("parameters"),
                            )
                        ]
                    )
                )
            config_params["tools"] = tool_declarations

        return types.GenerateContentConfig(**config_params)

    async def analyze_image(self, image_bytes: bytes, prompt: str = "Describe this image") -> str:
        """Analyze an image using Gemini's multimodal capabilities.

        Args:
            image_bytes: Raw image bytes.
            prompt: Analysis prompt.

        Returns:
            AI analysis of the image.
        """
        try:
            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self._model_name,
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_bytes(data=image_bytes, mime_type="image/png"),
                            types.Part.from_text(text=prompt),
                        ],
                    )
                ],
                config=types.GenerateContentConfig(
                    system_instruction=JARVIS_SYSTEM_PROMPT,
                    temperature=0.4,
                ),
            )
            return response.text or "I couldn't analyze the image, sir."
        except Exception as e:
            logger.error("Image analysis error: {}", str(e))
            raise
