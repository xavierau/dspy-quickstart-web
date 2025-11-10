"""Console application CLI."""

import asyncio
from pathlib import Path

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

app = typer.Typer(help="Skeleton Console Application")
console = Console()

# Load environment variables
load_dotenv()


@app.command()
def chat() -> None:
    """
    Start an interactive chat session.

    This connects to the local FastAPI server for completions.
    """
    console.print(
        Panel.fit(
            "[bold blue]Skeleton Chat[/bold blue]\n"
            "Type your messages below. Use 'exit' or 'quit' to end the session.",
            border_style="blue",
        )
    )

    from .services import ChatService

    chat_service = ChatService()

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]You[/bold green]")

            if user_input.lower() in ["exit", "quit", "q"]:
                console.print("[yellow]Goodbye![/yellow]")
                break

            if not user_input.strip():
                continue

            # Get response from chat service
            console.print("\n[bold blue]Assistant[/bold blue]: ", end="")

            response = asyncio.run(chat_service.send_message(user_input))
            console.print(response)

        except KeyboardInterrupt:
            console.print("\n[yellow]Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")


@app.command()
def version() -> None:
    """Display the application version."""
    console.print("[bold blue]Skeleton Console Application[/bold blue]")
    console.print("Version: 0.1.0")


@app.command()
def test_connection() -> None:
    """Test connection to the FastAPI backend."""
    from .services import ChatService

    console.print("[yellow]Testing connection to FastAPI backend...[/yellow]")

    try:
        chat_service = ChatService()
        result = asyncio.run(chat_service.test_connection())

        if result:
            console.print("[bold green]✓[/bold green] Connection successful!")
            console.print(f"Backend: {result}")
        else:
            console.print("[bold red]✗[/bold red] Connection failed!")

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")


if __name__ == "__main__":
    app()
