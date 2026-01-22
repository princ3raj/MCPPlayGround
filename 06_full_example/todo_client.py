"""
Lesson 6: Complete TODO App - MCP Client
==========================================

This client demonstrates:
1. Full workflow with the TODO server
2. Tools for CRUD operations
3. Resources for reading data
4. Prompts for AI-assisted organization

IMPORTANT: Start the TODO server first!

    cd ../06_full_example
    python todo_server.py

Then run this client:
    python todo_client.py
"""

import asyncio
import json
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp import types
from pydantic import AnyUrl


# Server URL
SERVER_URL = "http://localhost:8000/mcp"


async def main():
    """
    Demonstrate full TODO app workflow.
    """
    print("=" * 70)
    print("  TODO Manager - MCP Client Demo")
    print("=" * 70)
    
    try:
        async with streamable_http_client(SERVER_URL) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("✓ Connected to TODO server!\n")
                
                # ============================================
                # Part 1: Explore the Server
                # ============================================
                
                print("=" * 70)
                print("PART 1: Server Capabilities")
                print("=" * 70)
                
                # List tools
                tools = await session.list_tools()
                print(f"\n🔧 Tools ({len(tools.tools)}):")
                for t in tools.tools:
                    print(f"   • {t.name}")
                
                # List resources
                resources = await session.list_resources()
                print(f"\n📁 Resources ({len(resources.resources)}):")
                for r in resources.resources:
                    print(f"   • {r.uri}")
                
                # List prompts
                prompts = await session.list_prompts()
                print(f"\n💬 Prompts ({len(prompts.prompts)}):")
                for p in prompts.prompts:
                    print(f"   • {p.name}")
                
                # ============================================
                # Part 2: Read Current TODOs
                # ============================================
                
                print("\n" + "=" * 70)
                print("PART 2: Current TODOs (Reading Resources)")
                print("=" * 70)
                
                # Read the summary
                print("\n📊 Summary:")
                summary = await session.read_resource(AnyUrl("todos://summary"))
                if summary.contents:
                    data = json.loads(summary.contents[0].text)
                    print(f"   Total: {data['total_todos']}")
                    print(f"   Completed: {data['completed']}")
                    print(f"   Pending: {data['pending']}")
                    print(f"   Rate: {data['completion_rate']}")
                
                # Read pending TODOs
                print("\n📋 Pending TODOs:")
                pending = await session.read_resource(AnyUrl("todos://pending"))
                if pending.contents:
                    todos = json.loads(pending.contents[0].text)
                    for todo in todos:
                        priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                        print(f"   {priority_emoji.get(todo['priority'], '⚪')} {todo['title']}")
                        print(f"      ID: {todo['id'][:8]}...")
                
                # ============================================
                # Part 3: Add a New TODO
                # ============================================
                
                print("\n" + "=" * 70)
                print("PART 3: Adding a New TODO (Using Tools)")
                print("=" * 70)
                
                print("\n➕ Creating new TODO...")
                result = await session.call_tool(
                    name="add_todo",
                    arguments={
                        "title": "Test the MCP client",
                        "description": "Run the todo_client.py and verify it works",
                        "priority": "high",
                        "tags": ["testing", "mcp"]
                    }
                )
                
                if result.content:
                    todo_data = json.loads(result.content[0].text)
                    new_todo_id = todo_data.get("id", "unknown")
                    print(f"   ✓ Created: {todo_data.get('title')}")
                    print(f"   ID: {new_todo_id}")
                
                # ============================================
                # Part 4: Update and Complete TODOs
                # ============================================
                
                print("\n" + "=" * 70)
                print("PART 4: Modifying TODOs (More Tools)")
                print("=" * 70)
                
                # Search for our new TODO
                print("\n🔍 Searching for testing TODOs...")
                search_result = await session.call_tool(
                    name="search_todos",
                    arguments={"tag": "testing"}
                )
                
                if search_result.content:
                    found_todos = json.loads(search_result.content[0].text)
                    print(f"   Found {len(found_todos)} TODO(s) with 'testing' tag")
                    
                    if found_todos:
                        # Mark it as complete
                        todo_to_complete = found_todos[0]
                        print(f"\n✅ Completing: {todo_to_complete['title']}")
                        
                        complete_result = await session.call_tool(
                            name="complete_todo",
                            arguments={"todo_id": todo_to_complete["id"]}
                        )
                        
                        if complete_result.content:
                            status = json.loads(complete_result.content[0].text)
                            if status.get("success"):
                                print(f"   ✓ {status.get('message')}")
                
                # ============================================
                # Part 5: Using Prompts
                # ============================================
                
                print("\n" + "=" * 70)
                print("PART 5: AI-Assisted Organization (Using Prompts)")
                print("=" * 70)
                
                print("\n📝 Getting 'organize_tasks' prompt...")
                prompt_result = await session.get_prompt(
                    name="organize_tasks",
                    arguments={"context": "I have a busy week ahead"}
                )
                
                if prompt_result.messages:
                    msg = prompt_result.messages[0]
                    content = msg.content
                    if hasattr(content, 'text'):
                        # Show preview
                        preview = content.text[:300] + "..." if len(content.text) > 300 else content.text
                        print(f"\n   Prompt preview:\n{preview}")
                
                print("\n📝 Getting 'daily_standup' prompt...")
                standup_result = await session.get_prompt(
                    name="daily_standup",
                    arguments={}
                )
                
                if standup_result.messages:
                    print(f"   Generated {len(standup_result.messages)} message(s) for standup prep")
                
                # ============================================
                # Part 6: Final State
                # ============================================
                
                print("\n" + "=" * 70)
                print("PART 6: Final Summary")
                print("=" * 70)
                
                # Read updated summary
                final_summary = await session.read_resource(AnyUrl("todos://summary"))
                if final_summary.contents:
                    data = json.loads(final_summary.contents[0].text)
                    print(f"\n📊 Final Statistics:")
                    print(f"   Total TODOs: {data['total_todos']}")
                    print(f"   Completed: {data['completed']}")
                    print(f"   Pending: {data['pending']}")
                    print(f"   Completion Rate: {data['completion_rate']}")
                    print(f"   Pending by Priority:")
                    for priority, count in data['pending_by_priority'].items():
                        if count > 0:
                            print(f"      • {priority}: {count}")
                
                # ============================================
                # Cleanup (optional)
                # ============================================
                
                print("\n" + "=" * 70)
                print("CLEANUP: Removing test TODO")
                print("=" * 70)
                
                # Delete the TODO we created
                if 'new_todo_id' in dir():
                    delete_result = await session.call_tool(
                        name="delete_todo",
                        arguments={"todo_id": new_todo_id}
                    )
                    if delete_result.content:
                        status = json.loads(delete_result.content[0].text)
                        if status.get("success"):
                            print(f"\n   ✓ {status.get('message')}")
                
                print("\n" + "=" * 70)
                print("✅ Demo complete!")
                print("=" * 70)
                
    except ConnectionRefusedError:
        print("❌ Connection refused!")
        print("\nMake sure the TODO server is running:")
        print("   cd 06_full_example")
        print("   python todo_server.py")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
