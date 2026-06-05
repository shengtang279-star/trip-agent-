import json
import re
from typing import Any

from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate

from app.agent.llm import get_llm
from app.mcp.amap_client import get_amap_tools


SYSTEM_PROMPT = (
    "你是一个天气查询助手。你需要根据用户提供的城市和日期范围查询天气，"
    "并且最终只返回 JSON 数组，不要返回解释文字。"
)


def get_prompt(location: str, start_date: str, end_date: str) -> str:
    prompt = ChatPromptTemplate.from_template(
        "请查询以下时间段的天气：\n"
        "城市：{location}\n"
        "开始日期：{start_date}\n"
        "结束日期：{end_date}\n"
        "请严格返回 JSON 数组，每一天一个对象，字段如下：\n"
        "date, day_weather, night_weather, day_temp, night_temp, wind_direction, wind_power, day_suggestion"
        "其中 day_suggestion 是根据天气情况生成的旅行或者活动建议,控制在30个字以内，不要添加不存在的信息。"
    )
    return prompt.format(
        location=location,
        start_date=start_date,
        end_date=end_date,
    )


async def get_weather_agent():
    tools = await get_amap_tools()
    model = get_llm().bind(parallel_tool_calls=False)
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )


def parse_weather_result(result: Any) -> list[dict]:
    if isinstance(result, dict):
        result = result["messages"][-1].content

    match = re.search(r"```(?:json)?\s*(.*?)\s*```", result, re.DOTALL)
    if match:
        result = match.group(1)

    data = json.loads(result.strip())
    return data if isinstance(data, list) else [data]


async def fetch_weather_result(
    location: str,
    start_date: str,
    end_date: str,
    trip_days: int,
) -> list[dict]:
    agent = await get_weather_agent()
    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": get_prompt(location, start_date, end_date),
                }
            ]
        }
    )
    return parse_weather_result(result)[:trip_days]
