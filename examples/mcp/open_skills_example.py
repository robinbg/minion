#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Open Skills Integration Example

This example demonstrates how to integrate BandarLabs/open-skills with minion.
Open Skills enables running Claude Skills locally in an isolated sandbox environment.

Prerequisites:
1. Install open-skills from https://github.com/BandarLabs/open-skills
2. Ensure the open-skills server is running (typically at http://open-skills.local:8222/mcp)
3. Configure your LLM in config/config.yaml

Key features shown:
- Connecting to open-skills MCP server
- Using execute_python_code for local code execution
- Listing and using available skills
- Combining open-skills with custom tools
- Web scraping with navigate_and_get_all_visible_text
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional

from minion.agents import CodeAgent
from minion.tools.mcp.open_skills_toolset import (
    create_open_skills_toolset,
    create_open_skills_with_custom_tools,
    EXAMPLE_QUERIES
)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Custom tool example
def calculate_fibonacci(n: int) -> int:
    """
    Calculate the nth Fibonacci number.

    Args:
        n: The position in the Fibonacci sequence (must be >= 0)

    Returns:
        The nth Fibonacci number
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n

    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


async def example_basic_open_skills():
    """Basic example: Connect to open-skills and list available skills"""
    print("\n" + "="*60)
    print("Example 1: Basic Open Skills Connection")
    print("="*60)

    try:
        # Create open-skills toolset
        print("📡 Connecting to open-skills server...")
        toolset = await create_open_skills_toolset()

        if not toolset.is_healthy:
            print(f"❌ Failed to connect to open-skills: {toolset.setup_error}")
            print("\nMake sure open-skills server is running:")
            print("  Visit: https://github.com/BandarLabs/open-skills")
            return None

        print(f"✅ Connected! Available tools: {len(toolset.get_tools())}")
        print("\n📋 Tools provided by open-skills:")
        for tool in toolset.get_tools():
            print(f"  - {tool.name}: {tool.description[:80]}...")

        # Create agent with open-skills tools
        print("\n🤖 Creating CodeAgent with open-skills...")
        agent = await CodeAgent.create(
            llm="gpt-4o",  # or your preferred model
            tools=toolset.get_tools(),
            name="Open Skills Agent"
        )

        print("✅ Agent created successfully!")
        return agent, toolset

    except Exception as e:
        logger.exception("Error in basic example:")
        print(f"❌ Error: {e}")
        return None


async def example_list_skills(agent: Optional[CodeAgent] = None):
    """Example: List all available skills"""
    print("\n" + "="*60)
    print("Example 2: List Available Skills")
    print("="*60)

    if agent is None:
        result = await example_basic_open_skills()
        if result is None:
            return
        agent, toolset = result

    try:
        print("🔍 Querying available skills...")
        response = await agent.run_async(EXAMPLE_QUERIES["list_skills"])
        print(f"\n📚 Skills available:\n{response.answer}")

    except Exception as e:
        logger.exception("Error listing skills:")
        print(f"❌ Error: {e}")


async def example_python_execution(agent: Optional[CodeAgent] = None):
    """Example: Execute Python code in sandbox"""
    print("\n" + "="*60)
    print("Example 3: Execute Python Code in Sandbox")
    print("="*60)

    if agent is None:
        result = await example_basic_open_skills()
        if result is None:
            return
        agent, toolset = result

    try:
        print("🐍 Executing Python code in isolated sandbox...")
        code_to_execute = """
import numpy as np
import pandas as pd

# Create a simple dataset
data = {
    'name': ['Alice', 'Bob', 'Charlie'],
    'age': [25, 30, 35],
    'score': [95, 87, 92]
}
df = pd.DataFrame(data)

# Calculate statistics
mean_score = df['score'].mean()
max_score = df['score'].max()

print(f"DataFrame:\\n{df}")
print(f"\\nMean score: {mean_score}")
print(f"Max score: {max_score}")
"""

        response = await agent.run_async(
            f"Execute this Python code in the sandbox:\n```python\n{code_to_execute}\n```"
        )
        print(f"\n✅ Execution result:\n{response.answer}")

    except Exception as e:
        logger.exception("Error executing Python code:")
        print(f"❌ Error: {e}")


async def example_web_scraping(agent: Optional[CodeAgent] = None):
    """Example: Web scraping using navigate_and_get_all_visible_text"""
    print("\n" + "="*60)
    print("Example 4: Web Scraping")
    print("="*60)

    if agent is None:
        result = await example_basic_open_skills()
        if result is None:
            return
        agent, toolset = result

    try:
        print("🌐 Scraping webpage content...")
        response = await agent.run_async(
            "Use the navigate_and_get_all_visible_text tool to get the text content "
            "from https://example.com and summarize what you find."
        )
        print(f"\n📄 Scraped content summary:\n{response.answer}")

    except Exception as e:
        logger.exception("Error during web scraping:")
        print(f"❌ Error: {e}")


async def example_custom_tools_integration():
    """Example: Combine open-skills with custom tools"""
    print("\n" + "="*60)
    print("Example 5: Open Skills + Custom Tools")
    print("="*60)

    try:
        # Create toolset with custom tools
        print("🔧 Creating toolset with custom tools...")
        custom_tools = [calculate_fibonacci]

        toolset, all_tools = await create_open_skills_with_custom_tools(
            custom_tools=custom_tools
        )

        if not toolset.is_healthy:
            print(f"❌ Failed to connect: {toolset.setup_error}")
            return

        print(f"✅ Toolset ready with {len(all_tools)} tools")
        print(f"   - Open Skills tools: {len(toolset.get_tools())}")
        print(f"   - Custom tools: {len(custom_tools)}")

        # Create agent
        agent = await CodeAgent.create(
            llm="gpt-4o",
            tools=all_tools,
            name="Enhanced Skills Agent"
        )

        # Test using both skill types
        print("\n🧮 Testing custom Fibonacci calculator...")
        response = await agent.run_async(
            "Calculate the 10th Fibonacci number using the calculate_fibonacci tool"
        )
        print(f"Result: {response.answer}")

        print("\n🐍 Testing open-skills Python execution...")
        response = await agent.run_async(
            "Use the execute_python_code tool to calculate factorial of 5"
        )
        print(f"Result: {response.answer}")

    except Exception as e:
        logger.exception("Error in custom tools integration:")
        print(f"❌ Error: {e}")


async def example_skill_info(agent: Optional[CodeAgent] = None):
    """Example: Get information about specific skills"""
    print("\n" + "="*60)
    print("Example 6: Query Skill Information")
    print("="*60)

    if agent is None:
        result = await example_basic_open_skills()
        if result is None:
            return
        agent, toolset = result

    try:
        print("📖 Getting skill information...")
        response = await agent.run_async(
            "Use get_skill_info to tell me about the available PDF processing skills"
        )
        print(f"\n📚 Skill information:\n{response.answer}")

    except Exception as e:
        logger.exception("Error getting skill info:")
        print(f"❌ Error: {e}")


async def main():
    """Main function to run all examples"""
    print("🚀 Open Skills Integration Examples")
    print("="*60)
    print("This demo shows how to use BandarLabs/open-skills with minion")
    print("="*60)

    # Run basic example first
    result = await example_basic_open_skills()

    if result is None:
        print("\n❌ Cannot proceed without connection to open-skills server")
        print("\nTo get started:")
        print("1. Visit: https://github.com/BandarLabs/open-skills")
        print("2. Follow installation instructions")
        print("3. Start the server (usually takes ~2 minutes first time)")
        print("4. Run this example again")
        return

    agent, toolset = result

    try:
        # Run all examples sequentially
        await example_list_skills(agent)
        await example_python_execution(agent)
        await example_web_scraping(agent)
        await example_skill_info(agent)
        await example_custom_tools_integration()

        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60)

    except Exception as e:
        logger.exception("Error during examples:")
        print(f"❌ Error: {e}")

    finally:
        # Clean up
        print("\n🧹 Cleaning up...")
        await toolset.close()
        print("✅ Cleanup complete")


if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())
