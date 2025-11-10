# Using Official OpenAI Types

This project uses **official OpenAI Python SDK types** for maximum compatibility and reduced maintenance.

## Overview

Instead of maintaining custom Pydantic models that mimic OpenAI's API, we directly use the types from the `openai` package. This ensures:

- ✅ 100% compatibility with OpenAI SDK
- ✅ No manual type conversions
- ✅ Automatic updates with OpenAI SDK releases
- ✅ Better IDE autocomplete and type checking
- ✅ Works seamlessly with LangChain and other tools

## Available Types

### Chat Completion Types

```python
from openai.types.chat import (
    ChatCompletion,              # Non-streaming response
    ChatCompletionChunk,          # Streaming response chunk
    ChatCompletionMessage,        # Assistant message
    ChatCompletionMessageParam,   # Input message (user/system/assistant)
)

from openai.types.chat.chat_completion import Choice
from openai.types.chat.chat_completion_chunk import Choice as ChunkChoice
from openai.types.chat.chat_completion_chunk import ChoiceDelta
from openai.types.completion_usage import CompletionUsage
```

## Usage Examples

### Creating a Chat Completion Response

```python
from openai.types.chat import ChatCompletion, ChatCompletionMessage
from openai.types.chat.chat_completion import Choice
from openai.types.completion_usage import CompletionUsage
import time

completion = ChatCompletion(
    id=f"chatcmpl-{int(time.time() * 1000)}",
    object="chat.completion",
    created=int(time.time()),
    model="gpt-4o-mini",
    choices=[
        Choice(
            index=0,
            message=ChatCompletionMessage(
                role="assistant",
                content="Hello! How can I help you?",
            ),
            finish_reason="stop",
        )
    ],
    usage=CompletionUsage(
        prompt_tokens=10,
        completion_tokens=8,
        total_tokens=18,
    ),
)
```

### Handling Input Messages

```python
from openai.types.chat import ChatCompletionMessageParam

# Type-safe message handling
def process_messages(messages: list[ChatCompletionMessageParam]) -> str:
    """Process messages with proper typing."""
    for msg in messages:
        if isinstance(msg, dict):
            role = msg.get("role")
            content = msg.get("content")
            # Process...
    return "response"
```

### Streaming Responses

```python
from openai.types.chat import ChatCompletionChunk
from openai.types.chat.chat_completion_chunk import ChoiceDelta, Choice as ChunkChoice

chunk = ChatCompletionChunk(
    id="chatcmpl-123",
    object="chat.completion.chunk",
    created=int(time.time()),
    model="gpt-4o-mini",
    choices=[
        ChunkChoice(
            index=0,
            delta=ChoiceDelta(
                role="assistant",
                content="Hello",
            ),
            finish_reason=None,
        )
    ],
)
```

## Request Validation

We still use a custom `ChatCompletionRequest` model for FastAPI validation:

```python
from pydantic import BaseModel, Field
from openai.types.chat import ChatCompletionMessageParam

class ChatCompletionRequest(BaseModel):
    """Request model for chat completions."""
    model: str
    messages: list[ChatCompletionMessageParam]
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int | None = None
    stream: bool = False
    # ... other OpenAI parameters
```

This gives us:
- FastAPI request validation
- OpenAI-compatible message types
- Parameter validation with Pydantic

## Implementation Details

### Router (`http/app/routers/openai.py`)

```python
from openai.types.chat import ChatCompletion

@router.post("/chat/completions", response_model=None)
async def create_chat_completion(
    request: ChatCompletionRequest,
) -> ChatCompletion | StreamingResponse:
    """Returns official OpenAI ChatCompletion type."""
    # Implementation returns ChatCompletion instance
    return ChatCompletion(...)
```

**Note:** We use `response_model=None` because FastAPI can't auto-generate schemas for union types with `StreamingResponse`.

### Service Layer (`http/app/services/llm.py`)

```python
from openai.types.chat import ChatCompletionMessageParam

class LLMService:
    async def generate_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Accept official OpenAI message types."""
        # Pass directly to OpenAI client (no conversion needed!)
        response = await self.openai_client.chat.completions.create(
            model=model,
            messages=messages,  # Already correct type
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""
```

