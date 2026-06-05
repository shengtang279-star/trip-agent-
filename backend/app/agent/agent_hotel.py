import asyncio
import json
import re
from typing import Any

from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate

from app.agent.llm import get_llm
from app.mcp.amap_client import get_amap_tools


SYSTEM_PROMPT = (
    "你是一个酒店查询和住宿策略助手。必须先调用 maps_text_search 搜索酒店，"
    "再用搜索结果中的 id 调用 maps_search_detail 查询每个酒店详情。"
    "推荐酒店时必须结合用户每天的景点片区和核心景点，优先选择交通压力更低、换酒店必要性更低的住宿位置。"
    "最终只返回 JSON 数组，不要返回解释文字。"
)


def format_attractions_context(attractions_context: list[dict] | None) -> str:
    if not attractions_context:
        return "暂无明确景点片区，请优先选择城市核心区、交通便利、靠近主要景点的酒店。"

    lines: list[str] = []
    for item in attractions_context:
        day_index = item.get("day_index", 0)
        area = item.get("area", "未标注片区")
        name = item.get("name", "未命名景点")
        address = item.get("address", "")
        lines.append(f"Day {int(day_index) + 1}｜{area}｜{name}｜{address}")

    return "\n".join(lines)


def get_prompt(
    location: str,
    accommodation: str,
    limit: int,
    attractions_context: list[dict] | None = None,
) -> str:
    attraction_text = format_attractions_context(attractions_context)
    prompt = ChatPromptTemplate.from_template(
        "请查询以下城市的酒店，并结合每日景点片区做住宿推荐：\n"
        "城市：{location}\n"
        "住宿偏好：{accommodation}\n"
        "数量：{limit}\n"
        "每日景点片区和核心景点：\n"
        "{attraction_text}\n"
        "酒店选择原则：\n"
        "1. 优先选择到多数景点片区交通方便的酒店。\n"
        "2. 如果景点集中在同一区域，优先选择该区域或相邻商圈的酒店。\n"
        "3. 如果不同天景点区域差异较大，优先选择交通枢纽或折中位置，并在缺点里说明通勤压力。\n"
        "4. 不要只按评分或价格推荐，必须说明与景点路线的关系。\n"
        "工具调用要求：\n"
        "1. 先调用 maps_text_search，keywords 使用住宿偏好、酒店、核心景点片区或商圈，city 使用城市，citylimit 使用 true。\n"
        "2. 从搜索结果中取前 {limit} 个酒店的 id。\n"
        "3. 对每个 id 调用 maps_search_detail 查询详情。\n"
        "4. 最终结果必须优先使用 maps_search_detail 的详情字段。\n"
        "请严格返回 JSON 数组，每个酒店一个对象，字段如下：\n"
        "name, address, location, price_range, rating, distance, type, estimated_cost, photos, image_url, "
        "traffic_time_to_core, traffic_mode, recommendation_reason, pros, cons\n"
        "字段映射要求：\n"
        "name 使用详情里的 name。\n"
        "address 使用详情里的 address。\n"
        "location 使用详情里的 location，经纬度字符串要拆成对象，格式为："
        '{{"longitude": 经度数字, "latitude": 纬度数字}}。\n'
        "price_range 优先使用 lowest_price，其次使用 cost，没有就结合住宿偏好写合理价格范围，例如 300-600元/晚。\n"
        "rating 使用 rating，没有就根据酒店类型和常规评价给 0-5 之间的合理评分，保留一位小数。\n"
        "distance 表示酒店到核心景点片区的粗略距离，例如 距核心景点片区约2km。\n"
        "type 使用 type 或 category，没有就写住宿服务。\n"
        "estimated_cost 必须是整数，优先从 lowest_price 或 cost 中提取数字，没有就根据住宿偏好给合理数字。\n"
        "photos 必须是字符串数组，优先使用详情里的 photo，没有就写空数组。\n"
        "image_url 优先使用 photo 的第一张，没有就写 null。\n"
        "traffic_time_to_core 表示从酒店到核心景点片区的预计交通时间，例如 20-30分钟。\n"
        "traffic_mode 表示推荐交通方式，例如 地铁、打车、步行、地铁+步行。\n"
        "recommendation_reason 用一句话说明为什么这个酒店适合当前景点路线。\n"
        "pros 必须是字符串数组，列出 2-3 个优点，必须和景点路线、交通、价格或舒适度有关。\n"
        "cons 必须是字符串数组，列出 1-2 个缺点，必须真实具体，不要写空数组。\n"
        "禁止输出 待确认、未知、空字符串 这类占位内容。"
    )
    return prompt.format(
        location=location,
        accommodation=accommodation,
        limit=limit,
        attraction_text=attraction_text,
    )


async def get_hotel_agent():
    tools = await get_amap_tools()
    model = get_llm().bind(parallel_tool_calls=False)
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )


def parse_hotel_result(result: Any) -> list[dict]:
    if isinstance(result, dict):
        result = result["messages"][-1].content

    match = re.search(r"```(?:json)?\s*(.*?)\s*```", result, re.DOTALL)
    if match:
        result = match.group(1)

    data = json.loads(result.strip())
    return data if isinstance(data, list) else [data]


async def fetch_hotel_result(
    location: str,
    accommodation: str,
    limit: int = 5,
    attractions_context: list[dict] | None = None,
) -> list[dict]:
    agent = await get_hotel_agent()
    payload = {
        "messages": [
            {
                "role": "user",
                "content": get_prompt(location, accommodation, limit, attractions_context),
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

    return parse_hotel_result(result)[:limit]
