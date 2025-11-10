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

### Add a New Router

1. Create `http/app/routers/your_router.py`
2. Define your endpoints
3. Register in `http/app/main.py`:

```python
from .routers import your_router

app.include_router(your_router.router)
```

### Add a New LLM Provider

1. Extend `http/app/services/llm.py`
2. Add provider-specific methods
3. Update model routing logic
4. Add configuration in `http/app/config.py`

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
