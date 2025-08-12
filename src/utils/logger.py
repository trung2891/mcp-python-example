import logging
import sys
from enum import Enum


class LogStatus(Enum):
    """Enum for MCP request logging status."""

    START = "start"
    SUCCESS = "success"
    FAILED = "failed"


# Configure logging
logger = logging.getLogger("example-mcp")
logger.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# Console handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)
