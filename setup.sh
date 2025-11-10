#!/bin/bash
set -e

echo "==================================="
echo "Python Skeleton Project Setup"
echo "==================================="
echo ""

# Check if UV is installed
if ! command -v uv &> /dev/null; then
    echo "UV not found. Installing UV..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "Please restart your shell and run this script again."
    exit 1
fi

echo "1. Creating virtual environment..."
uv venv

echo ""
echo "2. Installing dependencies..."
source .venv/bin/activate
uv pip install -e .

echo ""
echo "3. Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file from template"
    echo "⚠️  IMPORTANT: Edit .env and add your API keys!"
else
    echo ".env file already exists, skipping..."
fi

echo ""
echo "==================================="
echo "Setup Complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source .venv/bin/activate"
echo ""
echo "2. Edit .env and add your API keys"
echo ""
echo "3. Run the FastAPI server:"
echo "   make run-http"
echo "   or: cd http && python run.py"
echo ""
echo "4. Run the console app:"
echo "   make run-console"
echo "   or: cd console && python run.py chat"
echo ""
echo "5. Run tests:"
echo "   make test"
echo ""
echo "For more commands: make help"
