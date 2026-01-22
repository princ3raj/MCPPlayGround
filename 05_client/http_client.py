"""
Lesson 5: HTTP MCP Client - Streamable HTTP Transport
======================================================

This client demonstrates:
1. Connecting to an MCP server using HTTP transport
2. Working with remote servers
3. Full client workflow over HTTP

IMPORTANT: This requires a server to be running first!
Start a server in another terminal:

    cd ../01_basic_server
    python server.py

Then run this client:
    python http_client.py
"""

import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp import types


# ============================================================
# Server Configuration
# ============================================================

# Default URL for our local servers
SERVER_URL = "http://localhost:8000/mcp"


async def run_http_client(server_url: str = SERVER_URL):
    """
    Connect to an MCP server over HTTP and interact with it.
    
    Args:
        server_url: The URL of the MCP server
    """
    print("=" * 60)
    print("MCP HTTP Client Demo")
    print("=" * 60)
    print(f"\n📡 Connecting to: {server_url}")
    
    try:
        # ============================================================
        # Connect using HTTP Transport
        # ============================================================
        
        async with streamable_http_client(server_url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                
                # Initialize connection
                print("🤝 Initializing connection...")
                await session.initialize()
                print("   ✓ Connected!\n")
                
                # ============================================================
                # Discover Server Capabilities
                # ============================================================
                
                # List tools
                print("🔧 Tools:")
                print("-" * 40)
                tools = await session.list_tools()
                for tool in tools.tools:
                    print(f"   • {tool.name}: {tool.description or 'No description'}")
                
                # List resources
                print("\n📁 Resources:")
                print("-" * 40)
                resources = await session.list_resources()
                if resources.resources:
                    for resource in resources.resources:
                        print(f"   • {resource.uri}")
                else:
                    print("   (none)")
                
                # List prompts
                print("\n💬 Prompts:")
                print("-" * 40)
                prompts = await session.list_prompts()
                if prompts.prompts:
                    for prompt in prompts.prompts:
                        print(f"   • {prompt.name}")
                else:
                    print("   (none)")
                
                # ============================================================
                # Interactive Tool Calling
                # ============================================================
                
                print("\n" + "=" * 60)
                print("🚀 Tool Demonstrations")
                print("=" * 60)
                
                # Demo 1: Call 'greet' if available
                if any(t.name == "greet" for t in tools.tools):
                    print("\n📞 Calling greet('Python Developer')...")
                    result = await session.call_tool(
                        name="greet",
                        arguments={"name": "Python Developer"}
                    )
                    print(f"   → {extract_text(result)}")
                
                # Demo 2: Call 'add' (calculator) if available
                if any(t.name == "add" for t in tools.tools):
                    print("\n📞 Calling add(10, 25)...")
                    result = await session.call_tool(
                        name="add",
                        arguments={"a": 10, "b": 25}
                    )
                    print(f"   → {extract_text(result)}")
                
                # Demo 3: Call 'get_weather' if available
                if any(t.name == "get_weather" for t in tools.tools):
                    print("\n📞 Calling get_weather('Tokyo')...")
                    result = await session.call_tool(
                        name="get_weather",
                        arguments={"city": "Tokyo"}
                    )
                    print(f"   → {extract_text(result)}")
                
                # ============================================================
                # Reading Resources
                # ============================================================
                
                if resources.resources:
                    print("\n" + "=" * 60)
                    print("📖 Resource Reading")
                    print("=" * 60)
                    
                    # Read the first resource
                    first_resource = resources.resources[0]
                    print(f"\n📄 Reading: {first_resource.uri}")
                    
                    try:
                        from pydantic import AnyUrl
                        content = await session.read_resource(AnyUrl(str(first_resource.uri)))
                        
                        if content.contents:
                            first_content = content.contents[0]
                            if hasattr(first_content, 'text'):
                                # Truncate if too long
                                text = first_content.text[:200]
                                if len(first_content.text) > 200:
                                    text += "..."
                                print(f"   Content:\n{text}")
                    except Exception as e:
                        print(f"   Error reading resource: {e}")
                
                # ============================================================
                # Getting Prompts
                # ============================================================
                
                if prompts.prompts:
                    print("\n" + "=" * 60)
                    print("📝 Prompt Retrieval")
                    print("=" * 60)
                    
                    first_prompt = prompts.prompts[0]
                    print(f"\n💬 Getting prompt: {first_prompt.name}")
                    
                    try:
                        # Build arguments based on prompt definition
                        args = {}
                        if first_prompt.arguments:
                            for arg in first_prompt.arguments:
                                if arg.required:
                                    args[arg.name] = f"<{arg.name}>"
                        
                        prompt_result = await session.get_prompt(
                            first_prompt.name, 
                            arguments=args if args else None
                        )
                        
                        if prompt_result.messages:
                            print("   Messages:")
                            for msg in prompt_result.messages[:2]:  # Show first 2
                                role = msg.role
                                content = msg.content
                                if hasattr(content, 'text'):
                                    text = content.text[:100]
                                    if len(content.text) > 100:
                                        text += "..."
                                    print(f"   [{role}]: {text}")
                    except Exception as e:
                        print(f"   Error getting prompt: {e}")
                
                print("\n" + "=" * 60)
                print("✅ HTTP Client demo complete!")
                print("=" * 60)
    
    except ConnectionRefusedError:
        print("\n❌ Connection refused!")
        print("   Make sure a server is running at", server_url)
        print("\n   Start a server first:")
        print("   cd ../01_basic_server && python server.py")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("   Make sure a server is running at", server_url)


def extract_text(result) -> str:
    """Extract text content from a tool result."""
    if result.content:
        for content_block in result.content:
            if isinstance(content_block, types.TextContent):
                return content_block.text
            elif hasattr(content_block, 'text'):
                return content_block.text
    return str(result)


# ============================================================
# Entry Point
# ============================================================

def main():
    """Entry point for the HTTP client."""
    import sys
    
    # Allow custom URL as argument
    url = sys.argv[1] if len(sys.argv) > 1 else SERVER_URL
    
    try:
        asyncio.run(run_http_client(url))
    except KeyboardInterrupt:
        print("\n\nClient interrupted by user.")


if __name__ == "__main__":
    main()
