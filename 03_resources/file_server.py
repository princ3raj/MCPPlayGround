"""
Lesson 3: File Server - MCP Resources
======================================

This server demonstrates:
1. Resources - exposing data to AI
2. URI templates for dynamic resources
3. Reading actual files from the filesystem

Run with:
    python file_server.py

Test with MCP Inspector:
    npx @modelcontextprotocol/inspector
    Connect to: http://localhost:8000/mcp
"""

import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Create the server
mcp = FastMCP("File Server")

# Base directory for sample files (this lesson's directory)
BASE_DIR = Path(__file__).parent


# ============================================================
# Static Resource - Fixed URI
# ============================================================

@mcp.resource("file://readme")
def get_readme() -> str:
    """
    Get the README file for this lesson.
    
    This is a STATIC resource - the URI is fixed.
    The AI can request file://readme to get this content.
    """
    readme_path = BASE_DIR / "README.md"
    if readme_path.exists():
        return readme_path.read_text()
    return "README not found"


# ============================================================
# Dynamic Resource with URI Template
# ============================================================

@mcp.resource("file://samples/{filename}")
def get_sample_file(filename: str) -> str:
    """
    Get a sample file by name.
    
    This is a DYNAMIC resource - the {filename} part is variable.
    The AI can request:
    - file://samples/example.txt
    - file://samples/data.json
    - etc.
    
    Args:
        filename: Name of the file to read
    """
    # Security: prevent directory traversal
    if ".." in filename or filename.startswith("/"):
        return "Error: Invalid filename"
    
    samples_dir = BASE_DIR / "samples"
    file_path = samples_dir / filename
    
    if not file_path.exists():
        return f"File not found: {filename}"
    
    try:
        return file_path.read_text()
    except Exception as e:
        return f"Error reading file: {e}"


# ============================================================
# Resource that Lists Available Files
# ============================================================

@mcp.resource("file://samples/index")
def list_sample_files() -> str:
    """
    List all available sample files.
    
    Returns a formatted list of files in the samples directory.
    """
    samples_dir = BASE_DIR / "samples"
    
    if not samples_dir.exists():
        return "No samples directory found"
    
    files = list(samples_dir.glob("*"))
    if not files:
        return "No sample files found"
    
    result = "Available sample files:\n"
    result += "-" * 30 + "\n"
    
    for f in files:
        if f.is_file():
            size = f.stat().st_size
            result += f"- {f.name} ({size} bytes)\n"
    
    return result


# ============================================================
# Resource with Complex URI Pattern
# ============================================================

@mcp.resource("file://project/{project_name}/config")
def get_project_config(project_name: str) -> str:
    """
    Get configuration for a specific project.
    
    This demonstrates multi-level URI templates.
    
    Args:
        project_name: Name of the project
    """
    # In a real app, you'd load actual project configs
    configs = {
        "webapp": '{"name": "webapp", "port": 3000, "debug": true}',
        "api": '{"name": "api", "port": 8000, "debug": false}',
        "mobile": '{"name": "mobile", "platform": "ios", "version": "2.0"}',
    }
    
    return configs.get(
        project_name, 
        f'{{"error": "Project {project_name} not found"}}'
    )


# ============================================================
# Binary Resource (returning bytes)
# ============================================================

@mcp.resource("file://binary/{filename}")
def get_binary_file(filename: str) -> bytes:
    """
    Get a binary file (images, etc).
    
    Note: Returns bytes instead of str.
    
    Args:
        filename: Name of the binary file
    """
    samples_dir = BASE_DIR / "samples"
    file_path = samples_dir / filename
    
    if not file_path.exists():
        return b"File not found"
    
    try:
        return file_path.read_bytes()
    except Exception as e:
        return f"Error: {e}".encode()


# ============================================================
# Create sample files for testing
# ============================================================

def create_sample_files():
    """Create sample files for demonstration"""
    samples_dir = BASE_DIR / "samples"
    samples_dir.mkdir(exist_ok=True)
    
    # Create sample text file
    (samples_dir / "example.txt").write_text(
        "Hello from MCP!\n"
        "This is a sample text file.\n"
        "Resources let AI read this data."
    )
    
    # Create sample JSON file
    (samples_dir / "data.json").write_text(
        '{\n'
        '  "name": "MCP Demo",\n'
        '  "version": "1.0",\n'
        '  "features": ["tools", "resources", "prompts"]\n'
        '}'
    )
    
    # Create sample markdown file
    (samples_dir / "notes.md").write_text(
        "# Notes\n\n"
        "## Learning MCP\n\n"
        "- Resources expose data\n"
        "- Tools perform actions\n"
        "- Prompts are templates\n"
    )
    
    print(f"✅ Created sample files in {samples_dir}")


# ============================================================
# Run the Server
# ============================================================

if __name__ == "__main__":
    # Create sample files first
    create_sample_files()
    
    print("📁 Starting File Server MCP...")
    print("📍 Connect to: http://localhost:8000/mcp")
    print("🔍 Test with: npx @modelcontextprotocol/inspector")
    print("-" * 50)
    print("Available resources:")
    print("  - file://readme")
    print("  - file://samples/{filename}")
    print("  - file://samples/index")
    print("  - file://project/{project_name}/config")
    print("-" * 50)
    
    mcp.run(transport="streamable-http")
