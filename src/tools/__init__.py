from mcp.server.fastmcp import FastMCP

# Create a single MCP instance for all tools
mcp = FastMCP("exchange-mcp")

# Import all tools to ensure they are registered
from .example import (
    example_tool,
)
