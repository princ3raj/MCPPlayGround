"""
Lesson 6: Complete TODO App - MCP Server
==========================================

This is a complete example combining:
1. Tools - for CRUD operations
2. Resources - for reading TODO data
3. Prompts - for task organization help

This demonstrates a real-world MCP server pattern!

Run with:
    python todo_server.py

Test with MCP Inspector:
    npx @modelcontextprotocol/inspector
    Connect to: http://localhost:8000/mcp
"""

import json
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

# Create the server
mcp = FastMCP("TODO Manager")


# ============================================================
# Data Models
# ============================================================

class Todo(BaseModel):
    """A single TODO item"""
    id: str
    title: str
    description: str = ""
    completed: bool = False
    priority: str = "medium"  # low, medium, high
    created_at: str
    completed_at: Optional[str] = None
    tags: list[str] = []


class TodoList(BaseModel):
    """Collection of TODOs with metadata"""
    todos: list[Todo]
    total: int
    completed_count: int
    pending_count: int


# ============================================================
# In-Memory Database (simulates persistence)
# ============================================================

todos_db: dict[str, Todo] = {}

# Add some sample data
def initialize_sample_data():
    sample_todos = [
        Todo(
            id=str(uuid.uuid4()),
            title="Learn MCP basics",
            description="Understand tools, resources, and prompts",
            completed=True,
            priority="high",
            created_at="2024-01-15T10:00:00",
            completed_at="2024-01-15T14:30:00",
            tags=["learning", "mcp"]
        ),
        Todo(
            id=str(uuid.uuid4()),
            title="Build MCP server",
            description="Create a complete TODO app with MCP",
            completed=False,
            priority="high",
            created_at="2024-01-15T14:00:00",
            tags=["project", "mcp"]
        ),
        Todo(
            id=str(uuid.uuid4()),
            title="Write documentation",
            description="Document the MCP learning project",
            completed=False,
            priority="medium",
            created_at="2024-01-15T15:00:00",
            tags=["docs"]
        ),
    ]
    for todo in sample_todos:
        todos_db[todo.id] = todo

initialize_sample_data()


# ============================================================
# TOOLS - CRUD Operations
# ============================================================

@mcp.tool()
def add_todo(
    title: str,
    description: str = "",
    priority: str = "medium",
    tags: list[str] = None
) -> Todo:
    """
    Create a new TODO item.
    
    Args:
        title: The TODO title (required)
        description: Detailed description (optional)
        priority: Priority level - "low", "medium", or "high"
        tags: List of tags for categorization
        
    Returns:
        The created TODO item
    """
    todo = Todo(
        id=str(uuid.uuid4()),
        title=title,
        description=description,
        priority=priority if priority in ["low", "medium", "high"] else "medium",
        created_at=datetime.now().isoformat(),
        tags=tags or []
    )
    
    todos_db[todo.id] = todo
    return todo


@mcp.tool()
def complete_todo(todo_id: str) -> dict:
    """
    Mark a TODO as completed.
    
    Args:
        todo_id: The ID of the TODO to complete
        
    Returns:
        Status of the operation
    """
    if todo_id not in todos_db:
        return {
            "success": False,
            "error": f"TODO with id '{todo_id}' not found"
        }
    
    todo = todos_db[todo_id]
    todo.completed = True
    todo.completed_at = datetime.now().isoformat()
    
    return {
        "success": True,
        "todo_id": todo_id,
        "message": f"Completed: {todo.title}"
    }


@mcp.tool()
def uncomplete_todo(todo_id: str) -> dict:
    """
    Mark a TODO as not completed (reopen it).
    
    Args:
        todo_id: The ID of the TODO to reopen
        
    Returns:
        Status of the operation
    """
    if todo_id not in todos_db:
        return {
            "success": False,
            "error": f"TODO with id '{todo_id}' not found"
        }
    
    todo = todos_db[todo_id]
    todo.completed = False
    todo.completed_at = None
    
    return {
        "success": True,
        "todo_id": todo_id,
        "message": f"Reopened: {todo.title}"
    }


