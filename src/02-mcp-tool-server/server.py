from __future__ import annotations

from pathlib import Path
import sys
from typing import Literal

from mcp.server.fastmcp import FastMCP

sys.path.append(str(Path(__file__).resolve().parents[1]))
from shared.config import settings

mcp = FastMCP(name="agentic-course-mcp")


@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@mcp.tool()
def draft_agent_reply(
    topic: str,
    tone: Literal["neutral", "friendly", "formal"] = "neutral",
) -> str:
    """Generate a short mock reply draft for an agent response."""
    prefix = {
        "neutral": "Here is a practical plan:",
        "friendly": "Great idea, let's build it like this:",
        "formal": "Recommended implementation approach:",
    }[tone]
    return f"{prefix} {topic} -> define contracts, tool boundaries, and retries."


@mcp.resource("demo://architecture/principles")
def architecture_principles() -> str:
    """Expose a static resource with architecture guidance."""
    return (
        "1) Keep agents stateless where possible.\n"
        "2) Push long tasks to workers.\n"
        "3) Use idempotency keys for safe retries.\n"
        "4) Isolate tool interfaces behind MCP."
    )


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host=settings.mcp_host,
        port=settings.mcp_port,
        path=settings.mcp_path,
    )
