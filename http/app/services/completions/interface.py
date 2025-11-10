"""Interface contract for LLM completion services."""

from abc import ABC, abstractmethod
from typing import AsyncGenerator

from openai.types.chat import ChatCompletionMessageParam


class ModelInfo:
    """Model information for listing available models."""

    def __init__(
        self,
        model_id: str,
        provider: str,
        description: str | None = None,
        capabilities: list[str] | None = None,
    ):
        """
        Initialize model information.

        Args:
            model_id: Unique identifier for the model
            provider: Provider name (e.g., "openai", "google", "custom")
            description: Optional human-readable description
            capabilities: Optional list of capabilities (e.g., ["chat", "completion", "streaming"])
        """
        self.model_id = model_id
        self.provider = provider
        self.description = description
        self.capabilities = capabilities or ["chat", "completion", "streaming"]

    def to_dict(self) -> dict[str, str]:
        """
        Convert to OpenAI-compatible model dict format.

        Returns:
            Dictionary with model information
        """
        return {
            "id": self.model_id,
            "object": "model",
            "owned_by": self.provider,
        }


class ICompletionService(ABC):
    """Abstract interface for LLM completion services."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """
        Get the provider name for this service.

        Returns:
            Provider identifier (e.g., "openai", "google", "custom")
        """
        pass

    @abstractmethod
    def list_available_models(self) -> list[ModelInfo]:
        """
        List all available models for this service.

        Returns:
            List of ModelInfo objects describing available models
        """
        pass

    @abstractmethod
    async def generate_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """
        Generate a completion from the specified model.

        Args:
            messages: List of chat messages in OpenAI format
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text completion
        """
        pass

    @abstractmethod
    async def generate_completion_stream(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming completion from the specified model.

        Args:
            messages: List of chat messages
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Yields:
            Text chunks as they are generated
        """
        pass