@mcp.tool()
def update_todo(
    todo_id: str,
    title: str = None,
    description: str = None,
    priority: str = None,
    tags: list[str] = None
) -> dict:
    """
    Update an existing TODO item.
    
    Args:
        todo_id: The ID of the TODO to update
        title: New title (optional)
        description: New description (optional)
        priority: New priority (optional)
        tags: New tags (optional, replaces existing)
        
    Returns:
        Status and updated TODO
    """
    if todo_id not in todos_db:
        return {
            "success": False,
            "error": f"TODO with id '{todo_id}' not found"
        }
    
    todo = todos_db[todo_id]
    
    if title is not None:
        todo.title = title
    if description is not None:
        todo.description = description
    if priority is not None and priority in ["low", "medium", "high"]:
        todo.priority = priority
    if tags is not None:
        todo.tags = tags
    
    return {
        "success": True,
        "todo": todo.model_dump()
    }


@mcp.tool()
def delete_todo(todo_id: str) -> dict:
    """
    Delete a TODO item.
    
    Args:
        todo_id: The ID of the TODO to delete
        
    Returns:
        Status of the operation
    """
    if todo_id not in todos_db:
        return {
            "success": False,
            "error": f"TODO with id '{todo_id}' not found"
        }
    
    deleted = todos_db.pop(todo_id)
    
    return {
        "success": True,
        "message": f"Deleted: {deleted.title}"
    }


@mcp.tool()
def search_todos(
    query: str = None,
    tag: str = None,
    priority: str = None,
    completed: bool = None
) -> list[dict]:
    """
    Search and filter TODOs.
    
    Args:
        query: Text to search in title/description
        tag: Filter by tag
        priority: Filter by priority
        completed: Filter by completion status
        
    Returns:
        List of matching TODOs
    """
    results = []
    
    for todo in todos_db.values():
        # Apply filters
        if query and query.lower() not in todo.title.lower() and query.lower() not in todo.description.lower():
            continue
        if tag and tag not in todo.tags:
            continue
        if priority and todo.priority != priority:
            continue
        if completed is not None and todo.completed != completed:
            continue
        
        results.append(todo.model_dump())
    
    return results


# ============================================================
# RESOURCES - Read-Only Data Access
# ============================================================

@mcp.resource("todos://list")
def get_all_todos() -> str:
    """
    Get all TODOs as a formatted list.
    
    This is a resource because it just reads data.
    """
    todo_list = TodoList(
        todos=list(todos_db.values()),
        total=len(todos_db),
        completed_count=sum(1 for t in todos_db.values() if t.completed),
        pending_count=sum(1 for t in todos_db.values() if not t.completed)
    )
    
    return todo_list.model_dump_json(indent=2)


@mcp.resource("todos://pending")
def get_pending_todos() -> str:
    """Get only pending (uncompleted) TODOs."""
    pending = [t for t in todos_db.values() if not t.completed]
    return json.dumps([t.model_dump() for t in pending], indent=2)


@mcp.resource("todos://completed")
def get_completed_todos() -> str:
    """Get only completed TODOs."""
    completed = [t for t in todos_db.values() if t.completed]
    return json.dumps([t.model_dump() for t in completed], indent=2)


@mcp.resource("todos://item/{todo_id}")
def get_todo_by_id(todo_id: str) -> str:
    """
    Get a specific TODO by ID.
    
    Args:
        todo_id: The ID of the TODO to retrieve
    """
    if todo_id not in todos_db:
        return json.dumps({"error": f"TODO '{todo_id}' not found"})
    
    return todos_db[todo_id].model_dump_json(indent=2)


@mcp.resource("todos://summary")
def get_summary() -> str:
    """Get a summary of all TODOs."""
    total = len(todos_db)
    completed = sum(1 for t in todos_db.values() if t.completed)
    pending = total - completed
    
    by_priority = {
        "high": sum(1 for t in todos_db.values() if t.priority == "high" and not t.completed),
        "medium": sum(1 for t in todos_db.values() if t.priority == "medium" and not t.completed),
        "low": sum(1 for t in todos_db.values() if t.priority == "low" and not t.completed),
    }
    
    all_tags = set()
    for t in todos_db.values():
        all_tags.update(t.tags)
    
    return json.dumps({
        "total_todos": total,
        "completed": completed,
        "pending": pending,
        "completion_rate": f"{(completed/total*100):.1f}%" if total > 0 else "N/A",
        "pending_by_priority": by_priority,
        "all_tags": sorted(all_tags)
    }, indent=2)