## Type Compatibility

### OpenAI SDK

```python
from openai import AsyncOpenAI

client = AsyncOpenAI(api_key="...")

# Types match perfectly
response = await client.chat.completions.create(
    model="gpt-4o-mini",
    messages=request.messages,  # ChatCompletionMessageParam
)
# response is ChatCompletion - same type we return!
```

### LangChain

```python
from langchain_openai import ChatOpenAI

# Our endpoint is drop-in compatible
chat = ChatOpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-required",
)

# Works seamlessly because we use official types
response = chat.invoke([{"role": "user", "content": "Hello"}])
```

### Direct API Calls

```bash
# Same format as OpenAI
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

## Benefits Over Custom Models

| Aspect | Custom Models | Official Types |
|--------|--------------|----------------|
| Compatibility | Requires manual sync | Automatic |
| Maintenance | Must update manually | SDK updates it |
| Type Safety | Good | Excellent |
| IDE Support | Basic | Full autocomplete |
| Documentation | Must write | OpenAI provides |
| Breaking Changes | Risk of mismatch | Guaranteed match |

## Migration from Custom Models

If you were using the old custom models (`http/app/models/openai.py`):

### Before
```python
from app.models.openai import ChatMessage, ChatCompletionResponse

messages = [
    ChatMessage(role="user", content="Hello")
]

response = ChatCompletionResponse(...)
```

### After
```python
from openai.types.chat import ChatCompletionMessageParam, ChatCompletion

messages: list[ChatCompletionMessageParam] = [
    {"role": "user", "content": "Hello"}
]

response = ChatCompletion(...)
```

## Testing

Our test suite validates OpenAI compatibility:

```python
def test_chat_completions_endpoint_structure(client: TestClient) -> None:
    """Test OpenAI-compatible response structure."""
    response = client.post("/v1/chat/completions", json={
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": "Hello"}],
    })

    data = response.json()
    assert data["object"] == "chat.completion"
    assert "choices" in data
    assert "usage" in data
```

## References

- [OpenAI Python SDK](https://github.com/openai/openai-python)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference/chat)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [FastAPI Response Models](https://fastapi.tiangolo.com/tutorial/response-model/)

## Best Practices

1. **Always use official types for responses**
   ```python
   return ChatCompletion(...)  # ✅ Good
   return custom_response       # ❌ Avoid
   ```

2. **Use Pydantic for request validation**
   ```python
   class ChatCompletionRequest(BaseModel):
       messages: list[ChatCompletionMessageParam]  # ✅ Validated + Official types
   ```

3. **No conversion in service layer**
   ```python
   # ✅ Pass messages directly
   await client.chat.completions.create(messages=messages)

   # ❌ Don't convert
   await client.chat.completions.create(
       messages=[{"role": m.role, "content": m.content} for m in messages]
   )
   ```

4. **Handle dict type properly**
   ```python
   for msg in messages:
       if isinstance(msg, dict):  # ✅ Type guard
           role = msg.get("role")
           content = msg.get("content")
   ```

## Troubleshooting

### Issue: Type errors with messages

**Problem:**
```python
# Type error: list[dict] not compatible with list[ChatCompletionMessageParam]
```

**Solution:**
```python
messages: list[ChatCompletionMessageParam] = [
    {"role": "user", "content": "Hello"}  # ✅ This is valid
]
```

### Issue: Response model validation error

**Problem:**
```
FastAPIError: Invalid args for response field!
```

**Solution:**
```python
# Add response_model=None for union types
@router.post("/chat/completions", response_model=None)
async def create_chat_completion(...) -> ChatCompletion | StreamingResponse:
```

### Issue: Streaming response format

**Problem:** Streaming chunks don't match OpenAI format

**Solution:**
```python
chunk = ChatCompletionChunk(...)
yield f"data: {chunk.model_dump_json()}\n\n"  # ✅ Use model_dump_json()
```

## Conclusion

Using official OpenAI types provides the best developer experience and ensures maximum compatibility with the OpenAI ecosystem. The small overhead of importing from the `openai` package is offset by the benefits of automatic updates, better type safety, and guaranteed API compatibility.
