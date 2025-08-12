from mcp.server.fastmcp import FastMCP

# Create a single MCP instance for all tools
mcp = FastMCP("exchange-mcp")

# Import all tools to ensure they are registered
from .tools import (
    example_tool,
)
