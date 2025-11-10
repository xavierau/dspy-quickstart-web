# Python Project Skeleton

A comprehensive Python project template featuring FastAPI web server, HuggingFace ChatUI, and console application. Designed for rapid prototyping of AI-powered applications with OpenAI-compatible API endpoints.

## Features

- **FastAPI HTTP Server** (`/http`): Production-ready web API with OpenAI-compatible endpoints
- **Official OpenAI Types**: Uses `openai.types.*` for maximum compatibility and zero conversion overhead
- **HuggingFace ChatUI** (`/chatui`): Modern web chat interface with pnpm
- **Console Application** (`/console`): CLI for testing and automation
- **Multi-Provider LLM Support**: OpenAI, Google Gemini, DSPy
- **Package Management**: UV for fast, reliable dependency management
- **Type Safety**: Full Pydantic integration for data validation
- **Environment Configuration**: python-dotenv for secure credential management

## Project Structure

```
skeleton/
├── http/                      # FastAPI web application
│   ├── app/
│   │   ├── routers/          # API endpoints
│   │   │   └── openai.py     # OpenAI-compatible chat completions
│   │   ├── models/           # Pydantic data models
│   │   │   └── openai.py     # OpenAI API schemas
│   │   ├── services/         # Business logic
│   │   │   └── llm.py        # Multi-provider LLM service
│   │   ├── config.py         # Application settings
│   │   └── main.py           # FastAPI app initialization
│   └── run.py                # Server entry point
├── chatui/                   # HuggingFace ChatUI configuration
│   ├── .env.local            # ChatUI settings
│   └── README.md             # ChatUI setup guide
├── console/                  # Console application
│   ├── app/
│   │   ├── cli.py            # Typer CLI interface
│   │   └── services.py       # API client services
│   └── run.py                # Console entry point
├── tests/                    # Test suite
├── pyproject.toml            # Project configuration and dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Quick Start

### 1. Install Dependencies

Using UV (recommended):

```bash
# Install UV if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your API keys
# Required: At least one LLM provider API key (OpenAI, Google, etc.)
```

### 3. Run the FastAPI Server

```bash
cd http
python run.py
```

The server will start at `http://localhost:8000`. Visit:
- `http://localhost:8000/docs` for interactive API documentation
- `http://localhost:8000/v1/models` to list available models

### 4. Run the Console Application

```bash
cd console
python run.py chat
```

Available commands:
- `chat`: Start interactive chat session
- `test-connection`: Verify FastAPI backend connectivity
- `version`: Display application version

### 5. Set Up ChatUI (Optional)

Quick setup with automated script:

```bash
cd chatui
./setup.sh
```

Or see [chatui/README.md](chatui/README.md) for detailed manual setup instructions.

**Prerequisites**: pnpm package manager
```bash
# Install pnpm
npm install -g pnpm
# or with Homebrew
brew install pnpm
```

## API Endpoints

### OpenAI-Compatible API

All endpoints follow the OpenAI API specification, making them compatible with OpenAI SDKs and tools.

#### POST `/v1/chat/completions`

Create a chat completion:

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role": "user", "content": "Hello!"}
    ],
    "temperature": 0.7
  }'
```

Streaming support:

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {"role": "user", "content": "Tell me a story"}
    ],
    "stream": true
  }'
```

#### GET `/v1/models`

List available models:

```bash
curl http://localhost:8000/v1/models
```

## Configuration

### Environment Variables

Key configuration options in `.env`:

```bash
# Application
APP_NAME=Skeleton API
DEBUG=false

# Server
HOST=0.0.0.0
PORT=8000

# LLM Providers
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

GOOGLE_API_KEY=...
GOOGLE_MODEL=gemini-1.5-flash

MEM0_API_KEY=...
DSPY_MODEL=gpt-4o-mini
```

### Pydantic Settings

Configuration is managed via `http/app/config.py` using pydantic-settings:

```python
from app.config import settings

# Access configuration
print(settings.openai_model)
print(settings.port)
```

## OpenAI Type Compatibility

This skeleton uses **official OpenAI Python SDK types** for maximum compatibility:

```python
from openai.types.chat import (
    ChatCompletion,
    ChatCompletionChunk,
    ChatCompletionMessageParam,
)

# Direct compatibility with OpenAI SDK
@router.post("/chat/completions")
async def create_chat_completion(...) -> ChatCompletion:
    return ChatCompletion(...)  # Official OpenAI type
```

