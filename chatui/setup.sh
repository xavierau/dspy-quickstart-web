#!/bin/bash
set -e

echo "==================================="
echo "ChatUI Setup (using pnpm)"
echo "==================================="
echo ""

# Check if pnpm is installed
if ! command -v pnpm &> /dev/null; then
    echo "pnpm not found. Installing pnpm..."
    npm install -g pnpm
    echo ""
fi

# Clone ChatUI if not exists
if [ ! -d "chatui-src" ]; then
    echo "Cloning HuggingFace ChatUI repository..."
    git clone https://github.com/huggingface/chat-ui.git chatui-src
    echo ""
else
    echo "ChatUI repository already exists, skipping clone..."
    echo ""
fi

cd chatui-src

# Install dependencies
echo "Installing dependencies with pnpm..."
pnpm install
echo ""

# Copy config
echo "Copying configuration..."
cp ../.env.local .env.local
echo ""

echo "==================================="
echo "ChatUI Setup Complete!"
echo "==================================="
echo ""
echo "To start ChatUI:"
echo "  cd chatui/chatui-src"
echo "  pnpm run dev"
echo ""
echo "Then open http://localhost:5173 in your browser"
echo ""
echo "Make sure the FastAPI server is running:"
echo "  cd http && python run.py"
