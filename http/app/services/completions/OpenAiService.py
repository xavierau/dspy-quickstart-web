"""OpenAI completion service implementation."""

from typing import AsyncGenerator

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from .interface import ICompletionService, ModelInfo


class OpenAiService(ICompletionService):
    """Service for interacting with OpenAI models."""

    def __init__(self, api_key: str) -> None:
        """
        Initialize OpenAI client.

        Args:
            api_key: OpenAI API key
        """
        self.client = AsyncOpenAI(api_key=api_key)

    @property
    def provider_name(self) -> str:
        """Get the provider name."""
        return "openai"

    def list_available_models(self) -> list[ModelInfo]:
        """
        List available OpenAI models.

        Returns:
            List of ModelInfo objects for OpenAI models
        """
        return [
            ModelInfo(
                model_id="gpt-4o",
                provider=self.provider_name,
                description="Most advanced GPT-4 model",
                capabilities=["chat", "completion", "streaming", "vision"],
            ),
            ModelInfo(
                model_id="gpt-4o-mini",
                provider=self.provider_name,
                description="Affordable and intelligent small model",
                capabilities=["chat", "completion", "streaming"],
            ),
            ModelInfo(
                model_id="gpt-4-turbo",
                provider=self.provider_name,
                description="GPT-4 Turbo with 128K context",
                capabilities=["chat", "completion", "streaming", "vision"],
            ),
            ModelInfo(
                model_id="gpt-3.5-turbo",
                provider=self.provider_name,
                description="Fast and cost-effective model",
                capabilities=["chat", "completion", "streaming"],
            ),
        ]

    async def generate_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """
        Generate a completion using OpenAI.

        Args:
            messages: List of chat messages in OpenAI format
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text completion
        """
        response = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""

    async def generate_completion_stream(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream completion using OpenAI.

        Args:
            messages: List of chat messages
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Yields:
            Text chunks as they are generated
        """
        stream = await self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
