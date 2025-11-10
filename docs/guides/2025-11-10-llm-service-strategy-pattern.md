# LLM Service Strategy Pattern Implementation Guide

**Date:** 2025-11-10
**Status:** Active

## Overview

This guide explains how to use and extend the LLM service with the strategy pattern implementation. The refactored service allows for dynamic loading of completion service providers through a clean, extensible interface.

## Architecture

The implementation follows clean architecture and SOLID principles:

```
app/services/
├── llm.py                    # Main LLM service (router)
├── utils.py                  # Strategy pattern helper functions
└── completions/
    ├── interface.py          # ICompletionService interface
    ├── OpenAiService.py      # OpenAI implementation
    ├── GoogleAiService.py    # Google Gemini implementation
    └── [CustomService].py    # Your custom services
```

## Key Components

### 1. ICompletionService Interface (http/app/services/completions/interface.py:9-54)

All completion services must implement this interface:

```python
class ICompletionService(ABC):
    @abstractmethod
    async def generate_completion(...) -> str: ...

    @abstractmethod
    async def generate_completion_stream(...) -> AsyncGenerator[str, None]: ...
```

### 2. ServiceRegistry (http/app/services/utils.py:10-155)

Manages service instances with caching:
- Dynamically imports service classes
- Validates interface implementation
- Caches instances for performance

### 3. LLMService (http/app/services/llm.py:13-111)

Router that delegates to appropriate service based on model name.

## Usage Examples

### Basic Usage with Built-in Providers

```python
from app.services.llm import LLMService

llm_service = LLMService()

# OpenAI
messages = [{"role": "user", "content": "Hello!"}]
response = await llm_service.generate_completion(
    messages=messages,
    model="gpt-4"
)

# Google Gemini
response = await llm_service.generate_completion(
    messages=messages,
    model="gemini-pro"
)
```

### Using the Strategy Pattern Helper Directly

```python
from app.services.utils import get_completion_service

# Get a specific service
openai_service = get_completion_service("open_ai", api_key="sk-...")
response = await openai_service.generate_completion(messages, "gpt-4")
```

### Creating a Custom Service

To add a new completion service (e.g., `cs_agent`):

1. **Create the service file** `completions/CsAgentService.py`:

```python
"""Custom CS Agent completion service."""

from typing import AsyncGenerator
from openai.types.chat import ChatCompletionMessageParam
from .interface import ICompletionService


class CsAgentService(ICompletionService):
    """Service for CS Agent model."""

    def __init__(self, api_key: str | None = None) -> None:
        """Initialize service (api_key optional if not needed)."""
        self.api_key = api_key
        # Your initialization logic here

    async def generate_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """Generate completion using CS Agent."""
        # Your implementation here
        return "Response from CS Agent"

    async def generate_completion_stream(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[str, None]:
        """Stream completion using CS Agent."""
        # Your streaming implementation here
        yield "Chunk from CS Agent"
```

2. **Use it directly**:

```python
# LLMService will automatically load it
llm_service = LLMService()
response = await llm_service.generate_completion(
    messages=messages,
    model="cs_agent"  # Automatically loads CsAgentService
)

# Or use the helper directly
from app.services.utils import get_completion_service
service = get_completion_service("cs_agent")
```

## Naming Conventions

The strategy pattern uses automatic name conversion:

| Service Name (snake_case) | Class Name (PascalCase) | File Name |
|---------------------------|-------------------------|-----------|
| `cs_agent`                | `CsAgentService`        | `CsAgentService.py` |
| `open_ai`                 | `OpenAiService`         | `OpenAiService.py` |
| `google_ai`               | `GoogleAiService`       | `GoogleAiService.py` |
| `custom_model`            | `CustomModelService`    | `CustomModelService.py` |

## Model Name Routing

The LLMService routes based on model name patterns:

- Models containing `"gpt"` or `"openai"` → `OpenAiService`
- Models containing `"gemini"` or `"google"` → `GoogleAiService`
- All other model names → Dynamically loads `{ModelName}Service`

