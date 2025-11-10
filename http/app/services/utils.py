"""Utility functions for service management and strategy pattern implementation."""

import importlib
import inspect
from typing import Any

from .completions.interface import ICompletionService


class ServiceRegistry:
    """Registry for managing and caching service instances."""

    def __init__(self) -> None:
        """Initialize the service registry with empty cache."""
        self._service_cache: dict[str, ICompletionService] = {}

    def get_service(
        self, service_name: str, api_key: str | None = None
    ) -> ICompletionService:
        """
        Get or create a service instance using strategy pattern.

        Dynamically imports service classes from the completions module
        and validates they implement ICompletionService interface.

        Args:
            service_name: Name of the service (e.g., "cs_agent", "openai", "google")
            api_key: Optional API key for service initialization

        Returns:
            Service instance implementing ICompletionService

        Raises:
            ImportError: If service module cannot be imported
            TypeError: If service class doesn't implement ICompletionService
            ValueError: If service class cannot be instantiated
        """
        # Check cache first
        cache_key = f"{service_name}:{api_key or 'no_key'}"
        if cache_key in self._service_cache:
            return self._service_cache[cache_key]

        # Dynamically import and instantiate service
        service = self._create_service(service_name, api_key)

        # Cache the service instance
        self._service_cache[cache_key] = service

        return service

    def _create_service(
        self, service_name: str, api_key: str | None
    ) -> ICompletionService:
        """
        Dynamically import and create service instance.

        Args:
            service_name: Name of the service
            api_key: Optional API key for initialization

        Returns:
            Service instance

        Raises:
            ImportError: If module or class cannot be found
            TypeError: If class doesn't implement ICompletionService
            ValueError: If instantiation fails
        """
        # Convert service name to class name convention
        # e.g., "cs_agent" -> "CsAgentService"
        class_name = self._to_class_name(service_name)

        try:
            # Try to import from completions module
            module_path = f".completions.{class_name}"
            module = importlib.import_module(module_path, package="app.services")
        except ImportError:
            raise ImportError(
                f"Could not import service module: {module_path}. "
                f"Ensure {class_name}.py exists in completions directory."
            )

        # Get the service class from module
        if not hasattr(module, class_name):
            raise ImportError(
                f"Module {module_path} does not contain class {class_name}"
            )

        service_class = getattr(module, class_name)

        # Validate that class implements ICompletionService
        if not issubclass(service_class, ICompletionService):
            raise TypeError(
                f"{class_name} does not implement ICompletionService interface"
            )

        # Instantiate the service
        try:
            # Check if constructor requires api_key
            sig = inspect.signature(service_class.__init__)
            params = list(sig.parameters.keys())

            if "api_key" in params:
                if api_key is None:
                    raise ValueError(
                        f"{class_name} requires api_key but none provided"
                    )
                return service_class(api_key=api_key)
            else:
                return service_class()
        except Exception as e:
            raise ValueError(f"Failed to instantiate {class_name}: {str(e)}")

    def _to_class_name(self, service_name: str) -> str:
        """
        Convert service name to class name convention.

        Examples:
            "cs_agent" -> "CsAgentService"
            "openai" -> "OpenaiService"
            "google_ai" -> "GoogleAiService"

        Args:
            service_name: Service name in snake_case

        Returns:
            Class name in PascalCase with "Service" suffix
        """
        # Split by underscore and capitalize each part
        parts = service_name.split("_")
        pascal_case = "".join(word.capitalize() for word in parts)

        # Add "Service" suffix if not present
        if not pascal_case.endswith("Service"):
            pascal_case += "Service"

        return pascal_case

    def clear_cache(self) -> None:
        """Clear all cached service instances."""
        self._service_cache.clear()

    def is_cached(self, service_name: str, api_key: str | None = None) -> bool:
        """
        Check if a service is cached.

        Args:
            service_name: Name of the service
            api_key: Optional API key

        Returns:
            True if service is cached, False otherwise
        """
        cache_key = f"{service_name}:{api_key or 'no_key'}"
        return cache_key in self._service_cache


# Global service registry instance
_global_registry = ServiceRegistry()


def get_completion_service(
    service_name: str, api_key: str | None = None
) -> ICompletionService:
    """
    Get a completion service instance using strategy pattern.

    This is a convenience function that uses the global service registry.

    Args:
        service_name: Name of the service (e.g., "cs_agent", "openai")
        api_key: Optional API key for service initialization

    Returns:
        Service instance implementing ICompletionService

    Raises:
        ImportError: If service cannot be imported
        TypeError: If service doesn't implement ICompletionService
        ValueError: If service cannot be instantiated

    Example:
        >>> service = get_completion_service("cs_agent", api_key="sk-...")
        >>> result = await service.generate_completion(messages, model="gpt-4")
    """
    return _global_registry.get_service(service_name, api_key)


def clear_service_cache() -> None:
    """Clear the global service cache."""
    _global_registry.clear_cache()