"""
Lesson 4: Prompt Server - MCP Prompts
======================================

This server demonstrates:
1. Prompts - reusable templates for LLM interactions
2. Simple string prompts
3. Multi-message prompts with roles
4. Prompts with arguments

Run with:
    python prompt_server.py

Test with MCP Inspector:
    npx @modelcontextprotocol/inspector
    Connect to: http://localhost:8000/mcp
"""

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

# Create the server
mcp = FastMCP("Prompt Server")


# ============================================================
# Simple String Prompt
# ============================================================

@mcp.prompt()
def code_review(code: str, language: str = "python") -> str:
    """
    Generate a prompt for code review.
    
    This is the simplest form - just returns a string.
    The string becomes a user message to the LLM.
    
    Args:
        code: The code to review
        language: Programming language (default: python)
    """
    return f"""Please review the following {language} code:

```{language}
{code}
```

Provide feedback on:
1. Code quality and readability
2. Potential bugs or issues
3. Performance considerations
4. Best practices and improvements
"""


# ============================================================
# Prompt with Style Options
# ============================================================

@mcp.prompt()
def explain_concept(
    concept: str, 
    audience: str = "developer",
    style: str = "detailed"
) -> str:
    """
    Generate a prompt to explain a technical concept.
    
    Args:
        concept: The concept to explain
        audience: Target audience (developer, beginner, manager)
        style: Explanation style (detailed, brief, analogy)
    """
    audience_instructions = {
        "developer": "Use technical terms and assume programming knowledge.",
        "beginner": "Use simple language, avoid jargon, include examples.",
        "manager": "Focus on business impact and high-level overview."
    }
    
    style_instructions = {
        "detailed": "Provide a comprehensive explanation with examples.",
        "brief": "Keep it concise, just the key points.",
        "analogy": "Explain using real-world analogies."
    }
    
    return f"""Explain the concept of "{concept}".

Target Audience: {audience}
{audience_instructions.get(audience, audience_instructions["developer"])}

Style: {style}
{style_instructions.get(style, style_instructions["detailed"])}
"""


# ============================================================
# Multi-Message Prompt (Conversation)
# ============================================================

@mcp.prompt()
def debug_session(error_message: str, code_snippet: str = "") -> list[base.Message]:
    """
    Create a debugging session prompt.
    
    This returns multiple messages to simulate a conversation.
    
    Args:
        error_message: The error to debug
        code_snippet: Optional code that caused the error
    """
    messages = [
        base.UserMessage("I'm having trouble with an error. Can you help me debug it?"),
        base.AssistantMessage("Of course! Please share the error message and any relevant code."),
        base.UserMessage(f"Here's the error:\n\n```\n{error_message}\n```"),
    ]
    
    if code_snippet:
        messages.append(
            base.UserMessage(f"And here's the code that caused it:\n\n```\n{code_snippet}\n```")
        )
    
    messages.append(
        base.AssistantMessage(
            "I see the issue. Let me analyze this and provide a solution. "
            "I'll explain:\n1. What's causing the error\n2. How to fix it\n3. How to prevent similar issues"
        )
    )
    
    return messages


# ============================================================
# Task-Focused Prompt
# ============================================================

@mcp.prompt()
def write_function(
    task: str,
    language: str = "python",
    include_tests: bool = False,
    include_docs: bool = True
) -> str:
    """
    Generate a prompt to write a function.
    
    Args:
        task: Description of what the function should do
        language: Programming language to use
        include_tests: Whether to include unit tests
        include_docs: Whether to include documentation
    """
    prompt = f"""Write a {language} function that: {task}

Requirements:
- Write clean, readable code
- Handle edge cases appropriately
- Follow {language} best practices
"""
    
    if include_docs:
        prompt += "- Include comprehensive docstring/comments\n"
    
    if include_tests:
        prompt += f"- Include unit tests using the standard {language} testing framework\n"
    
    return prompt


# ============================================================
# Analysis Prompt with Template
# ============================================================

