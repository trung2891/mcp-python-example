# MCP Python Example - Adding New Tools

This guide explains how to add new tools to the MCP (Model Context Protocol) Python example project.

## Project Structure

```
mcp-python-example/
├── requirements.txt
├── src/
│   ├── client/
│   │   └── mcp_client.py
│   ├── main.py
│   ├── tools/
│   │   ├── __init__.py
│   │   └── tools.py          # Add your tools here
│   └── utils/
│       └── logger.py
└── README.md
```

## How to Add a New Tool

### Step 1: Understand the Tool Structure

Every tool in this project follows a specific pattern with:

- **Decorators**: `@mcp.tool()` and `@optional_tracer_tool()`
- **Logging**: Standardized request logging with `log_mcp_request()`
- **Error Handling**: Try-catch blocks with proper error logging
- **Type Hints**: Clear parameter and return type annotations

### Step 2: Add Your Tool to `src/tools/tools.py`

Here's the template for adding a new tool:

```python
@mcp.tool()
@optional_tracer_tool(name="MCP.your_tool_name")
async def your_tool_name(param1: str, param2: int) -> str:
    """
    Brief description of what your tool does.

    Args:
        param1 (str): Description of first parameter
        param2 (int): Description of second parameter

    Returns:
        str: Description of what the tool returns
    """
    params = {"param1": param1, "param2": param2}
    request_id = None

    try:
        # Log the start of the request
        request_id = log_mcp_request("your_tool_name", LogStatus.START, params)

        # Your tool logic here
        result = f"Processed {param1} with value {param2}"

        # Log successful completion
        log_mcp_request("your_tool_name", LogStatus.SUCCESS, request_id=request_id)

        return result

    except Exception as e:
        # Log any errors
        log_mcp_request("your_tool_name", LogStatus.FAILED, params, e, request_id)
        raise
```

### Step 3: Example Tool Breakdown

Let's examine the existing `example_tool` to understand each component:

```python
@mcp.tool()  # MCP decorator to register the tool
@optional_tracer_tool(name="MCP.example_tool")  # Optional tracing decorator
async def example_tool(name: str, age: int) -> str:
    """
    This is an example tool.

    Args:
        name (str): Your name.
        age (int): Your age.

    Returns:
        str: Return a string containing your name and age.
    """
    # Step 1: Prepare parameters for logging
    params = {"name": name, "age": age}

    try:
        # Step 2: Log the start of the request
        request_id = log_mcp_request("example_tool", LogStatus.START, params)

        # Step 3: Your tool's main logic
        formatted_results = f"Hello, {name}! You are {age} years old."

        # Step 4: Log successful completion
        log_mcp_request("example_tool", LogStatus.SUCCESS, request_id=request_id)

        # Step 5: Return the result
        return formatted_results

    except Exception as e:
        # Step 6: Log any errors that occur
        log_mcp_request("example_tool", LogStatus.FAILED, params, e, request_id)
        raise
```

### Step 4: Key Components Explained

#### 1. Decorators

- `@mcp.tool()`: Registers your function as an MCP tool
- `@optional_tracer_tool(name="MCP.your_tool_name")`: Adds optional tracing (useful for debugging)

#### 2. Function Signature

- Use `async def` for asynchronous tools
- Include type hints for all parameters and return values
- Use descriptive parameter names

#### 3. Docstring

- Provide clear description of what the tool does
- Document all parameters with types and descriptions
- Document the return value

#### 4. Logging Pattern

```python
# At the start
request_id = log_mcp_request("tool_name", LogStatus.START, params)

# On success
log_mcp_request("tool_name", LogStatus.SUCCESS, request_id=request_id)

# On error
log_mcp_request("tool_name", LogStatus.FAILED, params, error, request_id)
```

#### 5. Error Handling

- Always wrap your tool logic in a try-catch block
- Log errors with `LogStatus.FAILED`
- Re-raise the exception after logging

### Step 5: Testing Your Tool

1. **Run the MCP server**:

   ```bash
   python src/main.py
   ```

2. **Test with the MCP client**:

   ```bash
   python src/client/mcp_client.py
   ```

3. **Check logs** for your tool's execution

### Step 6: Best Practices

1. **Naming Convention**:

   - Use snake_case for function names
   - Use descriptive names that indicate the tool's purpose
   - Keep names consistent with existing tools

2. **Parameter Design**:

   - Use appropriate data types (str, int, float, bool, etc.)
   - Provide default values when appropriate
   - Validate input parameters if needed

3. **Return Values**:

   - Return meaningful data
   - Use consistent return types
   - Consider returning structured data (dict, list) for complex results

4. **Error Handling**:

   - Handle specific exceptions when possible
   - Provide meaningful error messages
   - Don't suppress important errors

5. **Documentation**:
   - Write clear docstrings
   - Include examples if helpful
   - Document any side effects

### Example: Adding a Calculator Tool

Here's a complete example of adding a calculator tool:

```python
@mcp.tool()
@optional_tracer_tool(name="MCP.calculator")
async def calculator(operation: str, a: float, b: float) -> str:
    """
    Perform basic arithmetic operations.

    Args:
        operation (str): The operation to perform ('add', 'subtract', 'multiply', 'divide')
        a (float): First number
        b (float): Second number

    Returns:
        str: Result of the calculation
    """
    params = {"operation": operation, "a": a, "b": b}
    request_id = None

    try:
        request_id = log_mcp_request("calculator", LogStatus.START, params)

        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                raise ValueError("Cannot divide by zero")
            result = a / b
        else:
            raise ValueError(f"Unknown operation: {operation}")

        formatted_result = f"{a} {operation} {b} = {result}"
        log_mcp_request("calculator", LogStatus.SUCCESS, request_id=request_id)

        return formatted_result

    except Exception as e:
        log_mcp_request("calculator", LogStatus.FAILED, params, e, request_id)
        raise
```

### Troubleshooting

1. **Tool not appearing**: Make sure you've added the `@mcp.tool()` decorator
2. **Import errors**: Check that all required imports are present
3. **Logging issues**: Verify that the `log_mcp_request` function is called correctly
4. **Type errors**: Ensure all parameters have proper type hints

### Next Steps

After adding your tool:

1. Test it thoroughly
2. Update this README if you discover new patterns
3. Consider adding unit tests
4. Document any new dependencies in `requirements.txt`

For more information about MCP, visit the [Model Context Protocol documentation](https://modelcontextprotocol.io/).
