# Open Skills Integration

This document describes how to integrate [BandarLabs/open-skills](https://github.com/BandarLabs/open-skills) with minion.

## Overview

Open Skills enables running Anthropic's Claude Skills entirely on your local machine in an isolated sandbox environment. This integration allows minion agents to leverage these powerful local skills without uploading sensitive data to cloud services.

## Features

- **Local Execution**: Process documents, spreadsheets, presentations, and images locally
- **Privacy-First**: Sensitive data remains on your machine
- **Broad Compatibility**: Works with any MCP-compatible tool
- **Extensibility**: Import official Anthropic skills or create custom ones
- **Isolation**: VM-level sandboxing protects your host system

## Open Skills Tools

The integration provides access to these main tools:

1. **execute_python_code** - Run Python code in a persistent Jupyter kernel
2. **navigate_and_get_all_visible_text** - Extract text from webpages
3. **list_skills** - Enumerate available skills by category
4. **get_skill_info** - Retrieve skill documentation
5. **get_skill_file** - Access skill resource files

## Prerequisites

1. **Install Open Skills**

   Visit [BandarLabs/open-skills](https://github.com/BandarLabs/open-skills) and follow the installation instructions.

2. **Start the Open Skills Server**

   The server typically runs at `http://open-skills.local:8222/mcp`. First-time setup takes about 2 minutes.

3. **Configure Minion**

   Ensure you have your LLM configured in `config/config.yaml`:

   ```yaml
   models:
     "default":
       api_type: "openai"
       base_url: "${DEFAULT_BASE_URL}"
       api_key: "${DEFAULT_API_KEY}"
       model: "gpt-4o"
       temperature: 0
   ```

## Quick Start

### Basic Usage

```python
import asyncio
from minion.agents import CodeAgent
from minion.tools.mcp import create_open_skills_toolset

async def main():
    # Create open-skills toolset
    toolset = await create_open_skills_toolset()

    if not toolset.is_healthy:
        print(f"Failed to connect: {toolset.setup_error}")
        return

    # Create agent with open-skills tools
    agent = await CodeAgent.create(
        llm="gpt-4o",
        tools=toolset.get_tools(),
        name="Skills Agent"
    )

    # Use the skills
    response = await agent.run_async("List all available skills")
    print(response.answer)

    # Clean up
    await toolset.close()

asyncio.run(main())
```

### Combining with Custom Tools

```python
from minion.tools.mcp import create_open_skills_with_custom_tools

def custom_calculator(expression: str) -> float:
    """Calculate a mathematical expression"""
    return eval(expression)

async def main():
    # Combine open-skills with custom tools
    toolset, all_tools = await create_open_skills_with_custom_tools(
        custom_tools=[custom_calculator]
    )

    agent = await CodeAgent.create(
        llm="gpt-4o",
        tools=all_tools,
        name="Enhanced Agent"
    )

    # Agent can now use both open-skills and custom tools
    response = await agent.run_async(
        "Calculate 15 * 23 using the custom_calculator"
    )
    print(response.answer)
```

### Custom Configuration

```python
from minion.tools.mcp import create_open_skills_toolset

# Connect to custom URL with longer timeouts
toolset = await create_open_skills_toolset(
    url="http://custom-server:8080/mcp",
    timeout=60.0,  # 60 seconds connection timeout
    sse_read_timeout=600.0,  # 10 minutes for long-running operations
    headers={"Authorization": "Bearer token"},
    name="custom_skills"
)
```

## Example Tasks

### Execute Python Code

```python
response = await agent.run_async("""
Execute this Python code:
```python
import pandas as pd
data = {'name': ['Alice', 'Bob'], 'score': [95, 87]}
df = pd.DataFrame(data)
print(df.describe())
```
""")
```

### Web Scraping

```python
response = await agent.run_async(
    "Use navigate_and_get_all_visible_text to get content from https://example.com"
)
```

### List Available Skills

```python
response = await agent.run_async("List all available skills by category")
```

### Get Skill Information

```python
response = await agent.run_async("Tell me about the PDF processing skills")
```

## Running the Example

A comprehensive example is provided in `examples/mcp/open_skills_example.py`:

```bash
cd minion
python examples/mcp/open_skills_example.py
```

This example demonstrates:
- Basic connection to open-skills
- Listing available skills
- Executing Python code in sandbox
- Web scraping
- Combining with custom tools
- Querying skill information

## API Reference

### create_open_skills_toolset

```python
async def create_open_skills_toolset(
    url: str = "http://open-skills.local:8222/mcp",
    headers: Optional[Dict[str, str]] = None,
    timeout: Optional[Union[float, timedelta]] = 30.0,
    sse_read_timeout: Optional[Union[float, timedelta]] = 600.0,
    terminate_on_close: bool = True,
    auth: Optional[Any] = None,
    name: Optional[str] = None,
    structured_output: bool = True
) -> MCPToolset
```

Creates an Open Skills MCP toolset.

**Parameters:**
- `url`: The URL of the open-skills MCP server
- `headers`: Optional HTTP headers
- `timeout`: Connection timeout (default: 30 seconds)
- `sse_read_timeout`: SSE read timeout for long operations (default: 600 seconds)
- `terminate_on_close`: Whether to terminate on close
- `auth`: Optional authentication
- `name`: Toolset name
- `structured_output`: Enable structured output

**Returns:** MCPToolset instance

### create_open_skills_with_custom_tools

```python
async def create_open_skills_with_custom_tools(
    url: str = DEFAULT_OPEN_SKILLS_URL,
    custom_tools: Optional[list] = None,
    **kwargs
) -> tuple[MCPToolset, list]
```

Creates open-skills toolset combined with custom tools.

**Parameters:**
- `url`: The URL of the open-skills MCP server
- `custom_tools`: List of additional tools to include
- `**kwargs`: Additional arguments for create_open_skills_toolset

**Returns:** Tuple of (toolset, all_tools)

### SkillCategory

Constants for common skill categories:

```python
class SkillCategory:
    PDF = "pdf"
    IMAGE = "image"
    SPREADSHEET = "spreadsheet"
    DOCUMENT = "document"
    PRESENTATION = "presentation"
    WEB = "web"
    DATA = "data"
```

### EXAMPLE_QUERIES

Dictionary of example queries for different use cases:

```python
EXAMPLE_QUERIES = {
    "list_skills": "List all available skills",
    "pdf_extract": "Extract text from a PDF file at /path/to/file.pdf",
    "image_analyze": "Analyze the image at /path/to/image.jpg",
    "web_scrape": "Get all visible text from https://example.com",
    "python_code": "Execute this Python code: print('Hello from open-skills!')",
    "skill_info": "Get information about the 'pdf' skill",
}
```

## Troubleshooting

### Connection Failed

**Problem:** `Failed to connect to open-skills: <error>`

**Solution:**
1. Ensure open-skills server is running
2. Check the server URL is correct (default: `http://open-skills.local:8222/mcp`)
3. Verify network connectivity

### Timeout Errors

**Problem:** Tool execution times out

**Solution:**
- Increase `timeout` for connection issues
- Increase `sse_read_timeout` for long-running operations:

```python
toolset = await create_open_skills_toolset(
    timeout=60.0,
    sse_read_timeout=1200.0  # 20 minutes
)
```

### Empty Tool List

**Problem:** `toolset.get_tools()` returns empty list

**Solution:**
- Check `toolset.is_healthy` - if False, check `toolset.setup_error`
- Verify open-skills server is properly configured
- Check server logs for errors

## Architecture

```
┌─────────────────┐
│  Minion Agent   │
└────────┬────────┘
         │
         ├─ Open Skills Tools
         │  ├─ execute_python_code
         │  ├─ navigate_and_get_all_visible_text
         │  ├─ list_skills
         │  ├─ get_skill_info
         │  └─ get_skill_file
         │
         └─ Custom Tools
            └─ Your tools
```

The integration uses the MCP (Model Context Protocol) to communicate with the open-skills server, which runs skills in an isolated sandbox environment.

## Best Practices

1. **Always clean up**: Call `await toolset.close()` when done
2. **Check health**: Verify `toolset.is_healthy` before using tools
3. **Handle errors**: Check `toolset.setup_error` if connection fails
4. **Use async context managers**: Consider using `async with` patterns
5. **Set appropriate timeouts**: Adjust based on your use case

## See Also

- [Open Skills Repository](https://github.com/BandarLabs/open-skills)
- [MCP Integration Documentation](mcp_integration.md)
- [CodeAgent Documentation](merged_code_agent.md)
- [Example: open_skills_example.py](../examples/mcp/open_skills_example.py)

## License

This integration follows minion's license. Open Skills has its own license - see the [open-skills repository](https://github.com/BandarLabs/open-skills) for details.
