#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Tests for Open Skills Integration

These tests verify that the open-skills toolset integration works correctly.
Note: Most tests will be skipped if the open-skills server is not running.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch

from minion.tools.mcp.open_skills_toolset import (
    create_open_skills_toolset,
    create_open_skills_with_custom_tools,
    SkillCategory,
    EXAMPLE_QUERIES,
    DEFAULT_OPEN_SKILLS_URL
)


class TestOpenSkillsToolset:
    """Test suite for open-skills toolset"""

    def test_skill_category_constants(self):
        """Test that skill category constants are defined"""
        assert SkillCategory.PDF == "pdf"
        assert SkillCategory.IMAGE == "image"
        assert SkillCategory.SPREADSHEET == "spreadsheet"
        assert SkillCategory.DOCUMENT == "document"
        assert SkillCategory.PRESENTATION == "presentation"
        assert SkillCategory.WEB == "web"
        assert SkillCategory.DATA == "data"

    def test_example_queries_defined(self):
        """Test that example queries are defined"""
        assert "list_skills" in EXAMPLE_QUERIES
        assert "pdf_extract" in EXAMPLE_QUERIES
        assert "image_analyze" in EXAMPLE_QUERIES
        assert "web_scrape" in EXAMPLE_QUERIES
        assert "python_code" in EXAMPLE_QUERIES
        assert "skill_info" in EXAMPLE_QUERIES

    def test_default_url(self):
        """Test that default URL is correct"""
        assert DEFAULT_OPEN_SKILLS_URL == "http://open-skills.local:8222/mcp"

    @pytest.mark.asyncio
    async def test_create_toolset_without_server(self):
        """Test toolset creation when server is not available"""
        # Try to create toolset with a URL that won't connect
        toolset = await create_open_skills_toolset(
            url="http://localhost:99999/mcp",  # Invalid port
            timeout=1.0  # Short timeout
        )

        # Should create toolset but not be healthy
        assert toolset is not None
        # The toolset might not be healthy if server is not running
        # This is expected behavior

    @pytest.mark.asyncio
    async def test_create_with_custom_tools(self):
        """Test combining open-skills with custom tools"""

        def custom_tool(param: str) -> str:
            """A custom tool"""
            return f"Custom: {param}"

        # Try to create combined toolset
        toolset, all_tools = await create_open_skills_with_custom_tools(
            url="http://localhost:99999/mcp",  # Invalid port
            custom_tools=[custom_tool],
            timeout=1.0
        )

        # Should return toolset and custom tools
        assert toolset is not None
        # Custom tools should be in the list even if server is not available
        assert custom_tool in all_tools

    @pytest.mark.asyncio
    async def test_custom_parameters(self):
        """Test that custom parameters are accepted"""
        toolset = await create_open_skills_toolset(
            url="http://custom.url:8080/mcp",
            headers={"X-Custom": "value"},
            timeout=5.0,
            sse_read_timeout=120.0,
            terminate_on_close=False,
            name="custom_toolset",
            structured_output=False
        )

        assert toolset is not None
        assert toolset.name == "custom_toolset"


@pytest.mark.skipif(
    True,  # Skip by default as it requires running server
    reason="Requires open-skills server to be running"
)
class TestOpenSkillsIntegrationLive:
    """
    Live integration tests that require a running open-skills server.

    To run these tests:
    1. Install and start open-skills server
    2. Run: pytest -m live tests/test_open_skills_integration.py
    """

    @pytest.mark.asyncio
    async def test_connect_to_server(self):
        """Test connecting to actual open-skills server"""
        toolset = await create_open_skills_toolset()

        try:
            assert toolset.is_healthy, f"Server connection failed: {toolset.setup_error}"
            assert len(toolset.get_tools()) > 0, "No tools found"

            # Check for expected tools
            tool_names = {tool.name for tool in toolset.get_tools()}
            expected_tools = {
                "execute_python_code",
                "navigate_and_get_all_visible_text",
                "list_skills",
                "get_skill_info"
            }

            for expected_tool in expected_tools:
                assert expected_tool in tool_names, f"Expected tool '{expected_tool}' not found"

        finally:
            await toolset.close()

    @pytest.mark.asyncio
    async def test_execute_python_code(self):
        """Test executing Python code via open-skills"""
        from minion.agents import CodeAgent

        toolset = await create_open_skills_toolset()

        try:
            if not toolset.is_healthy:
                pytest.skip("Server not available")

            agent = await CodeAgent.create(
                llm="gpt-4o",
                tools=toolset.get_tools(),
                name="Test Agent"
            )

            response = await agent.run_async(
                "Use execute_python_code to calculate 2 + 2"
            )

            assert response is not None
            assert "4" in response.answer or "four" in response.answer.lower()

        finally:
            await toolset.close()


if __name__ == "__main__":
    # Run basic tests
    pytest.main([__file__, "-v", "-m", "not live"])
