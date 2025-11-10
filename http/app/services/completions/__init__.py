"""
Completions module with service discovery.

This module provides functionality to discover and load all available
completion services dynamically.
"""

import importlib
import inspect
import pkgutil
from pathlib import Path
from typing import Type

from .interface import ICompletionService, ModelInfo

__all__ = ["ICompletionService", "ModelInfo", "discover_services", "get_all_models"]


def discover_services() -> dict[str, Type[ICompletionService]]:
    """
    Discover all completion service classes in the completions directory.

    Scans all Python modules in this package and finds classes that:
    1. Are subclasses of ICompletionService
    2. Are not the abstract base class itself
    3. Are defined in this package (not imported)

    Returns:
        Dictionary mapping service names to service classes
        Example: {"OpenAiService": OpenAiService, "GoogleAiService": GoogleAiService}
    """
    services: dict[str, Type[ICompletionService]] = {}
    package_dir = Path(__file__).parent

    # Iterate through all modules in this package
    for _, module_name, _ in pkgutil.iter_modules([str(package_dir)]):
        # Skip interface and __init__ modules
        if module_name in ("interface", "__init__"):
            continue

        try:
            # Import the module
            module = importlib.import_module(f".{module_name}", package=__package__)

            # Find all classes in the module
            for name, obj in inspect.getmembers(module, inspect.isclass):
                # Check if it's a valid service class
                if (
                    issubclass(obj, ICompletionService)
                    and obj is not ICompletionService
                    and obj.__module__ == module.__name__
                ):
                    services[name] = obj

        except Exception as e:
            # Log but don't fail on import errors
            print(f"Warning: Could not load service from {module_name}: {e}")
            continue

    return services


def get_all_models(
    openai_api_key: str | None = None, google_api_key: str | None = None
) -> list[dict[str, str]]:
    """
    Get all available models from all discovered services.

    This function:
    1. Discovers all service classes
    2. Instantiates them (if API keys are provided)
    3. Collects model information from each service

    Args:
        openai_api_key: Optional OpenAI API key for OpenAI service
        google_api_key: Optional Google API key for Google service

    Returns:
        List of model dictionaries in OpenAI-compatible format
        Example: [{"id": "gpt-4", "object": "model", "owned_by": "openai"}, ...]
    """
    models: list[dict[str, str]] = []
    services = discover_services()

    for service_name, service_class in services.items():
        try:
            # Try to instantiate the service
            service_instance = None

            # Check if service needs an API key
            sig = inspect.signature(service_class.__init__)
            params = list(sig.parameters.keys())

            if "api_key" in params:
                # Determine which API key to use based on service name
                api_key = None
                if "openai" in service_name.lower():
                    api_key = openai_api_key
                elif "google" in service_name.lower() or "gemini" in service_name.lower():
                    api_key = google_api_key

                if api_key:
                    service_instance = service_class(api_key=api_key)
            else:
                # Service doesn't need API key
                service_instance = service_class()

            # Get models from the service
            if service_instance:
                service_models = service_instance.list_available_models()
                models.extend([model.to_dict() for model in service_models])

        except Exception as e:
            # Log but don't fail if a service can't be instantiated
            print(f"Warning: Could not get models from {service_name}: {e}")
            continue

    return models


def get_service_info() -> list[dict[str, str]]:
    """
    Get information about all discovered services.

    Returns:
        List of dictionaries with service information
        Example: [{"name": "OpenAiService", "module": "OpenAiService"}, ...]
    """
    services = discover_services()
    return [
        {"name": name, "module": cls.__module__, "class": cls.__name__}
        for name, cls in services.items()
    ]
