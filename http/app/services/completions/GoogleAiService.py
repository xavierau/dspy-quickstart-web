"""Google AI (Gemini) completion service implementation."""

from typing import AsyncGenerator

import google.generativeai as genai
from openai.types.chat import ChatCompletionMessageParam

from .interface import ICompletionService, ModelInfo


class GoogleAiService(ICompletionService):
    """Service for interacting with Google Gemini models."""

    def __init__(self, api_key: str) -> None:
        """
        Initialize Google AI client.

        Args:
            api_key: Google AI API key
        """
        genai.configure(api_key=api_key)

    @property
    def provider_name(self) -> str:
        """Get the provider name."""
        return "google"

    def list_available_models(self) -> list[ModelInfo]:
        """
        List available Google Gemini models.

        Returns:
            List of ModelInfo objects for Google models
        """
        return [
        ModelInfo(
                model_id="gemini-2.5-pro",
                provider=self.provider_name,
                description="Latest Gemini 2.5 Pro model",
                capabilities=["chat", "completion", "streaming", "vision"],
            ),
        ModelInfo(
                model_id="gemini-2.5-flash",
                provider=self.provider_name,
                description="Latest Gemini 2.5 Flash model",
                capabilities=["chat", "completion", "streaming", "vision"],
            ),
            ModelInfo(
                model_id="gemini-2.5-flash-lite",
                provider=self.provider_name,
                description="Latest Gemini 2.5 Flash Lite model",
                capabilities=["chat", "completion", "streaming", "vision"],
            )
        ]

    async def generate_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """
        Generate a completion using Google Gemini.

        Args:
            messages: List of chat messages in OpenAI format
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text completion
        """
        gemini_model = genai.GenerativeModel(model)
        conversation = self._convert_messages_to_gemini_format(messages)

        response = await gemini_model.generate_content_async(
            conversation,
            generation_config=genai.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
        )
        return response.text

    async def generate_completion_stream(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream completion using Google Gemini.

        Args:
            messages: List of chat messages
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Yields:
            Text chunks as they are generated
        """
        gemini_model = genai.GenerativeModel(model)
        conversation = self._convert_messages_to_gemini_format(messages)

        response = await gemini_model.generate_content_async(
            conversation,
            generation_config=genai.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
            stream=True,
        )

        try:
            async for chunk in response:
                if chunk.text:
                    yield chunk.text
        except StopAsyncIteration:
            # Handle StopAsyncIteration gracefully (Python 3.13+ compatibility)
            return

    def _convert_messages_to_gemini_format(
        self, messages: list[ChatCompletionMessageParam]
    ) -> list[dict]:
        """
        Convert OpenAI message format to Gemini format.

        Args:
            messages: List of chat messages in OpenAI format

        Returns:
            List of messages in Gemini format
        """
        conversation = []
        for msg in messages:
            if isinstance(msg, dict):
                role = msg.get("role", "")
                content = msg.get("content", "")

                if role == "system":
                    # Gemini doesn't have system role, prepend to first user message
                    conversation.append({"role": "user", "parts": [content]})
                elif role == "user":
                    conversation.append({"role": "user", "parts": [content]})
                elif role == "assistant":
                    conversation.append({"role": "model", "parts": [content]})

        return conversation
