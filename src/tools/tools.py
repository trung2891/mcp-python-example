from typing import Any, Dict
import logging
import uuid
import json
from datetime import datetime
import traceback
from . import mcp
from utils.logger import LogStatus
from opentelemetry import trace

# Setup logger
logger = logging.getLogger(__name__)

# Setup tracer with try-except to make it optional
trace_provider = trace.get_tracer_provider()
tracer = trace_provider.get_tracer(__name__)


def optional_tracer_tool(name):
    try:
        return tracer.tool(name=name)
    except Exception as e:
        print("Error setting up tracer", e)
        return lambda func: func


def log_mcp_request(
    tool_name: str,
    status: LogStatus,
    params: Dict[str, Any] = None,
    error: Exception = None,
    request_id: str = None,
) -> str:
    """
    Helper function to standardize logging for MCP tool requests.

    Args:
        tool_name (str): Name of the MCP tool being called
        status (LogStatus): Status of the request
        params (Dict[str, Any], optional): Parameters passed to the tool
        error (Exception, optional): Exception object if the request failed
        request_id (str, optional): UUID for the request. If None, a new UUID will be generated for START status

    Returns:
        str: The request_id for the current request
    """
    if status == LogStatus.START:
        request_id = str(uuid.uuid4())

    log_data = {
        "request_id": request_id,
        "state": status.value,
        "timestamp": datetime.utcnow().isoformat(),
        "tool_name": tool_name,
    }

    if error:
        log_data["error"] = {
            "message": str(error),
            "type": error.__class__.__name__,
            "traceback": traceback.format_exc(),
        }

    if params:
        log_data["params"] = params

    log_message = json.dumps(log_data)

    if status == LogStatus.START:
        logger.info(log_message)
    elif status == LogStatus.SUCCESS:
        logger.info(log_message)
    elif status == LogStatus.FAILED:
        logger.error(log_message)

    return request_id


@mcp.tool()
@optional_tracer_tool(name="MCP.example_tool")
async def example_tool(name: str, age: int) -> str:
    """
    This is an example tool.

    Args:
        name (str): Your name.
        age (int): Your age.

    Returns:
        str: Return a string containing your name and age.
    """
    params = {"name": name, "age": age}
    try:
        request_id = log_mcp_request("example_tool", LogStatus.START, params)

        formatted_results = f"Hello, {name}! You are {age} years old."
        log_mcp_request("example_tool", LogStatus.SUCCESS, request_id=request_id)
        return formatted_results
    except Exception as e:
        log_mcp_request("example_tool", LogStatus.FAILED, params, e, request_id)
        raise
