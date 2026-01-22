# Lesson 5: MCP Clients

## 🎯 Learning Goals

By the end of this lesson, you will:
- Understand the client side of MCP
- Connect to servers using stdio transport
- Connect to servers using HTTP transport
- List and call tools, read resources, get prompts

---

## 📚 Files in This Lesson

| File | Description |
|------|-------------|
| `simple_client.py` | Stdio transport client (starts its own server) |
| `http_client.py` | HTTP transport client (connects to running server) |

---

## 📖 What is an MCP Client?

An MCP client is a component that:
1. **Connects** to MCP servers
2. **Discovers** available tools, resources, prompts
3. **Calls tools** and receives results
4. **Reads resources** to get data
5. **Gets prompts** for LLM interactions

```mermaid
graph LR
    A[Your Code] --> B[MCP Client]
    B -->|stdio| C[Local Server]
    B -->|HTTP| D[Remote Server]
```

### Client vs Host

| MCP Client | MCP Host |
|------------|----------|
| Low-level protocol handler | High-level application |
| Connects to one server | Manages multiple clients |
| Library code | User-facing app |
| Part of your app | The whole app |

---

## 📖 Transport Types

### Stdio Transport

Communication via standard input/output streams.

**Pros:**
- No network setup needed
- Fast (no HTTP overhead)
- Secure (local process only)

**Cons:**
- Local only
- Client must start the server process

**Use when:** Server runs on the same machine

```python
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client

params = StdioServerParameters(
    command="python",
    args=["server.py"]
)

async with stdio_client(params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        # Use session...
```

### HTTP Transport

Communication via HTTP requests.

**Pros:**
- Works across networks
- Server runs independently
- Multiple clients can connect

**Cons:**
- More setup (server must be running)
- Network latency

**Use when:** Server is remote or shared

```python
from mcp.client.streamable_http import streamable_http_client

async with streamable_http_client("http://localhost:8000/mcp") as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        # Use session...
```

---

## 🏃 Running the Clients

### Simple Client (Stdio)

This client starts its own server process:

```bash
cd 05_client
python simple_client.py
```

**Output:**
```
MCP Client Demo - Connecting via Stdio
📡 Starting server: server.py
🤝 Initializing connection...
   ✓ Connected successfully!
🔧 Available Tools:
   📌 greet
      Parameters: name
...
```

### HTTP Client

First, start a server:

```bash
# Terminal 1
cd 01_basic_server
python server.py
```

Then run the client:

```bash
# Terminal 2
cd 05_client
python http_client.py
```

Or connect to a different server:

```bash
python http_client.py http://some-server:8000/mcp
```

---

## 📖 Client Operations

### 1. Initialize Connection

```python
await session.initialize()
```

This exchanges capabilities with the server.

### 2. List Tools

```python
tools = await session.list_tools()
for tool in tools.tools:
    print(tool.name, tool.description)
```

### 3. Call a Tool

```python
result = await session.call_tool(
    name="add",
    arguments={"a": 5, "b": 3}
)
# Result contains content blocks
for block in result.content:
    if isinstance(block, types.TextContent):
        print(block.text)
```

### 4. List Resources

```python
resources = await session.list_resources()
for resource in resources.resources:
    print(resource.uri)
```

### 5. Read a Resource

```python
from pydantic import AnyUrl

content = await session.read_resource(AnyUrl("config://settings"))
for block in content.contents:
    print(block.text)
```

### 6. List Prompts

```python
prompts = await session.list_prompts()
for prompt in prompts.prompts:
    print(prompt.name)
```

### 7. Get a Prompt

```python
prompt = await session.get_prompt(
    "code_review",
    arguments={"code": "print('hello')"}
)
for message in prompt.messages:
    print(message.role, message.content)
```

---

## 🔬 Deep Dive: Error Handling

```python
try:
    result = await session.call_tool(
        name="divide",
        arguments={"a": 10, "b": 0}
    )
    
    # Check if tool returned an error
    if result.isError:
        print("Tool returned an error")
        
except Exception as e:
    print(f"Protocol error: {e}")
```

---

## 📝 Exercises

### Exercise 1: Calculator Client

Create a client that uses the calculator server:

```python
async def calculator_demo():
    async with streamable_http_client("http://localhost:8000/mcp") as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            
            # Do some calculations
            add_result = await session.call_tool("add", {"a": 10, "b": 5})
            mult_result = await session.call_tool("multiply", {"a": 3, "b": 4})
            
            print(f"10 + 5 = {extract_result(add_result)}")
            print(f"3 * 4 = {extract_result(mult_result)}")
```

### Exercise 2: Resource Explorer

Create a client that explores all resources:

```python
async def explore_resources():
    # Connect to config_server
    async with streamable_http_client("http://localhost:8000/mcp") as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            
            # List and read all resources
            resources = await session.list_resources()
            for resource in resources.resources:
                content = await session.read_resource(AnyUrl(str(resource.uri)))
                print(f"\n=== {resource.uri} ===")
                print(content.contents[0].text)
```

### Exercise 3: Interactive Client

Create an interactive REPL for any MCP server:

```python
async def interactive_client(url):
    async with streamable_http_client(url) as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            tools = await session.list_tools()
            
            while True:
                cmd = input("> ").strip()
                if cmd == "quit":
                    break
                elif cmd == "tools":
                    for t in tools.tools:
                        print(f"  {t.name}")
                elif cmd.startswith("call "):
                    # Parse: call tool_name arg1=val1 arg2=val2
                    # ... implement parsing and calling
                    pass
```

---

## 🎓 Key Takeaways

1. **Two transports**: stdio (local) and HTTP (remote)
2. **Same session API** regardless of transport
3. **Always initialize** before other operations
4. **Content blocks** wrap tool results
5. **Error handling** is important

---

## ➡️ Next Lesson

Continue to [Lesson 6: Full Example](../06_full_example/) to see:
- A complete TODO application
- Tools + Resources + Prompts together
- Client and server working as a full system
