# Bug Fix: StopAsyncIteration Causing RuntimeError in Gemini Streaming

**Date:** 2025-11-09
**Severity:** High
**Component:** LLM Service - Google Gemini Streaming
**Status:** Fixed

## Issue Description

The FastAPI application crashed with a `RuntimeError: async generator raised StopAsyncIteration` when streaming responses from Google Gemini models through the OpenAI-compatible `/v1/chat/completions` endpoint.

### Symptoms

```
RuntimeError: async generator raised StopAsyncIteration
```

Stack trace showed the error originated from:
- `http/app/services/llm.py:183` in `_stream_google_completion`
- Triggered during async iteration over Gemini's streaming response
- Error propagated through FastAPI's streaming response handler

### Environment

- Python Version: 3.13.2
- Framework: FastAPI with uvicorn
- LLM Provider: Google Gemini (via `google-generativeai` SDK)
- Endpoint: POST `/v1/chat/completions` with `stream=True`

## Root Cause Analysis

### Python 3.13+ Behavior Change

In Python 3.13+, [PEP 479](https://www.python.org/dev/peps/pep-0479/) enforcement was extended to async generators. This means:

1. When `StopAsyncIteration` is raised inside an async generator (even implicitly)
2. Python automatically converts it to a `RuntimeError`
3. This prevents `StopAsyncIteration` from leaking out of generators

### Library Issue

The Google Gemini SDK's `generate_content_async()` method with `stream=True` returns an async iterator that raises `StopAsyncIteration` when the stream ends, rather than simply returning. This is a common pattern in older async iterators but conflicts with Python 3.13+ semantics.

### Code Flow

```python
# BEFORE (Broken in Python 3.13+)
async def _stream_google_completion(...) -> AsyncGenerator[str, None]:
    response = await gemini_model.generate_content_async(..., stream=True)

    async for chunk in response:  # StopAsyncIteration raised here on stream end
        if chunk.text:
            yield chunk.text
    # StopAsyncIteration converts to RuntimeError and crashes
```

## Solution Implemented

Added explicit exception handling to catch `StopAsyncIteration` and handle it gracefully:

```python
# AFTER (Fixed)
async def _stream_google_completion(...) -> AsyncGenerator[str, None]:
    response = await gemini_model.generate_content_async(..., stream=True)

    try:
        async for chunk in response:
            if chunk.text:
                yield chunk.text
    except StopAsyncIteration:
        # Handle StopAsyncIteration gracefully (Python 3.13+ compatibility)
        return
```

### Files Modified

- `http/app/services/llm.py:192-198` - Added try-except block in `_stream_google_completion()`

## Troubleshooting Workflow

1. **Reproduced the issue** - Confirmed error occurs when calling streaming endpoint with Gemini models
2. **Analyzed stack trace** - Identified `StopAsyncIteration` → `RuntimeError` conversion
3. **Researched Python 3.13 changes** - Discovered PEP 479 async generator behavior
4. **Reviewed Gemini SDK behavior** - Confirmed SDK raises `StopAsyncIteration` on stream end
5. **Implemented fix** - Added exception handler to catch and gracefully handle the exception
6. **Verified fix** - Confirmed streaming now works correctly

## Prevention Strategies

### Immediate Actions

1. **Review all async generators** in the codebase for similar patterns
2. **Add linting rule** to detect bare async iteration over third-party async iterators
3. **Add integration test** for Gemini streaming endpoint

### Long-term Recommendations

1. **Wrap all third-party async iterators** in try-except blocks as a defensive pattern
2. **Monitor Gemini SDK updates** - This may be fixed in a future SDK release
3. **Consider Python version compatibility testing** - Add CI tests for Python 3.13+
4. **Document Python 3.13+ specific patterns** in coding guidelines

### Similar Patterns to Review

Search codebase for:
```python
async for ... in third_party_async_iterator:
```

Particularly with:
- OpenAI streaming responses (likely already compatible)
- Any other LLM provider integrations
- Third-party async data sources

## Testing Recommendations

### Unit Tests

```python
async def test_gemini_streaming_completion():
    """Test Gemini streaming handles StopAsyncIteration gracefully."""
    service = LLMService()
    messages = [{"role": "user", "content": "Hello"}]

    chunks = []
    async for chunk in service.generate_completion_stream(
        messages=messages,
        model="gemini-pro"
    ):
        chunks.append(chunk)

    assert len(chunks) > 0
    # Should complete without RuntimeError
```

### Integration Tests

- Test full request/response cycle through FastAPI endpoint
- Verify streaming response completes successfully
- Check that proper SSE format is maintained
- Ensure `[DONE]` marker is sent

## Related Files

- `http/app/services/llm.py` - LLM service implementation
- `http/app/routers/openai.py` - OpenAI-compatible API router
- `.venv/lib/python3.13/site-packages/google/generativeai/` - Gemini SDK

## References

- [PEP 479 - Change StopIteration handling inside generators](https://www.python.org/dev/peps/pep-0479/)
- [Python 3.13 Release Notes](https://docs.python.org/3.13/whatsnew/3.13.html)
- Google Generative AI Python SDK documentation

## Notes

This is a compatibility issue between Python 3.13's stricter async generator semantics and third-party library behavior. The fix is defensive programming that works across all Python versions while maintaining correct async generator semantics.
