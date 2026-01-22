# Lesson 3: MCP Resources

## 🎯 Learning Goals

By the end of this lesson, you will:
- Understand what MCP resources are
- Create static and dynamic resources
- Use URI templates for flexible data access
- Combine resources with tools

---

## 📚 Files in This Lesson

| File | Description |
|------|-------------|
| `file_server.py` | File-based resources, URI templates |
| `config_server.py` | Configuration resources, combining with tools |

---

## 📖 What Are Resources?

Resources are **data sources** that AI can read. Think of them like GET endpoints in a REST API.

| Tools | Resources |
|-------|-----------|
| Perform actions | Provide data |
| Have side effects | Read-only |
| Like POST/PUT | Like GET |
| `@mcp.tool()` | `@mcp.resource()` |

### When to Use Resources vs Tools

- **Resource**: "Give me the current weather data"
- **Tool**: "Send an email" or "Calculate something"

---

## 📖 Key Concepts

### Static Resources

A resource with a fixed URI:

```python
@mcp.resource("config://settings")
def get_settings() -> str:
    return '{"theme": "dark"}'
```

The AI requests `config://settings` → gets the settings.

### Dynamic Resources (URI Templates)

A resource with variable parts in the URI:

```python
@mcp.resource("file://documents/{filename}")
def get_document(filename: str) -> str:
    return Path(filename).read_text()
```

The AI can request:
- `file://documents/readme.txt`
- `file://documents/data.json`
- etc.

### URI Scheme Design

Choose meaningful URI schemes:

```python
# File-based
@mcp.resource("file://path/to/resource")

# Configuration
@mcp.resource("config://setting-name")

# Database
@mcp.resource("db://table/{id}")

# API data
@mcp.resource("api://endpoint/data")
```

---

## 🔬 Deep Dive: Resource vs Tool Decision Tree

```mermaid
graph TD
    A[What do you need?] --> B{Does it modify data?}
    B -->|Yes| C[Use a TOOL]
    B -->|No| D{Is it complex computation?}
    D -->|Yes| E[Use a TOOL]
    D -->|No| F[Use a RESOURCE]
    
    C --> G["@mcp.tool()"]
    E --> G
    F --> H["@mcp.resource()"]
```

---

## 🏃 Running the Servers

### File Server

```bash
cd 03_resources
python file_server.py
```

In the Inspector, try:
1. Read `file://readme`
2. Read `file://samples/index` (lists files)
3. Read `file://samples/example.txt`
4. Read `file://project/webapp/config`

### Config Server

```bash
python config_server.py
```

Try this workflow:
1. Read `config://status` (initial state)
2. Call `update_setting("debug", "false")`
3. Read `config://status` again (see the change!)
4. Read `config://setting/debug`

---

## 🔬 Deep Dive: Combining Resources and Tools

Resources and tools work great together:

```python
# Resource READS the data
@mcp.resource("users://list")
def list_users() -> str:
    return json.dumps(users_database)

# Tool MODIFIES the data
@mcp.tool()  
def add_user(name: str, email: str) -> dict:
    users_database.append({"name": name, "email": email})
    return {"success": True}

# Tool MODIFIES the data
@mcp.tool()
def delete_user(email: str) -> dict:
    # ... delete logic
    return {"success": True}
```

**Pattern**: 
- Resources for reading current state
- Tools for changing state
- AI reads resources, decides, then calls tools

---

## 📝 Exercises

### Exercise 1: Environment Resource

Create a resource that exposes environment info:

```python
@mcp.resource("system://environment")
def get_environment() -> str:
    import os
    import platform
    return json.dumps({
        "python_version": platform.python_version(),
        "os": platform.system(),
        "user": os.environ.get("USER", "unknown")
    })
```

### Exercise 2: Database Resource

Simulate a database with resources:

```python
products = [
    {"id": 1, "name": "Laptop", "price": 999},
    {"id": 2, "name": "Phone", "price": 699},
]

@mcp.resource("db://products")
def get_all_products() -> str:
    return json.dumps(products)

@mcp.resource("db://products/{product_id}")
def get_product(product_id: str) -> str:
    product = next((p for p in products if p["id"] == int(product_id)), None)
    if product:
        return json.dumps(product)
    return '{"error": "Product not found"}'
```

### Exercise 3: Log Viewer Resource

Create a resource that shows recent logs:

```python
logs = []

@mcp.resource("logs://recent")
def get_recent_logs() -> str:
    return "\n".join(logs[-10:])  # Last 10 logs

@mcp.tool()
def add_log(message: str) -> dict:
    from datetime import datetime
    logs.append(f"[{datetime.now()}] {message}")
    return {"logged": True}
```

---

## 🎓 Key Takeaways

1. **Resources** are for reading data (like GET)
2. **URI templates** make resources flexible (`{variable}`)
3. **Resources should not have side effects**
4. **Combine with tools** for read-modify workflows
5. **Return strings** (usually JSON for structured data)

---

## ➡️ Next Lesson

Continue to [Lesson 4: Prompts](../04_prompts/) to learn about:
- Reusable prompt templates
- Multi-message prompts
- Prompt arguments
