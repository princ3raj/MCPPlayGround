"""
Lesson 7: Sampling - The AI Feedback Loop
=========================================

This server demonstrates "Sampling" - where the Server asks the Client (LLM) for help.

Scenario:
The `summarize_content` tool receives text. Instead of summarizing it with regex or logic,
it sends a `sampling/createMessage` request back to the Host (Claude/LLM) to do the work.

Run with:
    python ai_server.py

Test with MCP Inspector:
    1. Connect to http://localhost:8000/mcp
    2. Call `summarize_content("...long text...")`
    3. Watch the Inspector logs! You'll see the server sending a request TO the client.
"""

from mcp.server.fastmcp import FastMCP, Context
from mcp import types
import mcp.types as t

# Create the server
mcp = FastMCP("AI Server")

@mcp.tool()
async def summarize_content(
    text: str,
    ctx: Context = None
) -> str:
    """
    Summarize text by asking the AI (Sampling).
    
    Args:
        text: The content to summarize
    """
    if not ctx:
        return "Error: Context is required for sampling. Are you running this in a compatible client?"

    # 1. Log what we are doing
    await ctx.info(f"Asking the AI to summarize {len(text)} chars...")

    # 2. Construct the message for the LLM
    # We act as the "User" asking the "Assistant" (the Host)
    messages = [
        t.SamplingMessage(
            role="user",
            content=t.TextContent(
                type="text",
                text=f"Please summarize the following text in one sentence:\n\n{text}"
            )
        )
    ]

    # 3. Call the Sampling API (Server -> Client)
    try:
        # We access the session from the context
        result = await ctx.request_context.session.create_message(
            messages=messages,
            max_tokens=100,
            system_prompt="You are a helpful summarization assistant."
        )
        
        # 4. Extract the response
        # The result typically contains 'content' which is a list of blocks
        if isinstance(result, t.CreateMessageResult):
            # Text content
            content_block = result.content
            if hasattr(content_block, 'text'): # handling single text content if returned directly or wrapped
                 return content_block.text
            elif isinstance(content_block, list): # List of content blocks
                 return "\n".join([b.text for b in content_block if hasattr(b, 'text')])
            
        return str(result)
        
    except Exception as e:
        await ctx.error(f"Sampling failed: {e}")
        return f"Failed to sample AI: {e}"

if __name__ == "__main__":
    import sys
    
    # Handle stdio vs http
    if len(sys.argv) > 1 and "--transport" in sys.argv:
        mcp.run()
    else:
        # HTTP for Inspector
        print("🤖 Starting AI Server...", file=sys.stderr)
        mcp.run(transport="streamable-http")
