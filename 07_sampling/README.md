# Lesson 7: Sampling (The AI Feedback Loop)

## Concept
In previous lessons, the flow was always:
`Client (AI) -> calls -> Server (Tool)`

**Sampling** reverses this:
`Server (Tool) -> calls -> Client (AI)`

This allows tools to "ask for help".

### Use Cases
1.  **Intelligent Processing**: A tool reads a PDF and asks the LLM to extract dates.
2.  **Self-Correction**: A tool generates code, tries to run it, fails, and asks the LLM to fix it.
3.  **Human-in-the-loop**: The server asks the Client to ask the User a question.

## The Code
In `ai_server.py`, we use:
```python
ctx.session.create_message(
    messages=[...],
    max_tokens=100
)
```
This sends a JSON-RPC request `sampling/createMessage` to the Host.

## How to Test
1.  Start the server: `python ai_server.py`
2.  Connect **MCP Inspector**.
3.  Call `summarize_content("The quick brown fox jumps over the lazy dog.")`
4.  **Important**: The Inspector will start "Pending". You must go to the **Sampling** tab in Inspector to approve/mock the response!
    *   (In a real app like Claude Desktop, this happens automatically).