**Benefits:**
- ✅ 100% OpenAI API compatibility
- ✅ Works with LangChain, OpenAI SDK, and all OpenAI-compatible tools
- ✅ No manual type conversions needed
- ✅ Automatic updates with OpenAI SDK releases

See [docs/OPENAI_TYPES.md](docs/OPENAI_TYPES.md) for detailed documentation.

## Development

### Install Development Dependencies

```bash
uv pip install -e ".[dev]"
```

### Run Tests

```bash
pytest
pytest --cov=http/app  # With coverage
```

### Code Quality

```bash
# Format and lint
ruff check .
ruff format .

# Type checking
mypy http/ console/
```

## Key Libraries

- **FastAPI**: High-performance async web framework
- **Pydantic**: Data validation and settings management
- **OpenAI**: Official OpenAI Python client
- **Google Generative AI**: Google's LLM SDK
- **Mem0AI**: Memory layer for AI applications
- **DSPy**: Declarative self-improving language programs
- **Typer**: Modern CLI framework with type hints
- **Rich**: Beautiful terminal output
- **HTTPX**: Async HTTP client
- **python-dotenv**: Environment variable management

## Architecture

### Clean Architecture Principles

This skeleton follows SOLID principles and clean architecture:

- **Single Responsibility**: Each module has one clear purpose
- **Dependency Injection**: Services are loosely coupled
- **Interface Segregation**: Clear separation between routers, services, and models
- **Separation of Concerns**: HTTP, business logic, and data models are distinct

### Multi-Provider LLM Service

The `LLMService` class (`http/app/services/llm.py`) provides a unified interface for multiple LLM providers:

```python
from app.services.llm import LLMService

llm = LLMService()

# Automatically routes to the correct provider based on model name
response = await llm.generate_completion(
    messages=[{"role": "user", "content": "Hello"}],
    model="gpt-4o-mini",  # or "gemini-1.5-flash"
)
```

## Use Cases

This skeleton is ideal for:

- **AI Prototypes**: Quick experimentation with different LLM providers
- **Chat Applications**: Pre-configured ChatUI integration
- **API Development**: OpenAI-compatible endpoints for tool integration
- **CLI Tools**: Console app for automation and testing
- **Multi-Model Systems**: Easy switching between OpenAI, Google, DSPy

## Extending the Skeleton

### Add a Custom LLM Provider (ICompletionService)

The skeleton uses a clean interface-based architecture for LLM providers. You can easily add support for any LLM provider by implementing the `ICompletionService` interface.

#### 1. Create Your Service Class

Create a new file in `http/app/services/completions/`. This example shows how to integrate a **DSPy module** as a completion service:

