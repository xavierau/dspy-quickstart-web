"""OpenAI-compatible API router using official OpenAI types."""

import time
from typing import Any, AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from openai.types.chat import (
    ChatCompletion,
    ChatCompletionChunk,
    ChatCompletionMessage,
    ChatCompletionMessageParam,
)
from openai.types.chat.chat_completion import Choice
from openai.types.chat.chat_completion_chunk import Choice as ChunkChoice
from openai.types.chat.chat_completion_chunk import ChoiceDelta
from openai.types.completion_usage import CompletionUsage
from pydantic import BaseModel, Field

from ..config import settings
from ..services.completions import get_all_models
from ..services.llm import LLMService

router = APIRouter(prefix="/v1", tags=["openai"])


class ChatCompletionRequest(BaseModel):
    """Request model for chat completions using OpenAI parameters."""

    model: str
    messages: list[ChatCompletionMessageParam]
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    top_p: float = Field(default=1.0, ge=0.0, le=1.0)
    n: int = Field(default=1, ge=1, le=10)
    stream: bool = False
    max_tokens: int | None = Field(default=None, ge=1)
    presence_penalty: float = Field(default=0.0, ge=-2.0, le=2.0)
    frequency_penalty: float = Field(default=0.0, ge=-2.0, le=2.0)
    user: str | None = None


@router.post("/chat/completions", response_model=None)
async def create_chat_completion(
    request: ChatCompletionRequest,
) -> ChatCompletion | StreamingResponse | Any:
    """
    Create a chat completion using OpenAI-compatible API.

    This endpoint uses official OpenAI types for full compatibility
    with OpenAI SDKs and tools.
    """
    try:
        llm_service = LLMService()

        if request.stream:
            return StreamingResponse(
                _stream_chat_completion(request, llm_service),
                media_type="text/event-stream",
            )

        # Non-streaming response
        response_text = await llm_service.generate_completion(
            messages=request.messages,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )

        # Generate unique ID with timestamp
        completion_id = f"chatcmpl-{int(time.time() * 1000)}"
        created_timestamp = int(time.time())

        # Estimate token usage (simplified - in production, use tiktoken)
        prompt_tokens = sum(
            len(str(msg.get("content", "")).split())
            for msg in request.messages
            if isinstance(msg, dict)
        )
        completion_tokens = len(response_text.split())

        # Return official OpenAI ChatCompletion type
        return ChatCompletion(
            id=completion_id,
            object="chat.completion",
            created=created_timestamp,
            model=request.model,
            choices=[
                Choice(
                    index=0,
                    message=ChatCompletionMessage(
                        role="assistant",
                        content=response_text,
                    ),
                    finish_reason="stop",
                )
            ],
            usage=CompletionUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
            ),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


async def _stream_chat_completion(
    request: ChatCompletionRequest,
    llm_service: LLMService,
) -> AsyncGenerator[str, None]:
    """Stream chat completion chunks using official OpenAI types."""
    completion_id = f"chatcmpl-{int(time.time() * 1000)}"
    created_timestamp = int(time.time())

    async for chunk_text in llm_service.generate_completion_stream(
        messages=request.messages,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    ):
        # Create chunk using official OpenAI ChatCompletionChunk type
        chunk = ChatCompletionChunk(
            id=completion_id,
            object="chat.completion.chunk",
            created=created_timestamp,
            model=request.model,
            choices=[
                ChunkChoice(
                    index=0,
                    delta=ChoiceDelta(
                        role="assistant",
                        content=chunk_text,
                    ),
                    finish_reason=None,
                )
            ],
        )
        yield f"data: {chunk.model_dump_json()}\n\n"

    # Send final chunk with finish_reason
    final_chunk = ChatCompletionChunk(
        id=completion_id,
        object="chat.completion.chunk",
        created=created_timestamp,
        model=request.model,
        choices=[
            ChunkChoice(
                index=0,
                delta=ChoiceDelta(),
                finish_reason="stop",
            )
        ],
    )
    yield f"data: {final_chunk.model_dump_json()}\n\n"
    yield "data: [DONE]\n\n"


@router.get("/models")
async def list_models() -> dict[str, list[dict[str, str]]]:
    """
    List available models from all discovered completion services.

    This endpoint dynamically discovers all completion services in the
    completions directory and aggregates their available models.

    Returns:
        Dictionary with "data" key containing list of model objects
        in OpenAI-compatible format.
    """
    try:
        # Get all models from discovered services
        models = get_all_models(
            openai_api_key=settings.openai_api_key,
            google_api_key=settings.google_api_key,
        )

        # Add configured models from settings if they're not already in the list
        model_ids = {model["id"] for model in models}

        # Add DSPy model if configured and not already present
        if settings.dspy_model and settings.dspy_model not in model_ids:
            models.append({
                "id": settings.dspy_model,
                "object": "model",
                "owned_by": "dspy",
            })

        return {"data": models}

    except Exception as e:
        # Fallback to static list if discovery fails
        return {
            "data": [
                {"id": settings.openai_model, "object": "model", "owned_by": "openai"},
                {"id": settings.google_model, "object": "model", "owned_by": "google"},
                {"id": settings.dspy_model, "object": "model", "owned_by": "dspy"},
            ]
        }
