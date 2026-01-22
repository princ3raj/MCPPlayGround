"""
Lesson 1: Your First MCP Server
================================

This is the simplest possible MCP server. It demonstrates:
1. How to create a FastMCP server
2. How to define a tool using the @mcp.tool() decorator
3. How to run the server

Run this server with:
    python server.py

Then test it with MCP Inspector:
    npx @modelcontextprotocol/inspector
    
Connect to: http://localhost:8000/mcp
"""

from mcp.server.fastmcp import FastMCP

# ============================================================
# Step 1: Create an MCP Server
# ============================================================
# FastMCP is a high-level wrapper that handles all the protocol
# details for you. You just give it a name.

mcp = FastMCP("Greeter")

# ============================================================
# Step 2: Define a Tool
# ============================================================
# Tools are functions that AI can call. They're decorated with
# @mcp.tool() and should have:
# - Type hints for parameters and return values
# - A docstring (this becomes the tool's description for the AI)

@mcp.tool()
def greet(name: str) -> str:
    """
    Greet someone by name.
    
    Args:
        name: The name of the person to greet
        
    Returns:
        A friendly greeting message
    """
    return f"Hello, {name}! Welcome to MCP!"


@mcp.tool()
def greet_formal(name: str, title: str = "Mr.") -> str:
    """
    Greet someone formally with a title.
    
    Args:
        name: The name of the person to greet
        title: The person's title (default: "Mr.")
        
    Returns:
        A formal greeting message
    """
    return f"Good day, {title} {name}. It's a pleasure to meet you."


# ============================================================
# Step 3: Run the Server
# ============================================================
# The server can run in different transport modes:
# - "streamable-http": HTTP server (good for testing with Inspector)
# - "stdio": Standard input/output (good for local integrations)

if __name__ == "__main__":
    import sys
    
    # Check if a transport is explicitly requested (e.g. by a client)
    if len(sys.argv) > 1 and "--transport" in sys.argv:
        # Run using the command line arguments
        mcp.run()
    else:
        # Default behavior: Run as HTTP server for easy user testing
        # We print to stderr so we don't pollute stdout (just in case)
        print("🚀 Starting Greeter MCP Server...", file=sys.stderr)
        print("📍 Connect to: http://127.0.0.1:8000/mcp", file=sys.stderr)
        print("🔍 Test with: npx @modelcontextprotocol/inspector", file=sys.stderr)
        print("-" * 50, file=sys.stderr)
        
        mcp.run(transport="streamable-http")
