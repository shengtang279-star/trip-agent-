import asyncio
from typing import Any

from langchain_core.tools import BaseTool, StructuredTool
from langchain_mcp_adapters.client import MultiServerMCPClient

from app.core.settings import get_settings
from app.mcp.rate_limiter import amap_rate_limiter


settings = get_settings()

RATE_LIMIT_ERROR = "CUQPS_HAS_EXCEEDED_THE_LIMIT"
RETRY_DELAYS = (0, 2, 5)


async def _call_with_rate_limit(
    tool: BaseTool,
    arguments: dict[str, Any],
) -> Any:
    last_error: Exception | None = None

    for delay in RETRY_DELAYS:
        if delay > 0:
            await asyncio.sleep(delay)

        await amap_rate_limiter.wait_for_turn()

        try:
            return await tool.ainvoke(arguments)
        except Exception as exc:
            if RATE_LIMIT_ERROR not in str(exc):
                raise
            last_error = exc

    if last_error is not None:
        raise last_error
    raise RuntimeError("AMap MCP tool call failed without a captured exception.")


def _wrap_tool(raw_tool: BaseTool) -> BaseTool:
    async def _coroutine(**kwargs: Any) -> Any:
        return await _call_with_rate_limit(raw_tool, kwargs)

    return StructuredTool.from_function(
        coroutine=_coroutine,
        name=raw_tool.name,
        description=raw_tool.description,
        args_schema=raw_tool.args_schema,
        infer_schema=False,
    )


async def get_amap_tools():
    client = MultiServerMCPClient(
        {
            "amap": {
                "transport": "http",
                "url": f"https://mcp.amap.com/mcp?key={settings.require_amap_api_key()}",
            }
        }
    )
    raw_tools = await client.get_tools(server_name="amap")
    return [_wrap_tool(tool) for tool in raw_tools]