@mcp.resource("todos://by-tag/{tag}")
def get_todos_by_tag(tag: str) -> str:
    """
    Get all TODOs with a specific tag.
    
    Args:
        tag: The tag to filter by
    """
    matching = [t for t in todos_db.values() if tag in t.tags]
    return json.dumps([t.model_dump() for t in matching], indent=2)


# ============================================================
# PROMPTS - AI Interaction Templates
# ============================================================

@mcp.prompt()
def organize_tasks(context: str = "") -> str:
    """
    Generate a prompt for organizing and prioritizing tasks.
    
    Args:
        context: Optional context about current workload
    """
    todos_json = get_pending_todos()
    
    return f"""You are a productivity assistant. Help me organize and prioritize my tasks.

Current TODOs:
{todos_json}

{f'Additional context: {context}' if context else ''}

Please:
1. Analyze the current tasks
2. Suggest an optimal order to tackle them
3. Identify any tasks that might be related
4. Recommend time estimates if possible
5. Point out any tasks that might need to be broken down
"""


@mcp.prompt()
def daily_standup() -> list[base.Message]:
    """
    Generate a daily standup summary prompt.
    """
    summary_json = get_summary()
    pending_json = get_pending_todos()
    completed_json = get_completed_todos()
    
    return [
        base.UserMessage("I need to prepare for my daily standup meeting."),
        base.AssistantMessage("I'll help you prepare a standup update. Let me analyze your task status."),
        base.UserMessage(f"""Here's my current TODO status:

Summary:
{summary_json}

Pending Tasks:
{pending_json}

Recently Completed:
{completed_json}

Please help me create a standup update including:
1. What I completed yesterday
2. What I'm working on today
3. Any blockers or concerns
"""),
    ]


@mcp.prompt()
def break_down_task(task_description: str) -> str:
    """
    Generate a prompt for breaking down a large task.
    
    Args:
        task_description: Description of the large task to break down
    """
    return f"""Help me break down this large task into smaller, actionable TODOs:

Task: {task_description}

For each sub-task, provide:
1. A clear, actionable title
2. A brief description
3. Suggested priority (low/medium/high)
4. Any relevant tags

Format each sub-task so I can easily add it to my TODO list.
"""


@mcp.prompt()
def weekly_review() -> list[base.Message]:
    """
    Generate a weekly review prompt.
    """
    summary_json = get_summary()
    all_todos_json = get_all_todos()
    
    return [
        base.UserMessage("Let's do a weekly review of my tasks."),
        base.AssistantMessage("Great idea! Regular reviews help maintain productivity. Let me analyze your week."),
        base.UserMessage(f"""Here's my complete TODO data:

Summary:
{summary_json}

All TODOs:
{all_todos_json}

Please help me with:
1. **Wins**: What did I accomplish this week?
2. **Analysis**: Are there patterns in what gets done vs delayed?
3. **Cleanup**: Any tasks that should be deleted or updated?
4. **Planning**: Priorities for next week
5. **Balance**: Am I overloaded in any area (check tags)?
"""),
    ]


# ============================================================
# Run the Server
# ============================================================

if __name__ == "__main__":
    print("📋 Starting TODO Manager MCP Server...")
    print("📍 Connect to: http://localhost:8000/mcp")
    print("🔍 Test with: npx @modelcontextprotocol/inspector")
    print("-" * 60)
    print("\n🔧 TOOLS (CRUD Operations):")
    print("   • add_todo(title, description, priority, tags)")
    print("   • complete_todo(todo_id)")
    print("   • uncomplete_todo(todo_id)")
    print("   • update_todo(todo_id, ...)")
    print("   • delete_todo(todo_id)")
    print("   • search_todos(query, tag, priority, completed)")
    print("\n📁 RESOURCES (Read Data):")
    print("   • todos://list - All TODOs")
    print("   • todos://pending - Uncompleted TODOs")
    print("   • todos://completed - Completed TODOs")
    print("   • todos://summary - Statistics")
    print("   • todos://item/{id} - Single TODO")
    print("   • todos://by-tag/{tag} - TODOs by tag")
    print("\n💬 PROMPTS (AI Templates):")
    print("   • organize_tasks(context)")
    print("   • daily_standup()")
    print("   • break_down_task(task_description)")
    print("   • weekly_review()")
    print("-" * 60)
    print(f"\n📊 Loaded {len(todos_db)} sample TODOs")
    print("-" * 60)
    
    mcp.run(transport="streamable-http")
