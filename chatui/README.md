# ChatUI Setup

This directory contains the configuration for HuggingFace ChatUI, which provides a web interface for interacting with the FastAPI backend.

## Prerequisites

Install pnpm if you haven't already:
```bash
npm install -g pnpm
```

Or using Homebrew:
```bash
brew install pnpm
```

## Setup

1. Clone the HuggingFace ChatUI repository:
   ```bash
   git clone https://github.com/huggingface/chat-ui.git chatui-src
   cd chatui-src
   ```

2. Install dependencies with pnpm:
   ```bash
   pnpm install
   ```

3. Copy the configuration:
   ```bash
   cp ../.env.local .env.local
   ```

4. Start the FastAPI server (from the project root):
   ```bash
   cd ../../http
   python run.py
   ```

5. Start ChatUI:
   ```bash
   pnpm run dev
   ```

6. Open your browser to `http://localhost:5173`

## Configuration

The `.env.local` file in this directory configures ChatUI to connect to the local FastAPI server running on `http://localhost:8000/v1`.

You can customize:
- Model parameters (temperature, top_p, max_tokens)
- Model name and description
- Application name and description
- Authentication settings
- Database connection (MongoDB)

## Alternative: Docker Setup

If you prefer to use Docker for ChatUI:

```bash
docker run -p 5173:3000 \
  -v $(pwd)/.env.local:/app/.env.local \
  ghcr.io/huggingface/chat-ui:latest
```

## Quick Setup Script

Create a setup script for ChatUI:

```bash
#!/bin/bash
# chatui/setup.sh

# Check if pnpm is installed
if ! command -v pnpm &> /dev/null; then
    echo "pnpm not found. Installing pnpm..."
    npm install -g pnpm
fi

# Clone ChatUI if not exists
if [ ! -d "chatui-src" ]; then
    git clone https://github.com/huggingface/chat-ui.git chatui-src
fi

cd chatui-src

# Install dependencies
pnpm install

# Copy config
cp ../.env.local .env.local

echo "ChatUI setup complete!"
echo "Run 'pnpm run dev' to start the server"
```

## Learn More

- [ChatUI Documentation](https://github.com/huggingface/chat-ui)
- [ChatUI Configuration Guide](https://github.com/huggingface/chat-ui/blob/main/.env.template)
