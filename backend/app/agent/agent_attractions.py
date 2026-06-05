import asyncio
import json
import re
from typing import Any

from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate

from app.core.logging import get_logger
from app.agent.llm import get_llm
from app.mcp.amap_client import get_amap_tools


logger = get_logger(__name__)
SYSTEM_PROMPT = (
    "你是一个景点查询助手。必须先调用 maps_text_search 搜索景点，"
    "再用搜索结果中的 id 调用 maps_search_detail 查询每个景点详情。"
    "最终只返回 JSON 数组，不要返回解释文字。"
)


def get_prompt(location: str, preferences: list[str], day_count: int) -> str:
    preference_text = "、".join(preferences) if preferences else "经典景点"
    prompt = ChatPromptTemplate.from_template(
        "请查询以下城市的景点：\n"
        "城市：{location}\n"
        "用户偏好：{preference_text}\n"
        "旅行天数：{day_count}\n"
        "请按 day_count 分组推荐景点"
        "每一天推荐 4 个景点，需要考虑用户偏好"
        "同一天的景点必须尽量位于同一片区或相邻片区,不要把距离很远的景点放在同一天"
        "不是同一天时尽量保持区域不同"
        "因为最后会规划旅游路线，所以景点的先后顺序，你要恰当安排"
        "工具调用要求：\n"
        "1. 先调用 maps_text_search，keywords 使用 景点 或用户偏好，city 使用城市，citylimit 使用 true。\n"
        "2. 从搜索结果中取景点的 id。\n"
        "3. 对每个 id 调用 maps_search_detail 查询详情。\n"
        "4. 最终结果必须优先使用 maps_search_detail 的详情字段。\n"
        "请严格返回 JSON 数组，每个景点一个对象，字段如下：\n"
        "day_index, area, cluster_reason, name, address, location, visit_duration, description, category, rating, photos, poi_id, image_url, ticket_price\n"
        "字段映射要求：\n"
        "day_index 表示建议安排到第几天，从 0 开始，例如第一天写 0，第二天写 1。\n"
        "area 景点所在片区。\n"
        "cluster_reason 用一句话说明为什么这个景点适合和同一天其他景点放在一起。\n"
        "name 使用详情里的 name。\n"
        "address 使用详情里的 address。\n"
        "location 使用详情里的 location，经纬度字符串要拆成对象，格式为："
        '{{"longitude": 经度数字, "latitude": 纬度数字}}。\n'
        "visit_duration 必须是整数，没有就根据地形大小给出一个大致游览时间，单位分钟。\n"
        "description 使用详情信息或基于景点名称写一句简短介绍。\n"
        "category 使用 type 或 category，都没有的话你需要给景点分类，用一个四字以内的词语来描述。\n"
        "rating 使用 rating，没有就根据网上的评论在0-5之间大致给一个评分，保留小数点后一位。\n"
        "photos 必须是字符串数组，优先使用 photo，没有就写空数组。\n"
        "poi_id 使用详情里的 id。\n"
        "image_url 优先使用 photo，没有就写 null。\n"
        "ticket_price 必须是整数，优先从 ticket_ordering 中提取数字，没有就根据网上信息大致写一个价格，但是要注意景点是否为免费的。\n"
        "禁止输出 待确认、未知、空字符串 这类占位内容。"
    )
    return prompt.format(
        location=location,
        preference_text=preference_text,
        day_count=day_count,
    )


async def get_attractions_agent():
    tools = await get_amap_tools()
    model = get_llm().bind(parallel_tool_calls=False)
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )


def parse_attractions_result(result: Any) -> list[dict]:
    if isinstance(result, dict):
        result = result["messages"][-1].content

    match = re.search(r"```(?:json)?\s*(.*?)\s*```", result, re.DOTALL)
    if match:
        result = match.group(1)

    data = json.loads(result.strip())
    return data if isinstance(data, list) else [data]


async def fetch_attractions_result(
    location: str,
    preferences: list[str],
    day_count: int | None = None,
    limit: int | None = None,
) -> list[dict]:
    if day_count is None:
        day_count = max((limit or 4) // 4, 1)

    agent = await get_attractions_agent()
    payload = {
        "messages": [
            {
                "role": "user",
                "content": get_prompt(location, preferences, day_count),
            }
        ]
    }

    try:
        result = await agent.ainvoke(payload)
    except Exception as exc:
        if "CUQPS_HAS_EXCEEDED_THE_LIMIT" not in str(exc):
            raise
        await asyncio.sleep(2)
        result = await agent.ainvoke(payload)
    
    attractions: list = parse_attractions_result(result)
    logger.info("retrieved %s attractions for location=%s", len(attractions), location)

    return attractions
