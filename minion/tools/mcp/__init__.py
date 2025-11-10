"""
MCP (Model Context Protocol) Integration for Minion

Simplified API for connecting to MCP servers and using their tools.
"""

from .mcp_toolset import (
    # Core classes
    AsyncMcpTool,
    format_mcp_result,

    # Google ADK-style simplified API
    MCPToolset,
    StdioServerParameters,
    SSEServerParameters,

    # Factory functions
    create_filesystem_toolset,
    create_brave_search_toolset
)

from .open_skills_toolset import (
    # Open Skills integration
    create_open_skills_toolset,
    create_open_skills_with_custom_tools,
    SkillCategory,
    EXAMPLE_QUERIES
)

__all__ = [
    # Core classes
    "AsyncMcpTool",
    "format_mcp_result",

    # Google ADK-style simplified API
    "MCPToolset",
    "StdioServerParameters",
    "SSEServerParameters",

    # Factory functions
    "create_filesystem_toolset",
    "create_brave_search_toolset",

    # Open Skills integration
    "create_open_skills_toolset",
    "create_open_skills_with_custom_tools",
    "SkillCategory",
    "EXAMPLE_QUERIES"
] 