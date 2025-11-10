# Quick Start Guide

## Prerequisites

- Python 3.13 or higher
- UV package manager (installed automatically by setup.sh)

## Installation

```bash
# Clone or copy this skeleton to your new project
cp -r skeleton my-new-project
cd my-new-project

# Run the automated setup script
./setup.sh

# Activate virtual environment
source .venv/bin/activate
```

## Configuration

Edit `.env` with your API keys:

```bash
# Required: At least one LLM provider
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...

# Optional
MEM0_API_KEY=...
```

## Running the Applications

### FastAPI Server

```bash
# Option 1: Using make
make run-http

# Option 2: Direct command
cd http && python run.py
```

Access at:
- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`
- OpenAPI spec: `http://localhost:8000/openapi.json`

### Console Application

```bash
# Option 1: Using make
make run-console

# Option 2: Direct command
cd console && python run.py chat
```

Available commands:
- `python run.py chat` - Interactive chat
- `python run.py test-connection` - Test backend
- `python run.py version` - Show version

### ChatUI (Optional)

```bash
cd chatui
./setup.sh

# After setup completes
cd chatui-src
pnpm run dev
```

Access at: `http://localhost:5173`

## Testing Your Setup

### 1. Test the API

```bash
# Check health
curl http://localhost:8000/health

# List models
curl http://localhost:8000/v1/models

# Test chat completion (OpenAI-compatible endpoint)
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'

# Test streaming
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "Hello!"}],
    "stream": true
  }'
```

**Note**: The API is fully OpenAI-compatible, meaning you can use it as a drop-in replacement with:
- OpenAI SDK
- LangChain
- Any tool expecting OpenAI API format

### 2. Run Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Open coverage report
open htmlcov/index.html
```

### 3. Code Quality

```bash
# Format code
make format

# Lint code
make lint
```

## Common Tasks

### Add a New API Endpoint

1. Create a new router in `http/app/routers/my_router.py`
2. Define your endpoints
3. Register in `http/app/main.py`:

```python
from .routers import my_router

app.include_router(my_router.router)
```

### Add Environment Variables

1. Add to `http/app/config.py`:

```python
class Settings(BaseSettings):
    my_new_setting: str = "default_value"
```

2. Add to `.env.example`:

```bash
MY_NEW_SETTING=your_value_here
```

3. Use in your code:

```python
from app.config import settings

value = settings.my_new_setting
```

### Add a New LLM Provider

1. Edit `http/app/services/llm.py`
2. Add provider-specific methods
3. Update the routing logic in `generate_completion()`
4. Use official OpenAI types from `openai.types.chat` for compatibility
5. See `docs/OPENAI_TYPES.md` for detailed guidance on working with types

### Add Console Commands

Edit `console/app/cli.py`:

```python
@app.command()
def my_command(name: str = "World"):
    """My new command."""
    console.print(f"Hello, {name}!")
```

Run with: `python run.py my-command --name "Alice"`

## Project Structure

```
skeleton/
├── http/              # FastAPI application
│   ├── app/
│   │   ├── routers/   # API endpoints
│   │   ├── models/    # Pydantic schemas
│   │   ├── services/  # Business logic
│   │   ├── config.py  # Settings
│   │   └── main.py    # App factory
│   └── run.py         # Entry point
├── console/           # CLI application
│   ├── app/
│   │   ├── cli.py     # Commands
│   │   └── services.py # API client
│   └── run.py         # Entry point
├── chatui/            # ChatUI config
├── tests/             # Test suite
└── pyproject.toml     # Dependencies
```

## Troubleshooting

### Import Errors

Make sure you installed in editable mode:
```bash
uv pip install -e ".[dev]"
```

### API Connection Errors

1. Check FastAPI is running: `curl http://localhost:8000/health`
2. Verify .env has correct API keys
3. Check console output for errors

### ChatUI Not Connecting

1. Verify FastAPI is running on port 8000
2. Check `chatui/.env.local` has correct baseURL
3. Restart both servers

### Tests Failing

```bash
# Clean and reinstall
make clean
uv pip install -e ".[dev]"

# Run tests with verbose output
pytest -vv
```

## Next Steps

1. **Customize the skeleton** for your project
2. **Add your business logic** in services
3. **Create your API endpoints** in routers
4. **Write tests** for your code
5. **Update documentation** as you go

## Resources

### External Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Typer Documentation](https://typer.tiangolo.com/)
- [UV Documentation](https://github.com/astral-sh/uv)
- [ChatUI Documentation](https://github.com/huggingface/chat-ui)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)

### Project Documentation
- `docs/OPENAI_TYPES.md` - Guide to using official OpenAI types
- `CHANGELOG.md` - Project version history and changes
- `README.md` - Comprehensive project overview

## Getting Help

- Check `make help` for available commands
- Review the main [README.md](README.md)
- See [docs/OPENAI_TYPES.md](docs/OPENAI_TYPES.md) for working with OpenAI types
- Check the [ChatUI README](chatui/README.md) for web interface setup
