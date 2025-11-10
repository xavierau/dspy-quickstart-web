.PHONY: help install install-dev run-http run-console test lint format clean

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install:  ## Install production dependencies
	uv pip install -e .

install-dev:  ## Install development dependencies
	uv pip install -e ".[dev]"

run-http:  ## Run the FastAPI server
	cd http && python run.py

run-console:  ## Run the console application
	cd console && python run.py

test:  ## Run tests
	pytest

test-cov:  ## Run tests with coverage
	pytest --cov=http/app --cov=console/app --cov-report=html --cov-report=term

lint:  ## Run linting checks
	ruff check .
	mypy http/ console/

format:  ## Format code
	ruff format .
	ruff check --fix .

clean:  ## Clean generated files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type f -name ".coverage" -delete

setup:  ## Initial project setup
	cp .env.example .env
	@echo "Edit .env file with your API keys"
