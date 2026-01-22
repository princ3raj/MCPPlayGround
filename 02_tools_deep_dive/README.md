# Lesson 2: Tools Deep Dive

## 🎯 Learning Goals

By the end of this lesson, you will:
- Create servers with multiple tools
- Use different data types (int, float, list, dict)
- Return structured data with Pydantic models
- Create async tools with progress reporting
- Use MCP Context for logging

---

## 📚 Files in This Lesson

| File | Description |
|------|-------------|
| `calculator_server.py` | Multiple math tools, error handling |
| `weather_server.py` | Async tools, Pydantic models, Context |

---

## 📖 Key Concepts

### Multiple Tools in One Server

A single MCP server can expose many tools:

```python
mcp = FastMCP("Multi-Tool Server")

@mcp.tool()
def tool_one(): ...

@mcp.tool()
def tool_two(): ...

@mcp.tool()
def tool_three(): ...
```

### Returning Structured Data

#### Option 1: Dictionaries

```python
@mcp.tool()
def get_info() -> dict:
    return {
        "name": "Alice",
        "age": 30,
        "active": True
    }
```

#### Option 2: Pydantic Models (Recommended)

```python
from pydantic import BaseModel

class UserInfo(BaseModel):
    name: str
    age: int
    active: bool

@mcp.tool()
def get_user() -> UserInfo:
    return UserInfo(name="Alice", age=30, active=True)
```

**Benefits of Pydantic:**
- Automatic schema generation
- Type validation
- Better documentation for AI

### Async Tools

For I/O operations (API calls, database queries), use async:

```python
@mcp.tool()
async def fetch_data(url: str) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.text
```

### Using Context

The `Context` object gives you access to MCP features:

```python
from mcp.server.fastmcp import Context
from mcp.server.session import ServerSession

@mcp.tool()
async def long_task(ctx: Context[ServerSession, None]) -> str:
    # Log messages (visible in client/inspector)
    await ctx.info("Starting task...")
    await ctx.debug("Debug info here")
    await ctx.warning("Something might be wrong")
    
    # Report progress
    for i in range(10):
        await ctx.report_progress(
            progress=i + 1,
            total=10,
            message=f"Step {i + 1} of 10"
        )
        await asyncio.sleep(0.5)
    
    return "Task complete!"
```

---

## 🏃 Running the Servers

### Calculator Server

```bash
cd 02_tools_deep_dive
python calculator_server.py
```

Try these operations in the Inspector:
- `add(5, 3)` → 8
- `divide(10, 0)` → Error response
- `calculate_expression("2 + 3 * 4")` → 14

### Weather Server

```bash
python weather_server.py
```

Try:
- `get_weather("London", "celsius")`
- `get_forecast("Tokyo", 3)` - Watch the progress!
- `compare_weather(["London", "Tokyo", "Sydney"])`

---

## 🔬 Deep Dive: Error Handling

### Pattern 1: Return Error in Response

```python
@mcp.tool()
def divide(a: float, b: float) -> dict:
    if b == 0:
        return {"success": False, "error": "Division by zero"}
    return {"success": True, "result": a / b}
```

### Pattern 2: Raise Exception

```python
@mcp.tool()
def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
```

**When to use which:**
- Return error dict when errors are expected/recoverable
- Raise exception for unexpected/programming errors

---

## 🔬 Deep Dive: Type Hints

Type hints are **crucial** in MCP - they define the tool's schema!

| Python Type | JSON Schema | Example |
|-------------|-------------|---------|
| `str` | string | `"hello"` |
| `int` | integer | `42` |
| `float` | number | `3.14` |
| `bool` | boolean | `true` |
| `list[str]` | array of strings | `["a", "b"]` |
| `dict` | object | `{"key": "value"}` |
| `Optional[str]` | string or null | `"hello"` or `null` |

---

## 📝 Exercises

### Exercise 1: Unit Converter

Add a tool to the calculator that converts between units:

```python
@mcp.tool()
def convert_units(
    value: float,
    from_unit: str,
    to_unit: str
) -> dict:
    """
    Convert between units.
    Supports: km/miles, kg/lbs, celsius/fahrenheit
    """
    # Your implementation here
    pass
```

### Exercise 2: Weather Alert Tool

Add an async tool that checks if any city has extreme weather:

```python
@mcp.tool()
async def check_weather_alerts(
    cities: list[str],
    ctx: Context[ServerSession, None]
) -> list[dict]:
    """Check for weather alerts in the given cities"""
    alerts = []
    for city in cities:
        await ctx.report_progress(...)
        weather = get_weather(city)
        if weather.temperature > 35:
            alerts.append({"city": city, "alert": "Heat warning!"})
    return alerts
```

### Exercise 3: History Tool

Create a calculator that remembers past calculations:

```python
calculation_history = []

@mcp.tool()
def add_with_history(a: float, b: float) -> dict:
    result = a + b
    calculation_history.append(f"{a} + {b} = {result}")
    return {"result": result, "history_count": len(calculation_history)}

@mcp.tool()
def get_history() -> list[str]:
    return calculation_history
```

---

## 🎓 Key Takeaways

1. **One server, many tools** - Group related functionality
2. **Use Pydantic** for complex structured outputs
3. **Async tools** for I/O operations
4. **Context** provides logging and progress reporting
5. **Type hints define the API** - be precise!
6. **Handle errors gracefully** - AI needs clear error messages

---

## ➡️ Next Lesson

Continue to [Lesson 3: Resources](../03_resources/) to learn about:
- Exposing data to AI
- URI templates
- Static vs dynamic resources
