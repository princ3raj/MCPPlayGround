"""
Lesson 3: Configuration Server - Dynamic Resources
===================================================

This server demonstrates:
1. Configuration as resources
2. JSON resource content
3. Resources that change based on state
4. Combining resources with tools

Run with:
    python config_server.py

Test with MCP Inspector:
    npx @modelcontextprotocol/inspector
    Connect to: http://localhost:8000/mcp
"""

import json
from mcp.server.fastmcp import FastMCP

# Create the server
mcp = FastMCP("Config Server")


# ============================================================
# Application State (In-Memory Configuration)
# ============================================================

# This simulates application configuration
# In a real app, this might come from a database or config file

app_config = {
    "app_name": "MCP Demo App",
    "version": "1.0.0",
    "debug": True,
    "theme": "dark",
    "language": "en",
    "features": {
        "chat": True,
        "voice": False,
        "files": True
    },
    "limits": {
        "max_file_size_mb": 10,
        "max_messages": 1000,
        "rate_limit_per_minute": 60
    }
}

user_preferences = {}


# ============================================================
# Static Configuration Resource
# ============================================================

@mcp.resource("config://app")
def get_app_config() -> str:
    """
    Get the full application configuration.
    
    Returns JSON-formatted configuration.
    """
    return json.dumps(app_config, indent=2)


@mcp.resource("config://features")
def get_features() -> str:
    """
    Get enabled/disabled features.
    """
    return json.dumps(app_config["features"], indent=2)


@mcp.resource("config://limits")
def get_limits() -> str:
    """
    Get application limits and quotas.
    """
    return json.dumps(app_config["limits"], indent=2)


# ============================================================
# Dynamic Configuration Resource
# ============================================================

@mcp.resource("config://setting/{key}")
def get_setting(key: str) -> str:
    """
    Get a specific configuration setting.
    
    Args:
        key: The setting key to retrieve
    """
    if key in app_config:
        value = app_config[key]
        return json.dumps({"key": key, "value": value})
    
    # Check nested keys (e.g., "features.chat")
    if "." in key:
        parts = key.split(".")
        value = app_config
        try:
            for part in parts:
                value = value[part]
            return json.dumps({"key": key, "value": value})
        except (KeyError, TypeError):
            pass
    
    return json.dumps({"key": key, "error": "Setting not found"})


# ============================================================
# User-Specific Resources
# ============================================================

@mcp.resource("config://user/{user_id}/preferences")
def get_user_preferences(user_id: str) -> str:
    """
    Get preferences for a specific user.
    
    Args:
        user_id: The user's identifier
    """
    if user_id in user_preferences:
        return json.dumps(user_preferences[user_id], indent=2)
    
    # Return default preferences if user not found
    return json.dumps({
        "user_id": user_id,
        "preferences": {
            "theme": app_config["theme"],
            "language": app_config["language"],
            "notifications": True
        },
        "is_default": True
    }, indent=2)


# ============================================================
# Tools to Modify Configuration
# ============================================================

@mcp.tool()
def update_setting(key: str, value: str) -> dict:
    """
    Update a configuration setting.
    
    This demonstrates combining resources with tools.
    Resources READ data, tools MODIFY data.
    
    Args:
        key: The setting key to update
        value: The new value (as string, will be parsed)
    """
    # Parse value to appropriate type
    parsed_value = value
    if value.lower() == "true":
        parsed_value = True
    elif value.lower() == "false":
        parsed_value = False
    elif value.isdigit():
        parsed_value = int(value)
    
    # Update simple keys
    if key in app_config and not isinstance(app_config[key], dict):
        old_value = app_config[key]
        app_config[key] = parsed_value
        return {
            "success": True,
            "key": key,
            "old_value": old_value,
            "new_value": parsed_value
        }
    
    # Update nested keys
    if "." in key:
        parts = key.split(".")
        target = app_config
        try:
            for part in parts[:-1]:
                target = target[part]
            old_value = target.get(parts[-1])
            target[parts[-1]] = parsed_value
            return {
                "success": True,
                "key": key,
                "old_value": old_value,
                "new_value": parsed_value
            }
        except (KeyError, TypeError):
            pass
    
    return {"success": False, "error": f"Key not found: {key}"}


@mcp.tool()
def set_user_preference(user_id: str, key: str, value: str) -> dict:
    """
    Set a preference for a user.
    
    Args:
        user_id: The user's identifier
        key: The preference key
        value: The preference value
    """
    if user_id not in user_preferences:
        user_preferences[user_id] = {}
    
    user_preferences[user_id][key] = value
    
    return {
        "success": True,
        "user_id": user_id,
        "key": key,
        "value": value
    }


@mcp.tool()
def list_all_users() -> list:
    """
    List all users who have custom preferences.
    """
    return list(user_preferences.keys()) if user_preferences else []


# ============================================================
# Resource that Shows Current State
# ============================================================

@mcp.resource("config://status")
def get_status() -> str:
    """
    Get current system status.
    
    This resource reflects real-time state.
    """
    return json.dumps({
        "app_name": app_config["app_name"],
        "version": app_config["version"],
        "debug_mode": app_config["debug"],
        "users_with_preferences": len(user_preferences),
        "status": "running"
    }, indent=2)


# ============================================================
# Run the Server
# ============================================================

if __name__ == "__main__":
    print("⚙️  Starting Configuration Server MCP...")
    print("📍 Connect to: http://localhost:8000/mcp")
    print("🔍 Test with: npx @modelcontextprotocol/inspector")
    print("-" * 50)
    print("Resources:")
    print("  - config://app (full config)")
    print("  - config://features")
    print("  - config://limits")
    print("  - config://setting/{key}")
    print("  - config://user/{user_id}/preferences")
    print("  - config://status")
    print("")
    print("Tools:")
    print("  - update_setting(key, value)")
    print("  - set_user_preference(user_id, key, value)")
    print("-" * 50)
    
    mcp.run(transport="streamable-http")
