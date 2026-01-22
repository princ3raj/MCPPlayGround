# Lesson 4: MCP Prompts

## 🎯 Learning Goals

By the end of this lesson, you will:
- Understand what MCP prompts are
- Create simple string prompts
- Build multi-message conversation prompts
- Use prompt templates with arguments

---

## 📚 Files in This Lesson

| File | Description |
|------|-------------|
| `prompt_server.py` | Various prompt examples |

---

## 📖 What Are Prompts?

Prompts are **reusable templates** for LLM interactions. They help standardize how AI is asked to perform tasks.

| Tools | Resources | Prompts |
|-------|-----------|---------|
| Actions | Data | Templates |
| "Do something" | "Read something" | "Ask like this" |
| Calculator | Config file | Code review template |

### Why Use Prompts?

1. **Consistency**: Same prompt structure every time
2. **Reusability**: Write once, use many times
3. **Discoverability**: AI can list available prompts
4. **Best Practices**: Encode expert knowledge into templates

---

## 📖 Key Concepts

### Simple String Prompt

Returns a single string that becomes a user message:

```python
@mcp.prompt()
def code_review(code: str) -> str:
    return f"Please review this code:\n\n{code}"
```

### Multi-Message Prompt

Returns a conversation with multiple messages:

```python
from mcp.server.fastmcp.prompts import base

@mcp.prompt()
def debug_help(error: str) -> list[base.Message]:
    return [
        base.UserMessage("I need debugging help."),
        base.AssistantMessage("Sure! What's the error?"),
        base.UserMessage(f"The error is: {error}"),
    ]
```

### Message Types

```python
from mcp.server.fastmcp.prompts import base

# User says something
base.UserMessage("Hello!")

# Assistant responds
base.AssistantMessage("Hi there!")
```

### Prompt Arguments

Like function parameters, prompts can have arguments:

```python
@mcp.prompt()
def explain(
    topic: str,                    # Required
    audience: str = "developer",   # Optional with default
    depth: str = "detailed"        # Optional with default
) -> str:
    return f"Explain {topic} to a {audience} in {depth} style."
```

---

## 🔬 How Prompts Work

```mermaid
sequenceDiagram
    participant User
    participant AI as AI Application
    participant Server as MCP Server
    
    User->>AI: "Review my code"
    AI->>Server: prompts/list
    Server-->>AI: [code_review, explain, ...]
    AI->>Server: prompts/get (code_review, args)
    Server-->>AI: Formatted prompt messages
    AI->>AI: Use prompt with LLM
    AI-->>User: Response
```

1. AI lists available prompts
2. AI gets a specific prompt with arguments
3. AI receives pre-formatted messages
4. AI uses these to interact with the LLM

---

## 🏃 Running the Server

```bash
cd 04_prompts
python prompt_server.py
```

In the Inspector:

1. Go to the "Prompts" tab
2. Select `code_review`
3. Fill in the arguments:
   - code: `def add(a, b): return a + b`
   - language: `python`
4. See the generated prompt!

---

## 📝 Prompt Design Patterns

### Pattern 1: Role Assignment

```python
@mcp.prompt()
def expert_review(domain: str, content: str) -> str:
    return f"""You are an expert in {domain}.

Please review the following and provide professional feedback:

{content}"""
```

### Pattern 2: Structured Output Request

```python
@mcp.prompt()
def analyze_with_format(data: str) -> str:
    return f"""Analyze this data and respond in JSON format:

Data: {data}

Response format:
{{
    "summary": "...",
    "key_points": ["...", "..."],
    "recommendations": ["...", "..."]
}}"""
```

### Pattern 3: Step-by-Step Instructions

```python
@mcp.prompt()
def solve_problem(problem: str) -> str:
    return f"""Solve this problem step by step:

{problem}

1. First, understand the problem
2. Break it down into smaller parts
3. Solve each part
4. Combine and verify the solution
"""
```

### Pattern 4: Few-Shot Learning

```python
@mcp.prompt()
def classify_sentiment(text: str) -> str:
    return f"""Classify the sentiment of the following text.

Examples:
- "I love this product!" → Positive
- "This is terrible." → Negative
- "It's okay." → Neutral

Text to classify: {text}
Sentiment:"""
```

---

## 📝 Exercises

### Exercise 1: SQL Query Generator

```python
@mcp.prompt()
def generate_sql(
    task: str,
    table_schema: str,
    db_type: str = "postgresql"
) -> str:
    return f"""Generate a {db_type} SQL query for the following task:

Task: {task}

Table Schema:
{table_schema}

Requirements:
- Use proper SQL syntax for {db_type}
- Include comments explaining the query
- Handle NULL values appropriately
"""
```

### Exercise 2: Documentation Writer

```python
@mcp.prompt()
def write_docs(
    code: str,
    doc_type: str = "api"  # api, readme, tutorial
) -> list[base.Message]:
    return [
        base.UserMessage(f"Please write {doc_type} documentation for this code:\n\n{code}"),
        base.AssistantMessage(f"I'll write comprehensive {doc_type} documentation. Let me analyze the code first...")
    ]
```

### Exercise 3: Multi-Step Prompt

```python
@mcp.prompt()
def code_and_test(feature: str) -> list[base.Message]:
    return [
        base.UserMessage(f"I need to implement: {feature}"),
        base.AssistantMessage("I'll help you implement this. Let's break it down:"),
        base.UserMessage("First, write the main code."),
        base.AssistantMessage("Here's the implementation..."),
        base.UserMessage("Now write the tests."),
        base.AssistantMessage("Here are the unit tests..."),
    ]
```

---

## 🎓 Key Takeaways

1. **Prompts are templates** - reusable patterns for AI interactions
2. **Return strings or message lists** - simple or conversational
3. **Arguments make prompts flexible** - customizable for each use
4. **Encode best practices** - capture expert knowledge
5. **Discoverable by AI** - listed like tools and resources

---

## ➡️ Next Lesson

Continue to [Lesson 5: MCP Client](../05_client/) to learn about:
- Connecting to MCP servers programmatically
- Calling tools from Python
- Reading resources
- Using different transports
