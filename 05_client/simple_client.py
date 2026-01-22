"""
Lesson 5: Simple MCP Client - Stdio Transport
==============================================

This client demonstrates:
1. Connecting to an MCP server using stdio transport
2. Listing tools, resources, and prompts
3. Calling tools and reading resources
4. Full client workflow

IMPORTANT: This client starts and connects to a server process.
It uses stdio transport (communication via stdin/stdout).

Run with:
    python simple_client.py

Prerequisites:
    - Make sure you have the MCP Python SDK installed
    - No server needs to be running - this client starts its own!
"""

import asyncio
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp import types


# ============================================================
# Server Path Configuration
# ============================================================

# Get the path to our basic server
CURRENT_DIR = Path(__file__).parent
PROJECT_ROOT = CURRENT_DIR.parent
BASIC_SERVER = PROJECT_ROOT / "01_basic_server" / "server.py"


async def run_client():
    """
    Main client function demonstrating all MCP client features.
    """
    print("=" * 60)
    print("MCP Client Demo - Connecting via Stdio")
    print("=" * 60)
    
    # ============================================================
    # Step 1: Define Server Parameters
    # ============================================================
    # StdioServerParameters tells the client how to start the server
    
    server_params = StdioServerParameters(
        command=sys.executable,  # Python interpreter
        args=[str(BASIC_SERVER), "--transport", "stdio"],  # Our server script
        env={
            **os.environ,  # Include current environment
        }
    )
    
    print(f"\n📡 Starting server: {BASIC_SERVER.name}")
    print(f"   Transport: stdio (stdin/stdout)")
    
    # ============================================================
    # Step 2: Connect to the Server
    # ============================================================
    # stdio_client creates streams for communication
    # ClientSession manages the MCP protocol
    
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            
            # ============================================================
            # Step 3: Initialize the Connection
            # ============================================================
            # This exchanges capabilities between client and server
            
            print("\n🤝 Initializing connection...")
            await session.initialize()
            print("   ✓ Connected successfully!")
            
            # ============================================================
            # Step 4: List Available Tools
            # ============================================================
            
            print("\n🔧 Available Tools:")
            print("-" * 40)
            
            tools_response = await session.list_tools()
            
            if tools_response.tools:
                for tool in tools_response.tools:
                    print(f"\n   📌 {tool.name}")
                    if tool.description:
                        # Show first line of description
                        desc_line = tool.description.split('\n')[0].strip()
                        print(f"      {desc_line}")
                    
                    # Show input schema
                    if tool.inputSchema and "properties" in tool.inputSchema:
                        props = tool.inputSchema["properties"]
                        params = ", ".join(props.keys())
                        print(f"      Parameters: {params}")
            else:
                print("   No tools available")
            
            # ============================================================
            # Step 5: List Available Resources
            # ============================================================
            
            print("\n\n📁 Available Resources:")
            print("-" * 40)
            
            resources_response = await session.list_resources()
            
            if resources_response.resources:
                for resource in resources_response.resources:
                    print(f"   📄 {resource.uri}")
                    if resource.description:
                        print(f"      {resource.description}")
            else:
                print("   No static resources available")
            
            # ============================================================
            # Step 6: List Available Prompts
            # ============================================================
            
            print("\n\n💬 Available Prompts:")
            print("-" * 40)
            
            prompts_response = await session.list_prompts()
            
            if prompts_response.prompts:
                for prompt in prompts_response.prompts:
                    print(f"   📝 {prompt.name}")
                    if prompt.description:
                        print(f"      {prompt.description}")
            else:
                print("   No prompts available")
            
            # ============================================================
            # Step 7: Call a Tool
            # ============================================================
            
            print("\n\n🚀 Calling Tools:")
            print("-" * 40)
            
            # Call the 'greet' tool
            print("\n   Calling: greet(name='World')")
            
            try:
                result = await session.call_tool(
                    name="greet",
                    arguments={"name": "World"}
                )
                
                # Extract the result
                if result.content:
                    for content_block in result.content:
                        if isinstance(content_block, types.TextContent):
                            print(f"   ✓ Result: {content_block.text}")
                        elif hasattr(content_block, 'text'):
                            print(f"   ✓ Result: {content_block.text}")
                        else:
                            print(f"   ✓ Result: {content_block}")
            except Exception as e:
                print(f"   ✗ Error: {e}")
            
            # Call greet_formal tool if available
            if any(t.name == "greet_formal" for t in tools_response.tools):
                print("\n   Calling: greet_formal(name='Alice', title='Dr.')")
                
                try:
                    result = await session.call_tool(
                        name="greet_formal",
                        arguments={"name": "Alice", "title": "Dr."}
                    )
                    
                    if result.content:
                        for content_block in result.content:
                            if isinstance(content_block, types.TextContent):
                                print(f"   ✓ Result: {content_block.text}")
                            elif hasattr(content_block, 'text'):
                                print(f"   ✓ Result: {content_block.text}")
                            else:
                                print(f"   ✓ Result: {content_block}")
                except Exception as e:
                    print(f"   ✗ Error: {e}")
            
            # ============================================================
            # Done!
            # ============================================================
            
            print("\n" + "=" * 60)
            print("✅ Client demo complete!")
            print("=" * 60)


# ============================================================
# Entry Point
# ============================================================

def main():
    """Entry point for the client."""
    try:
        asyncio.run(run_client())
    except KeyboardInterrupt:
        print("\n\nClient interrupted by user.")
    except Exception as e:
        print(f"\nError: {e}")
        raise


if __name__ == "__main__":
    main()
