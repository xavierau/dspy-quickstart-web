"""Console application services."""

import os

import httpx


class ChatService:
    """Service for interacting with the FastAPI chat backend."""

    def __init__(self) -> None:
        """Initialize the chat service."""
        self.base_url = os.getenv("API_BASE_URL", "http://localhost:8000/v1")
        self.model = os.getenv("MODEL", "gpt-4o-mini")
        self.messages: list[dict[str, str]] = []

    async def send_message(self, message: str) -> str:
        """
        Send a message to the chat API and return the response.

        Args:
            message: User message to send

        Returns:
            Assistant response text
        """
        self.messages.append({"role": "user", "content": message})

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                json={
                    "model": self.model,
                    "messages": self.messages,
                    "temperature": 0.7,
                },
            )
            response.raise_for_status()

            data = response.json()
            assistant_message = data["choices"][0]["message"]["content"]

            self.messages.append({"role": "assistant", "content": assistant_message})

            return assistant_message

    async def test_connection(self) -> dict[str, str] | None:
        """
        Test connection to the FastAPI backend.

        Returns:
            Server info if successful, None otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(self.base_url.replace("/v1", "/"))
                response.raise_for_status()
                return response.json()
        except Exception:
            return None

    def reset_conversation(self) -> None:
        """Reset the conversation history."""
        self.messages = []
