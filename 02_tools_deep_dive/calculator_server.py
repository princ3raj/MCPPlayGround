"""
Lesson 2: Calculator Server - Multiple Tools
=============================================

This server demonstrates:
1. Multiple tools in one server
2. Different parameter types (int, float)
3. Error handling in tools
4. Returning structured data

Run with:
    python calculator_server.py

Test with MCP Inspector:
    npx @modelcontextprotocol/inspector
    Connect to: http://localhost:8000/mcp
"""

from mcp.server.fastmcp import FastMCP

# Create the server
mcp = FastMCP("Calculator")


# ============================================================
# Basic Arithmetic Tools
# ============================================================

@mcp.tool()
def add(a: float, b: float) -> float:
    """
    Add two numbers together.
    
    Args:
        a: First number
        b: Second number
        
    Returns:
        The sum of a and b
    """
    return a + b


@mcp.tool()
def subtract(a: float, b: float) -> float:
    """
    Subtract the second number from the first.
    
    Args:
        a: Number to subtract from
        b: Number to subtract
        
    Returns:
        The difference (a - b)
    """
    return a - b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """
    Multiply two numbers.
    
    Args:
        a: First number
        b: Second number
        
    Returns:
        The product of a and b
    """
    return a * b


@mcp.tool()
def divide(a: float, b: float) -> dict:
    """
    Divide the first number by the second.
    
    Args:
        a: Dividend (number to be divided)
        b: Divisor (number to divide by)
        
    Returns:
        A dictionary with the result or an error message
    """
    # Error handling - return structured error
    if b == 0:
        return {
            "success": False,
            "error": "Division by zero is not allowed",
            "result": None
        }
    
    return {
        "success": True,
        "error": None,
        "result": a / b
    }


# ============================================================
# Advanced Math Tools
# ============================================================

@mcp.tool()
def power(base: float, exponent: float) -> float:
    """
    Raise a number to a power.
    
    Args:
        base: The base number
        exponent: The exponent (power)
        
    Returns:
        base raised to the power of exponent
    """
    return base ** exponent


@mcp.tool()
def percentage(value: float, percent: float) -> dict:
    """
    Calculate a percentage of a value.
    
    Args:
        value: The base value
        percent: The percentage to calculate (e.g., 15 for 15%)
        
    Returns:
        Dictionary with the calculated amount and explanation
    """
    result = value * (percent / 100)
    return {
        "original_value": value,
        "percentage": percent,
        "result": result,
        "explanation": f"{percent}% of {value} is {result}"
    }


@mcp.tool()
def calculate_expression(expression: str) -> dict:
    """
    Evaluate a simple mathematical expression.
    
    CAUTION: This uses eval() for demonstration purposes only.
    In production, use a proper expression parser!
    
    Args:
        expression: A mathematical expression (e.g., "2 + 3 * 4")
        
    Returns:
        Dictionary with the expression and result
    """
    # Only allow safe characters for basic math
    allowed_chars = set("0123456789+-*/.() ")
    if not all(c in allowed_chars for c in expression):
        return {
            "success": False,
            "error": "Expression contains invalid characters. Only numbers and +-*/.() are allowed.",
            "expression": expression,
            "result": None
        }
    
    try:
        # WARNING: eval() is dangerous! This is just for demo purposes.
        # In production, use: ast.literal_eval() or a math parser library
        result = eval(expression)
        return {
            "success": True,
            "expression": expression,
            "result": result,
            "error": None
        }
    except Exception as e:
        return {
            "success": False,
            "expression": expression,
            "result": None,
            "error": str(e)
        }


# ============================================================
# Run the Server
# ============================================================

if __name__ == "__main__":
    print("🧮 Starting Calculator MCP Server...")
    print("📍 Connect to: http://localhost:8000/mcp")
    print("🔍 Test with: npx @modelcontextprotocol/inspector")
    print("-" * 50)
    print("Available tools: add, subtract, multiply, divide, power, percentage, calculate_expression")
    print("-" * 50)
    
    mcp.run(transport="streamable-http")
