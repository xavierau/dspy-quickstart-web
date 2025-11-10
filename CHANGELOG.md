# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2025-11-09

### Added
- Initial project skeleton structure
- FastAPI HTTP server with OpenAI-compatible endpoints
- Console application with interactive chat CLI
- HuggingFace ChatUI integration with pnpm support
- Multi-provider LLM service (OpenAI, Google Gemini, DSPy)
- Comprehensive documentation (README, QUICKSTART, PROJECT_SUMMARY)
- Test suite with pytest
- Development tools (ruff, mypy, pytest-cov)
- Makefile for common development tasks
- Automated setup scripts

### Changed
- **BREAKING**: Migrated to official OpenAI types instead of custom Pydantic models
  - `http/app/routers/openai.py` now uses `openai.types.chat.*` types
  - `http/app/services/llm.py` uses `ChatCompletionMessageParam` for messages
  - Ensures 100% compatibility with OpenAI SDK and ecosystem tools
  - Custom models in `http/app/models/openai.py` are now deprecated (kept for reference)

### Technical Details

#### OpenAI Types Migration

**Before:**
```python
from ..models.openai import ChatMessage, ChatCompletionResponse

@router.post("/chat/completions")
async def create_chat_completion(
    request: ChatCompletionRequest,
) -> ChatCompletionResponse:
    # Custom Pydantic models
```

**After:**
```python
from openai.types.chat import ChatCompletion, ChatCompletionMessageParam

@router.post("/chat/completions", response_model=None)
async def create_chat_completion(
    request: ChatCompletionRequest,
) -> ChatCompletion | StreamingResponse:
    # Official OpenAI types
```

**Benefits:**
- True OpenAI SDK compatibility
- No manual type conversion needed
- Automatic updates with OpenAI SDK
- Better type checking with official types
- Reduced maintenance burden

**Migration Guide:**
If you've been using the custom models, update your code to use official types:
```python
from openai.types.chat import (
    ChatCompletion,
    ChatCompletionChunk,
    ChatCompletionMessage,
    ChatCompletionMessageParam,
)
```

### Dependencies
- Python >=3.13
- fastapi >=0.115.0
- openai >=1.54.0
- google-generativeai >=0.8.3
- mem0ai >=0.1.0
- dspy-ai >=2.5.0
- pydantic >=2.9.0
- And more (see pyproject.toml)

### Infrastructure
- UV package manager for dependency management
- Hatchling build backend
- pytest for testing
- ruff for linting and formatting
- mypy for type checking