```python
# http/app/services/completions/DSpyService.py
from typing import AsyncGenerator
import dspy
from openai.types.chat import ChatCompletionMessageParam
from .interface import ICompletionService, ModelInfo


class DSpyAgentModule(dspy.Module):
    """Custom DSPy module for chat completions."""

    def __init__(self):
        super().__init__()
        # Define your DSPy predictors
        self.chat = dspy.ChainOfThought("question -> answer")

    async def aforward(self, question: str, **kwargs):
        """
        Async forward pass for the DSPy module.

        Args:
            question: User's question
            **kwargs: Additional parameters

        Returns:
            DSPy Prediction with answer
        """
        return await self.chat.acall(question=question)


class DSpyService(ICompletionService):
    """Service integrating DSPy modules for LLM completions."""

    def __init__(self, api_key: str, model: str = "gpt-4o-mini") -> None:
        """
        Initialize DSPy service.

        Args:
            api_key: OpenAI API key (DSPy uses OpenAI under the hood)
            model: Model identifier for DSPy LM
        """
        # Configure DSPy with the language model
        self.lm = dspy.LM(f"openai/{model}", api_key=api_key)
        dspy.settings.configure(lm=self.lm)

        # Initialize your DSPy module
        self.agent = DSpyAgentModule()

        # Create streaming version
        self.streaming_agent = dspy.streamify(
            self.agent,
            stream_listeners=[
                dspy.streaming.StreamListener(signature_field_name="answer")
            ],
        )

    @property
    def provider_name(self) -> str:
        """Return provider identifier."""
        return "dspy"

    def list_available_models(self) -> list[ModelInfo]:
        """
        List available DSPy-powered models.

        Returns:
            List of ModelInfo objects
        """
        return [
            ModelInfo(
                model_id="dspy-agent-cot",
                provider=self.provider_name,
                description="DSPy Chain-of-Thought reasoning agent",
                capabilities=["chat", "completion", "streaming", "reasoning"],
            ),
        ]

    def _convert_messages_to_question(
        self, messages: list[ChatCompletionMessageParam]
    ) -> str:
        """
        Convert OpenAI message format to question string for DSPy.

        Args:
            messages: OpenAI-format chat messages

        Returns:
            Formatted question string
        """
        # Extract the last user message as the question
        # You can customize this to include conversation history
        for message in reversed(messages):
            if message.get("role") == "user":
                return str(message.get("content", ""))
        return ""

    async def generate_completion(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> str:
        """
        Generate completion using DSPy module.

        Args:
            messages: OpenAI-format chat messages
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text completion
        """
        question = self._convert_messages_to_question(messages)

        # Use DSPy's async call
        prediction = await self.agent.acall(question=question)

        return prediction.answer

    async def generate_completion_stream(
        self,
        messages: list[ChatCompletionMessageParam],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> AsyncGenerator[str, None]:
        """
        Stream completion using DSPy module.

        Args:
            messages: Chat messages
            model: Model identifier
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Yields:
            Text chunks as they are generated
        """
        question = self._convert_messages_to_question(messages)

        # Stream output from DSPy module
        output_stream = self.streaming_agent(question=question)

        async for chunk in output_stream:
            if isinstance(chunk, dspy.streaming.StreamResponse):
                # Yield token chunks
                yield chunk.chunk
            elif isinstance(chunk, dspy.Prediction):
                # Final prediction received - streaming complete
                pass
```

**Key Points:**
- Implements async methods using `acall()` and `aforward()`
- Uses `dspy.streamify()` with `StreamListener` for streaming support
- Converts OpenAI message format to DSPy's expected format
- Wraps DSPy modules to match the `ICompletionService` interface

#### 2. Register Your Service

Update `http/app/services/llm.py` to include your DSPy service:

```python
from .completions.DSpyService import DSpyService

class LLMService:
    def __init__(self):
        # ... existing providers ...

        # Add DSPy service
        if settings.openai_api_key:  # DSPy uses OpenAI under the hood
            self.dspy_service = DSpyService(
                api_key=settings.openai_api_key,
                model=settings.dspy_model or "gpt-4o-mini"
            )
            self.services["dspy"] = self.dspy_service
```

#### 3. Add Configuration

Add environment variables to `.env`:

```bash
# DSPy Configuration
DSPY_MODEL=gpt-4o-mini
```

Update `http/app/config.py`:

```python
class Settings(BaseSettings):
    # ... existing settings ...

    # DSPy configuration
    dspy_model: str = "gpt-4o-mini"
```

#### 4. Update Model Routing

In `http/app/services/llm.py`, add routing logic for DSPy models:

```python
def _get_service_for_model(self, model: str) -> ICompletionService:
    """Route model requests to the appropriate service."""
    if model.startswith("dspy-"):
        return self.dspy_service
    # ... existing routing logic ...
```

#### Reference Implementation

See these files for complete examples:
- Interface: `http/app/services/completions/interface.py:47`
- OpenAI Implementation: `http/app/services/completions/OpenAiService.py:11`
- Google Implementation: `http/app/services/completions/GoogleAiService.py`
- Service Integration: `http/app/services/llm.py`

### Add a New Router

1. Create `http/app/routers/your_router.py`
2. Define your endpoints
3. Register in `http/app/main.py`:

```python
from .routers import your_router

app.include_router(your_router.router)
```

### Add Console Commands

1. Edit `console/app/cli.py`
2. Add new Typer commands:

```python
@app.command()
def your_command():
    """Your command description."""
    # Implementation
```

## License

This is a template project. License as you see fit.

## Contributing

This is a skeleton template. Fork and customize for your needs.

## Support

For issues and questions:
- Check existing documentation
- Review example code in the skeleton
- Consult the library documentation for specific integrations

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [HuggingFace ChatUI](https://github.com/huggingface/chat-ui)
- [Pydantic](https://docs.pydantic.dev/)
- [UV](https://github.com/astral-sh/uv)