## Caching

Services are cached by default to improve performance:

```python
from app.services.utils import clear_service_cache, _global_registry

# Check if cached
is_cached = _global_registry.is_cached("cs_agent")

# Clear cache if needed
clear_service_cache()
```

## Error Handling

The strategy pattern provides clear error messages:

```python
try:
    service = get_completion_service("nonexistent_service")
except ImportError as e:
    # "Could not import service module..."
    print(f"Service not found: {e}")
except TypeError as e:
    # "...does not implement ICompletionService interface"
    print(f"Invalid service: {e}")
except ValueError as e:
    # "Failed to instantiate..."
    print(f"Initialization failed: {e}")
```

## Best Practices

1. **Interface Compliance**: Always implement `ICompletionService` interface
2. **Error Handling**: Properly handle API errors in your service
3. **Type Hints**: Use proper type annotations for better IDE support
4. **Docstrings**: Document your service methods thoroughly
5. **Testing**: Write tests for each custom service
6. **API Keys**: Handle API keys securely, don't hardcode them

## Testing Custom Services

```python
import pytest
from app.services.completions.CsAgentService import CsAgentService
from app.services.completions.interface import ICompletionService

def test_cs_agent_implements_interface():
    """Ensure CsAgentService implements ICompletionService."""
    assert issubclass(CsAgentService, ICompletionService)

@pytest.mark.asyncio
async def test_cs_agent_generate_completion():
    """Test completion generation."""
    service = CsAgentService()
    messages = [{"role": "user", "content": "Hello"}]
    response = await service.generate_completion(messages, "cs_agent")
    assert isinstance(response, str)
    assert len(response) > 0
```

## Migration from Old Implementation

If you have existing code using the old LLMService:

**Before:**
```python
# Old code continues to work unchanged
llm_service = LLMService()
response = await llm_service.generate_completion(messages, "gpt-4")
```

**After (with new features):**
```python
# New code can use custom services
llm_service = LLMService()
response = await llm_service.generate_completion(messages, "cs_agent")
```

The refactoring is backward compatible - existing code continues to work without changes.

## Dynamic Model Discovery

The system now supports automatic model discovery from all services:

### Service Discovery

```python
from app.services.completions import discover_services, get_all_models

# Discover all available services
services = discover_services()
print(f"Found services: {list(services.keys())}")
# Output: ['OpenAiService', 'GoogleAiService', 'CsAgentService', ...]

# Get all models from all services
models = get_all_models(
    openai_api_key="sk-...",
    google_api_key="AI..."
)
# Returns: [{"id": "gpt-4", "object": "model", "owned_by": "openai"}, ...]
```

### Implementing Model Listing in Custom Services

When creating a custom service, implement the required methods:

```python
class CsAgentService(ICompletionService):
    @property
    def provider_name(self) -> str:
        """Return the provider name."""
        return "custom"

    def list_available_models(self) -> list[ModelInfo]:
        """List models this service supports."""
        return [
            ModelInfo(
                model_id="cs-agent-v1",
                provider=self.provider_name,
                description="Customer service agent model",
                capabilities=["chat", "completion", "streaming"],
            ),
        ]
```

### API Endpoint

The `/v1/models` endpoint automatically discovers and lists all available models:

```bash
curl http://localhost:8003/v1/models
```

Response:
```json
{
  "data": [
    {"id": "gpt-4o", "object": "model", "owned_by": "openai"},
    {"id": "gemini-1.5-pro", "object": "model", "owned_by": "google"},
    {"id": "cs-agent-v1", "object": "model", "owned_by": "custom"}
  ]
}
```

## Related Files

- Interface: `http/app/services/completions/interface.py`
- Strategy Helper: `http/app/services/utils.py`
- Main Service: `http/app/services/llm.py`
- Service Discovery: `http/app/services/completions/__init__.py`
- OpenAI Implementation: `http/app/services/completions/OpenAiService.py`
- Google Implementation: `http/app/services/completions/GoogleAiService.py`
- API Router: `http/app/routers/openai.py`
