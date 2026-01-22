# Lesson 6: Complete Example - TODO Application

## 🎯 Learning Goals

This lesson brings together everything you've learned:
- Tools for CRUD operations
- Resources for data access
- Prompts for AI assistance
- Client for server interaction

---

## 📚 Files in This Lesson

| File | Description |
|------|-------------|
| `todo_server.py` | Complete TODO server with tools, resources, prompts |
| `todo_client.py` | Client demonstrating full workflow |

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "TODO Server"
        DB[(In-Memory DB)]
        
        subgraph "Tools"
            T1[add_todo]
            T2[complete_todo]
            T3[update_todo]
            T4[delete_todo]
            T5[search_todos]
        end
        
        subgraph "Resources"
            R1[todos://list]
            R2[todos://pending]
            R3[todos://summary]
            R4["todos://item/{id}"]
        end
        
        subgraph "Prompts"
            P1[organize_tasks]
            P2[daily_standup]
            P3[weekly_review]
        end
    end
    
    Client[MCP Client] -->|"call_tool()"| T1
    Client -->|"read_resource()"| R1
    Client -->|"get_prompt()"| P1
    
    T1 --> DB
    R1 --> DB
    P1 --> R2
```

---

## 📖 How It All Fits Together

### The Pattern

1. **AI reads resources** to understand current state
2. **AI uses prompts** to get structured task guidance
3. **AI calls tools** to modify data
4. **AI reads resources again** to confirm changes

### Example Workflow

```mermaid
sequenceDiagram
    participant AI
    participant Server
    participant DB
    
    AI->>Server: read_resource(todos://summary)
    Server->>DB: Query stats
    DB-->>Server: {pending: 5, completed: 3}
    Server-->>AI: Summary JSON
    
    AI->>Server: get_prompt(organize_tasks)
    Server->>DB: Get pending todos
    DB-->>Server: [todo1, todo2, ...]
    Server-->>AI: Formatted prompt
    
    AI->>AI: Use LLM to analyze
    
    AI->>Server: call_tool(complete_todo, id=xyz)
    Server->>DB: Update todo
    DB-->>Server: Success
    Server-->>AI: {success: true}
```

---

## 🏃 Running the Example

### Step 1: Start the Server

```bash
cd 06_full_example
python todo_server.py
```

You'll see:
```
📋 Starting TODO Manager MCP Server...
📍 Connect to: http://localhost:8000/mcp

🔧 TOOLS (CRUD Operations):
   • add_todo(title, description, priority, tags)
   • complete_todo(todo_id)
   ...

📁 RESOURCES (Read Data):
   • todos://list - All TODOs
   • todos://pending - Uncompleted TODOs
   ...

💬 PROMPTS (AI Templates):
   • organize_tasks(context)
   • daily_standup()
   ...
```

### Step 2: Test with Inspector

```bash
npx @modelcontextprotocol/inspector
```

Connect to `http://localhost:8000/mcp` and explore!

### Step 3: Run the Client

```bash
# In a new terminal
python todo_client.py
```

This demonstrates the full workflow automatically.

---

## 📖 Deep Dive: Server Components

### Tools (CRUD)

| Tool | Purpose | Example |
|------|---------|---------|
| `add_todo` | Create new TODO | `add_todo("Buy groceries", tags=["shopping"])` |
| `complete_todo` | Mark as done | `complete_todo("abc123")` |
| `update_todo` | Modify existing | `update_todo("abc123", priority="high")` |
| `delete_todo` | Remove TODO | `delete_todo("abc123")` |
| `search_todos` | Find TODOs | `search_todos(tag="work", completed=False)` |

### Resources (Read)

| Resource | Purpose |
|----------|---------|
| `todos://list` | All TODOs with metadata |
| `todos://pending` | Only uncompleted |
| `todos://completed` | Only completed |
| `todos://summary` | Statistics |
| `todos://item/{id}` | Single TODO |
| `todos://by-tag/{tag}` | Filtered by tag |

### Prompts (AI Templates)

| Prompt | Purpose |
|--------|---------|
| `organize_tasks` | Prioritization help |
| `daily_standup` | Standup prep |
| `break_down_task` | Split large tasks |
| `weekly_review` | Weekly analysis |

---

## 🔬 Key Design Decisions

### Why Resources for Reading?

Resources are ideal for data that:
- Doesn't change based on who's asking
- Can be cached
- Is purely informational

```python
# Good: Reading a todo list
@mcp.resource("todos://list")
def get_all_todos(): ...

# Not as good: Would need a tool for user-specific data
```

### Why Tools for Mutations?

Tools are for:
- Actions with side effects
- Operations that need validation
- User-initiated changes

```python
# Tool: Changes data
@mcp.tool()
def complete_todo(todo_id: str): 
    todos_db[todo_id].completed = True
```

### Why Prompts with Resources?

Prompts can read resources to include current data:

```python
@mcp.prompt()
def organize_tasks():
    # Include current todos in the prompt
    todos_json = get_pending_todos()  # Calls the resource!
    return f"Organize these: {todos_json}"
```

---

## 📝 Exercises

### Exercise 1: Add Due Dates

Extend the TODO model and tools:

```python
class Todo(BaseModel):
    # ... existing fields ...
    due_date: Optional[str] = None

@mcp.tool()
def set_due_date(todo_id: str, due_date: str) -> dict:
    """Set a due date for a TODO."""
    pass

@mcp.resource("todos://due-today")
def get_due_today() -> str:
    """Get TODOs due today."""
    pass
```

### Exercise 2: Add Categories

Add category support:

```python
@mcp.tool()
def add_category(name: str, color: str) -> dict:
    """Create a new category."""
    pass

@mcp.resource("categories://list")
def list_categories() -> str:
    """List all categories."""
    pass
```

### Exercise 3: Add Reminders Prompt

```python
@mcp.prompt()
def check_overdue() -> list[base.Message]:
    """Generate a prompt about overdue tasks."""
    overdue = get_overdue_todos()  # You'd implement this
    return [
        base.UserMessage(f"Check these overdue tasks:\n{overdue}"),
        base.AssistantMessage("I'll analyze these and suggest actions...")
    ]
```

---

## 🎓 Key Takeaways

1. **Tools for mutations**, Resources for queries
2. **Prompts can use resources** to include current data
3. **Pydantic models** provide structure and validation
4. **UUID for IDs** ensures uniqueness
5. **Clients orchestrate** the workflow

---

## 🎉 Congratulations!

You've completed the MCP Learning Project! You now understand:

- ✅ What MCP is and why it exists
- ✅ How to build servers with Tools, Resources, and Prompts
- ✅ How to build clients to interact with servers
- ✅ Real-world patterns for MCP applications

### Next Steps

1. **Build your own MCP server** for a tool you use daily
2. **Explore the official examples** at [github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers)
3. **Integrate with Claude Code** or other MCP hosts
4. **Read the official docs** at [modelcontextprotocol.io](https://modelcontextprotocol.io)

Happy building! 🚀
