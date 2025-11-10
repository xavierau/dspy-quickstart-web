"""LLM service for handling completions across different providers."""

from typing import AsyncGenerator

from openai.types.chat import ChatCompletionMessageParam

from ..config import settings
from .completions.interface import ICompletionService
from .utils import get_completion_service


class LLMService:
    """Service for routing requests to appropriate LLM providers using strategy pattern."""

    def __init__(self) -> None:
        """Initialize LLM service with default provider configurations."""
        self._default_openai_key = settings.openai_api_key
        self._default_google_key = settings.google_api_key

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
        service = self._get_service_for_model(model)
        return await service.generate_completion(messages, model, temperature, max_tokens)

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
        service = self._get_service_for_model(model)
        async for chunk in service.generate_completion_stream(
            messages, model, temperature, max_tokens
        ):
            yield chunk

    def _get_service_for_model(self, model: str) -> ICompletionService:
        """
        Route to appropriate service based on model name using strategy pattern.

        This method supports:
        1. Built-in providers (OpenAI, Google)
        2. Custom services via dynamic import (e.g., "cs_agent" -> CsAgentService)

        Args:
            model: Model identifier (e.g., "gpt-4", "gemini-pro", "cs_agent")

        Returns:
            Appropriate completion service for the model

        Raises:
            ValueError: If required API key is not configured
            ImportError: If custom service cannot be imported
            TypeError: If custom service doesn't implement ICompletionService
        """
        model_lower = model.lower()

        # Check for Google/Gemini models
        if "gemini" in model_lower or "google" in model_lower:
            if not self._default_google_key:
                raise ValueError(
                    "Google API key not configured. Cannot use Google models."
                )
            return get_completion_service("google_ai", self._default_google_key)

        # Check for OpenAI models
        if "gpt" in model_lower or "openai" in model_lower:
            return get_completion_service("open_ai", self._default_openai_key)

        # For other model names, try to dynamically import as custom service
        # e.g., "cs_agent" will try to import CsAgentService
        try:
            # Try without API key first (some services might not need it)
            return get_completion_service(model)
        except (ImportError, ValueError, TypeError) as e:
            # If that fails, provide helpful error message
            raise ImportError(
                f"Could not load service for model '{model}'. "
                f"Ensure a service class exists in completions directory "
                f"that implements ICompletionService. Error: {str(e)}"
            )
