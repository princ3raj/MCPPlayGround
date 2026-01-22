# Lesson 1: Basic MCP Server

## 🎯 Learning Goals

By the end of this lesson, you will:
- Understand what an MCP server is
- Know how to create a basic server with FastMCP
- Be able to define and expose tools
- Test your server using MCP Inspector

---

## 📖 Key Concepts

### What is an MCP Server?

An MCP server is a program that **exposes capabilities** (tools, resources, prompts) to AI applications using the Model Context Protocol.

Think of it like a web server, but instead of serving HTML pages, it serves:
- **Tools** - functions the AI can call
- **Resources** - data the AI can read
- **Prompts** - templates for interactions

### FastMCP

FastMCP is the high-level API for creating MCP servers. It's similar to Flask or FastAPI for web servers - it handles all the protocol details so you can focus on your logic.

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("My Server Name")
```

### The @mcp.tool() Decorator

This decorator marks a function as an MCP tool:

```python
@mcp.tool()
def my_function(arg1: str, arg2: int = 10) -> str:
    """Description of what this tool does"""
    return "result"
```

**Important:**
- Always use type hints (they become the tool's schema)
- Always write a docstring (it becomes the tool's description)
- Default values create optional parameters

---

## 🏃 Running the Server

### Step 1: Start the Server

```bash
cd 01_basic_server
python server.py
```

You should see:
```
🚀 Starting Greeter MCP Server...
📍 Connect to: http://localhost:8000/mcp
🔍 Test with: npx @modelcontextprotocol/inspector
```

### Step 2: Test with MCP Inspector

In a **new terminal**:

```bash
npx @modelcontextprotocol/inspector
```

This opens a web interface where you can:
1. Connect to `http://localhost:8000/mcp`
2. See your tools listed
3. Call tools with test inputs
4. See the responses

---

## 🔬 What's Happening Under the Hood?

When you run the server:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as Your Server
    
    Client->>Server: Initialize connection
    Server-->>Client: Server capabilities (tools list)
    
    Client->>Server: tools/list
    Server-->>Client: [greet, greet_formal]
    
    Client->>Server: tools/call (greet, name="Alice")
    Server-->>Client: "Hello, Alice! Welcome to MCP!"
```

1. **Client connects** and asks what tools are available
2. **Server responds** with a list of tools and their schemas
3. **Client calls a tool** with arguments
4. **Server executes** the function and returns the result

---

## 📝 Exercises

### Exercise 1: Add a New Tool

Add a tool that says goodbye:

```python
@mcp.tool()
def goodbye(name: str) -> str:
    """Say goodbye to someone"""
    return f"Goodbye, {name}! See you next time!"
```

### Exercise 2: Tool with Multiple Parameters

Add a tool that introduces two people:

```python
@mcp.tool()
def introduce(person1: str, person2: str) -> str:
    """Introduce two people to each other"""
    return f"{person1}, meet {person2}. {person2}, meet {person1}."
```

### Exercise 3: Tool with Validation

Add a tool that validates input:

```python
@mcp.tool()
def greet_age(name: str, age: int) -> str:
    """Greet someone and comment on their age"""
    if age < 0:
        return "Error: Age cannot be negative!"
    if age < 18:
        return f"Hello young {name}!"
    return f"Hello {name}, you're {age} years old!"
```

---

## 🎓 Key Takeaways

1. **FastMCP** makes creating MCP servers easy
2. **Tools** are just Python functions with decorators
3. **Type hints** are important - they define the tool's API
4. **Docstrings** describe the tool to the AI
5. **MCP Inspector** is great for testing

---

## ➡️ Next Lesson

Continue to [Lesson 2: Tools Deep Dive](../02_tools_deep_dive/) to learn about:
- Multiple tools in one server
- Async tools
- Progress reporting
- Structured outputs