@mcp.prompt()
def analyze_data(
    data_description: str,
    analysis_type: str = "general"
) -> list[base.Message]:
    """
    Generate a data analysis prompt.
    
    Args:
        data_description: Description of the data to analyze
        analysis_type: Type of analysis (general, trends, anomalies, summary)
    """
    analysis_templates = {
        "general": "Provide a comprehensive analysis covering all aspects.",
        "trends": "Focus on identifying patterns and trends over time.",
        "anomalies": "Look for outliers, unusual patterns, or data quality issues.",
        "summary": "Provide a brief executive summary of the key findings."
    }
    
    return [
        base.UserMessage(f"""I have the following data that needs analysis:

{data_description}

Analysis Type: {analysis_type}
{analysis_templates.get(analysis_type, analysis_templates["general"])}

Please structure your analysis with:
1. Overview
2. Key Findings
3. Recommendations (if applicable)
"""),
        base.AssistantMessage("I'll analyze this data thoroughly. Let me start by understanding the structure and then provide insights.")
    ]


# ============================================================
# Conversational Prompt Chain
# ============================================================

@mcp.prompt()
def interview_prep(
    role: str,
    company_type: str = "tech",
    experience_level: str = "mid"
) -> list[base.Message]:
    """
    Generate an interview preparation conversation.
    
    Args:
        role: The job role (e.g., "Software Engineer")
        company_type: Type of company (tech, startup, enterprise)
        experience_level: Experience level (junior, mid, senior)
    """
    return [
        base.UserMessage(f"I'm preparing for a {role} interview at a {company_type} company. I have {experience_level}-level experience."),
        base.AssistantMessage(f"Great! I'll help you prepare for your {role} interview. Let me ask you some common questions."),
        base.AssistantMessage(f"First, for a {experience_level} {role} at a {company_type} company, they'll likely focus on:"),
        base.UserMessage("What areas should I focus on?"),
        base.AssistantMessage("""Based on your profile, here's what to prepare:

1. **Technical Skills** - Core competencies for the role
2. **Behavioral Questions** - STAR method stories
3. **System Design** - Architecture discussions
4. **Problem Solving** - Live coding or whiteboard
5. **Company Research** - Know their products and culture

Shall I start with some practice questions?""")
    ]


# ============================================================
# Prompt for Creative Tasks
# ============================================================

@mcp.prompt(title="Story Generator")
def generate_story(
    genre: str,
    theme: str,
    length: str = "short"
) -> str:
    """
    Generate a creative writing prompt.
    
    Args:
        genre: Story genre (sci-fi, fantasy, mystery, romance)
        theme: Central theme or message
        length: Story length (flash, short, medium)
    """
    length_guide = {
        "flash": "100-500 words",
        "short": "500-2000 words",
        "medium": "2000-5000 words"
    }
    
    return f"""Write a {genre} story with the following specifications:

**Genre:** {genre}
**Theme:** {theme}
**Length:** {length} ({length_guide.get(length, "500-2000 words")})

Guidelines:
- Create compelling characters with clear motivations
- Build tension and conflict
- Include sensory details to immerse the reader
- Weave the theme naturally into the narrative
- End with a satisfying resolution

Begin your story:
"""


# ============================================================
# Run the Server
# ============================================================

if __name__ == "__main__":
    print("💬 Starting Prompt Server MCP...")
    print("📍 Connect to: http://localhost:8000/mcp")
    print("🔍 Test with: npx @modelcontextprotocol/inspector")
    print("-" * 50)
    print("Available prompts:")
    print("  - code_review(code, language)")
    print("  - explain_concept(concept, audience, style)")
    print("  - debug_session(error_message, code_snippet)")
    print("  - write_function(task, language, include_tests, include_docs)")
    print("  - analyze_data(data_description, analysis_type)")
    print("  - interview_prep(role, company_type, experience_level)")
    print("  - generate_story(genre, theme, length)")
    print("-" * 50)
    
    mcp.run(transport="streamable-http")
