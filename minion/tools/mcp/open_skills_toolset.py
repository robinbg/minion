"""
Open Skills MCP Toolset Integration

This module provides convenient integration with the open-skills MCP server,
which enables running Claude Skills locally in an isolated sandbox environment.

For more information about open-skills:
https://github.com/BandarLabs/open-skills
"""

import logging
from typing import Optional, Dict, Any, Union
from datetime import timedelta

from minion.tools.mcp.mcp_toolset import (
    MCPToolset,
    StreamableHTTPServerParameters,
    create_streamable_http_toolset
)

logger = logging.getLogger(__name__)

# Default open-skills server configuration
DEFAULT_OPEN_SKILLS_URL = "http://open-skills.local:8222/mcp"
DEFAULT_TIMEOUT = 30.0  # 30 seconds for connection
DEFAULT_SSE_READ_TIMEOUT = 600.0  # 10 minutes for long-running skills


async def create_open_skills_toolset(
    url: str = DEFAULT_OPEN_SKILLS_URL,
    headers: Optional[Dict[str, str]] = None,
    timeout: Optional[Union[float, timedelta]] = DEFAULT_TIMEOUT,
    sse_read_timeout: Optional[Union[float, timedelta]] = DEFAULT_SSE_READ_TIMEOUT,
    terminate_on_close: bool = True,
    auth: Optional[Any] = None,
    name: Optional[str] = None,
    structured_output: bool = True
) -> MCPToolset:
    """
    Create an Open Skills MCP toolset for local Claude Skills execution.

    Open Skills provides these main tools:
    - execute_python_code: Run Python code in a persistent Jupyter kernel
    - navigate_and_get_all_visible_text: Extract text from webpages
    - list_skills: Enumerate available skills by category
    - get_skill_info: Retrieve skill documentation
    - get_skill_file: Access skill resource files

    Args:
        url: The URL of the open-skills MCP server (default: http://open-skills.local:8222/mcp)
        headers: Optional headers for the HTTP connection
        timeout: Connection timeout in seconds or as timedelta (default: 30s)
        sse_read_timeout: SSE read timeout for long-running operations (default: 600s)
        terminate_on_close: Whether to terminate on close (default: True)
        auth: Optional httpx.Auth authentication
        name: Optional name for the toolset (default: "open_skills_toolset")
        structured_output: Enable structured output (default: True)

    Returns:
        MCPToolset configured for open-skills connection

    Example:
        ```python
        from minion.agents import CodeAgent
        from minion.tools.mcp.open_skills_toolset import create_open_skills_toolset

        # Create open-skills toolset
        open_skills = await create_open_skills_toolset()

        if not open_skills.is_healthy:
            print(f"Failed to connect: {open_skills.setup_error}")
            return

        # Create agent with open-skills tools
        agent = await CodeAgent.create(
            llm="gpt-4o",
            tools=open_skills.get_tools(),
            name="Skills Agent"
        )

        # Use skills
        response = await agent.run_async("List all available skills")
        print(response.answer)
        ```

    Note:
        - Requires open-skills server to be running locally
        - Install open-skills from: https://github.com/BandarLabs/open-skills
        - The server typically runs at http://open-skills.local:8222/mcp
    """
    logger.info(f"Creating open-skills toolset connecting to {url}")

    toolset = await create_streamable_http_toolset(
        url=url,
        headers=headers,
        timeout=timeout,
        sse_read_timeout=sse_read_timeout,
        terminate_on_close=terminate_on_close,
        auth=auth,
        name=name or "open_skills_toolset",
        structured_output=structured_output
    )

    return toolset


async def create_open_skills_with_custom_tools(
    url: str = DEFAULT_OPEN_SKILLS_URL,
    custom_tools: Optional[list] = None,
    **kwargs
) -> tuple[MCPToolset, list]:
    """
    Create open-skills toolset and combine with custom tools.

    This is a convenience function that creates the open-skills toolset
    and combines it with any custom tools you want to add.

    Args:
        url: The URL of the open-skills MCP server
        custom_tools: List of additional tools to include
        **kwargs: Additional arguments passed to create_open_skills_toolset

    Returns:
        Tuple of (toolset, all_tools) where all_tools includes both
        open-skills tools and custom tools

    Example:
        ```python
        # Define custom tools
        def my_custom_tool(param: str) -> str:
            '''My custom tool description'''
            return f"Processed: {param}"

        # Create combined toolset
        toolset, all_tools = await create_open_skills_with_custom_tools(
            custom_tools=[my_custom_tool]
        )

        # Use with agent
        agent = await CodeAgent.create(
            llm="gpt-4o",
            tools=all_tools,
            name="Enhanced Skills Agent"
        )
        ```
    """
    toolset = await create_open_skills_toolset(url=url, **kwargs)

    if not toolset.is_healthy:
        logger.warning(f"Open-skills toolset not healthy: {toolset.setup_error}")
        return toolset, custom_tools or []

    skills_tools = toolset.get_tools()
    all_tools = skills_tools + (custom_tools or [])

    logger.info(f"Combined {len(skills_tools)} open-skills tools with {len(custom_tools or [])} custom tools")

    return toolset, all_tools


# Convenience constants for common skill categories
class SkillCategory:
    """Common skill categories in open-skills"""
    PDF = "pdf"
    IMAGE = "image"
    SPREADSHEET = "spreadsheet"
    DOCUMENT = "document"
    PRESENTATION = "presentation"
    WEB = "web"
    DATA = "data"


# Example skill queries
EXAMPLE_QUERIES = {
    "list_skills": "List all available skills",
    "pdf_extract": "Extract text from a PDF file at /path/to/file.pdf",
    "image_analyze": "Analyze the image at /path/to/image.jpg",
    "web_scrape": "Get all visible text from https://example.com",
    "python_code": "Execute this Python code: print('Hello from open-skills!')",
    "skill_info": "Get information about the 'pdf' skill",
}
