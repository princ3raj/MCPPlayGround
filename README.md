# 🚀 MCP (Model Context Protocol) Learning Project

A hands-on Python project to understand MCP and MCP tool calls from the ground up.

## 📚 Table of Contents

- [What is MCP?](#what-is-mcp)
- [Architecture Overview](#architecture-overview)
- [Core Concepts](#core-concepts)
- [Setup](#setup)
- [Learning Path](#learning-path)
- [How to Test](#how-to-test)

---

## What is MCP?

**Model Context Protocol (MCP)** is an open standard created by Anthropic that enables AI applications to connect with external data sources and tools in a standardized way.

### The Problem MCP Solves

Before MCP, every AI application had to build custom integrations for:
- Reading files
- Calling APIs
- Accessing databases
- Using external tools

This meant **N×M integration problem** - N AI apps × M tools = lots of custom code!

### The MCP Solution

MCP provides a **universal protocol** - like USB-C for AI:

```
┌─────────────────┐     MCP Protocol     ┌─────────────────┐
│                 │◄───────────────────►│                 │
│   AI App        │                      │   MCP Server    │
│  (Claude, etc)  │                      │  (Your tools)   │
│                 │                      │                 │
└─────────────────┘                      └─────────────────┘
```

Now any AI app can connect to any MCP server!

---

## Architecture Overview

```mermaid
graph TB
    subgraph "MCP Host (AI Application)"
        Host[Claude Desktop / Claude Code]
        Client1[MCP Client 1]
        Client2[MCP Client 2]
    end
    
    subgraph "MCP Servers"
        Server1[Calculator Server]
        Server2[File System Server]
        Server3[Weather API Server]
    end
    
    Host --> Client1
    Host --> Client2
    Client1 -.->|stdio/HTTP| Server1
    Client1 -.->|stdio/HTTP| Server2
    Client2 -.->|stdio/HTTP| Server3
```

### Key Participants

| Component | Description | Example |
|-----------|-------------|---------|
| **MCP Host** | The AI application | Claude Desktop, Claude Code |
| **MCP Client** | Component that connects to servers | Part of the host |
| **MCP Server** | Provides tools, resources, prompts | Your Python server |

---

## Core Concepts

MCP has three fundamental primitives:

### 1. 🔧 Tools

**What:** Functions that the AI can call to perform actions.

**Like:** POST endpoints in a REST API - they DO things.

```python
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b
```

**Examples:** Send email, create file, query database, call API

---

### 2. 📁 Resources

**What:** Data sources that provide context to the AI.

**Like:** GET endpoints in a REST API - they READ things.

```python
@mcp.resource("config://settings")
def get_settings() -> str:
    """Get application settings"""
    return '{"theme": "dark"}'
```

**Examples:** File contents, database records, configuration

---

### 3. 💬 Prompts

**What:** Reusable templates for LLM interactions.

**Like:** Pre-built instructions or workflows.

```python
@mcp.prompt()
def code_review(code: str) -> str:
    """Generate a code review prompt"""
    return f"Please review this code:\n\n{code}"
```

**Examples:** Code review prompts, debugging templates, analysis workflows

---

## Setup

### Prerequisites

- Python 3.10+
- Node.js (for MCP Inspector)

### Installation

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify installation
python -c "import mcp; print('MCP installed successfully!')"
```

---

## Learning Path

Follow these lessons in order:

| Lesson | Topic | Description |
|--------|-------|-------------|
| [01](./01_basic_server/) | **Basic Server** | Your first MCP server with a simple tool |
| [02](./02_tools_deep_dive/) | **Tools Deep Dive** | Multiple tools, async, context |
| [03](./03_resources/) | **Resources** | Exposing data to AI |
| [04](./04_prompts/) | **Prompts** | Reusable interaction templates |
| [05](./05_client/) | **MCP Client** | Connect to servers programmatically |
| [06](./06_full_example/) | **Full Example** | Complete TODO app with all concepts |

---

## How to Test

### Option 1: MCP Inspector (Recommended)

The MCP Inspector is a visual tool for testing MCP servers:

```bash
# 1. Start your server (example)
python 01_basic_server/server.py

# 2. In another terminal, start the inspector
npx @modelcontextprotocol/inspector
```

Then connect to `http://localhost:8000/mcp` in the inspector UI.

### Option 2: Use with Claude Code

```bash
# Add your server to Claude Code
claude mcp add --transport http my-server http://localhost:8000/mcp
```

### Option 3: Run the Client Examples

```bash
# After starting a server, run the corresponding client
python 05_client/simple_client.py
```

---

## Quick Reference

### Starting a Server

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("My Server")

@mcp.tool()
def my_tool(arg: str) -> str:
    return f"Result: {arg}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

### Transport Options

| Transport | Use Case | Command |
|-----------|----------|---------|
| `streamable-http` | Remote/network access | `mcp.run(transport="streamable-http")` |
| `stdio` | Local process communication | `mcp.run(transport="stdio")` |

---

## 🎯 Learning Outcomes

After completing this project, you will:

- ✅ Understand what MCP is and why it exists
- ✅ Know the difference between Tools, Resources, and Prompts
- ✅ Be able to build MCP servers in Python
- ✅ Be able to build MCP clients in Python
- ✅ Understand transport mechanisms (stdio vs HTTP)
- ✅ Know how AI applications use MCP to call tools

---

## Resources

- [Official MCP Documentation](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)
- [Example MCP Servers](https://github.com/modelcontextprotocol/servers)
