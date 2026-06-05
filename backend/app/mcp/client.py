import asyncio
from typing import Any

from app.mcp.amap_client import get_amap_tools


class AMapMCPToolAdapter:
    """Compatibility adapter for the old MCPTool-style call interface."""

    def __init__(self) -> None:
        self._tools = None

    async def _get_tools(self):
        if self._tools is None:
            self._tools = await get_amap_tools()
        return self._tools

    async def arun(self, payload: dict[str, Any]) -> Any:
        action = payload.get("action")
        tool_name = payload.get("tool_name")
        arguments = payload.get("arguments") or {}

        if action != "call_tool":
            raise ValueError(f"Unsupported MCP action: {action}")

        tools = await self._get_tools()
        for tool in tools:
            if tool.name == tool_name:
                return await tool.ainvoke(arguments)

        available = ", ".join(tool.name for tool in tools)
        raise ValueError(f"Unknown MCP tool: {tool_name}. Available tools: {available}")

    def run(self, payload: dict[str, Any]) -> Any:
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.arun(payload))

        raise RuntimeError("AMapMCPToolAdapter.run cannot be used inside an active event loop; use arun instead.")


def get_mcp_tool() -> AMapMCPToolAdapter:
    return AMapMCPToolAdapter()


async def list_available_tools_async() -> list[dict[str, Any]]:
    tools = await get_amap_tools()
    return [
        {
            "name": tool.name,
            "description": tool.description,
            "args_schema": tool.args_schema,
        }
        for tool in tools
    ]


def list_available_tools() -> list[dict[str, Any]]:
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(list_available_tools_async())

    raise RuntimeError("list_available_tools cannot be used inside an active event loop; use list_available_tools_async.")
