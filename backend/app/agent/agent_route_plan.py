import asyncio
import time
from datetime import datetime, timedelta

from langchain.agents import create_agent
from langchain_core.prompts import ChatPromptTemplate

from app.agent.llm import get_llm
from app.agent.route_plan_normalizer import parse_route_plan_result, normalize_route_plan_result
from app.core.logging import get_logger
from app.mcp.amap_client import get_amap_tools


logger = get_logger(__name__)


# 这个 system prompt 只负责定义 agent 的角色与底线要求。
# 具体的输入上下文和输出字段要求放在 user prompt 里，这样更容易维护。
SYSTEM_PROMPT = (
    "你是一个旅游路线规划助手。"
    "你需要根据用户已经选好的酒店和每天的景点，规划每天的真实出行路线。"
    "优先调用高德地图路线或距离相关工具获取真实路线信息，不要凭空编造距离、时长或路线。"
    "最终只返回 JSON，不要返回解释文字。"
)


def build_date_list(start_date: str, end_date: str, day_count: int) -> list[str]:
    """根据开始/结束日期生成每天的日期列表。"""
    if not start_date or not end_date:
        return [f"Day {index + 1}" for index in range(day_count)]

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        return [f"Day {index + 1}" for index in range(day_count)]

    total_days = (end - start).days + 1
    if total_days <= 0:
        total_days = day_count

    return [
        (start + timedelta(days=index)).strftime("%Y-%m-%d")
        for index in range(min(day_count, total_days))
    ]


def format_hotel_context(hotel: dict | None) -> str:
    """把酒店数据转成 prompt 中更容易被模型理解的文本。"""
    if not hotel:
        return "未选择酒店。"

    location = hotel.get("location") or {}
    return (
        f"酒店名称：{hotel.get('name', '未命名酒店')}\n"
        f"酒店地址：{hotel.get('address', '')}\n"
        f"酒店类型：{hotel.get('type', 'hotel')}\n"
        f"酒店坐标：longitude={location.get('longitude', '')}, latitude={location.get('latitude', '')}"
    )


def format_attractions_context(attractions: list[list[dict]] | None, dates: list[str]) -> str:
    """把按天分组的景点数据转成 prompt 文本。"""
    if not attractions:
        return "未选择景点。"

    lines: list[str] = []
    for day_index, day_items in enumerate(attractions):
        date_text = dates[day_index] if day_index < len(dates) else f"Day {day_index + 1}"
        lines.append(f"{date_text}:")

        if not day_items:
            lines.append("  - 无景点")
            continue

        for item_index, item in enumerate(day_items, start=1):
            location = item.get("location") or {}
            lines.append(
                f"  {item_index}. "
                f"name={item.get('name', '')}, "
                f"poi_id={item.get('poi_id', '')}, "
                f"address={item.get('address', '')}, "
                f"longitude={location.get('longitude', '')}, "
                f"latitude={location.get('latitude', '')}"
            )

    return "\n".join(lines)


def get_prompt(
    city: str,
    start_date: str,
    end_date: str,
    hotel: dict,
    attractions: list[list[dict]],
    transportation_preference: str = "driving",
) -> str:
    """
    构造给 route-plan agent 的 user prompt。

    这里明确约束了两件重要的事情：
    1. 输出天数必须等于输入 attractions 的外层数组长度。
    2. 必须返回前端渲染真实路线需要的 polyline。
    """
    day_count = len(attractions)
    dates = build_date_list(start_date, end_date, day_count)
    hotel_text = format_hotel_context(hotel)
    attractions_text = format_attractions_context(attractions, dates)

    prompt = ChatPromptTemplate.from_template(
        "请为以下旅游需求规划每天的真实路线：\n"
        "城市：{city}\n"
        "开始日期：{start_date}\n"
        "结束日期：{end_date}\n"
        "交通偏好：{transportation_preference}\n"
        "酒店信息：\n{hotel_text}\n"
        "每天选中的景点：\n{attractions_text}\n"
        "规划要求：\n"
        "1. attractions 外层数组有多少天，你就必须返回多少个 day 对象，不能少也不能多。\n"
        "2. 每一天都以酒店作为起点，默认也以酒店作为终点。\n"
        "3. 同一天景点要尽量减少绕路，给出合理顺序。\n"
        "4. 优先调用真实地图路线工具获取距离、时长和 polyline，不要凭空编造。\n"
        "5. 如果有多段路线，必须逐段规划，并把每一段写进 segments。\n"
        "6. nodes 的顺序必须和最终游玩顺序完全一致。\n"
        "7. segments 的顺序必须与 nodes 相邻节点一一对应。\n"
        "8. 如果工具返回了 polyline，必须原样返回给前端；如果工具确实没有返回，再写空字符串。\n"
        "9. 不要返回前端用不到的多余字段。\n"
        "请严格返回 JSON 数组，每一天一个对象，字段如下：\n"
        "day_index, date, route_summary, transportation_mode, total_distance, total_duration, nodes, segments\n"
        "字段说明：\n"
        "day_index 从 0 开始。\n"
        "date 为当天日期。\n"
        "route_summary 用一句话概括当天路线。\n"
        "transportation_mode 只能写 driving、walking、transit、mixed 之一。\n"
        "total_distance 必须返回数字，单位为米。\n"
        "total_duration 必须返回数字，单位为分钟。\n"
        "nodes 为数组，每个节点字段固定为：name, node_type, address, location。\n"
        "node_type 只能写 hotel、attraction、meal。\n"
        "location 必须是对象格式：{{\"longitude\": 数字, \"latitude\": 数字}}。\n"
        "segments 为数组，每个分段字段固定为：mode, distance, duration, polyline。\n"
        "segments 中的 distance 必须返回数字，单位为米。\n"
        "segments 中的 duration 必须返回数字，单位为分钟。\n"
        "segments 中的 polyline 必须返回字符串，供前端地图直接绘制真实路线。\n"
        "不要输出 markdown 代码块，不要输出任何额外说明。"
    )
    return prompt.format(
        city=city,
        start_date=start_date,
        end_date=end_date,
        transportation_preference=transportation_preference,
        hotel_text=hotel_text,
        attractions_text=attractions_text,
    )


async def get_route_plan_agent():
    """初始化路线规划 agent。"""
    tools = await get_amap_tools()
    model = get_llm().bind(parallel_tool_calls=False)
    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )



async def fetch_route_plan_result(
    city: str,
    start_date: str,
    end_date: str,
    attractions: list[list[dict]],
    hotel: dict,
    transportation_preference: str = "driving",
) -> list[dict]:
    """对外暴露的主函数：调用 agent，解析结果，再标准化输出。"""
    agent = await get_route_plan_agent()
    payload = {
        "messages": [
            {
                "role": "user",
                "content": get_prompt(
                    city=city,
                    start_date=start_date,
                    end_date=end_date,
                    hotel=hotel,
                    attractions=attractions,
                    transportation_preference=transportation_preference,
                ),
            }
        ]
    }

    started_at = time.perf_counter()
    try:
        result = await agent.ainvoke(payload)
    except Exception as exc:
        if "CUQPS_HAS_EXCEEDED_THE_LIMIT" not in str(exc):
            elapsed_ms = int((time.perf_counter() - started_at) * 1000)
            logger.exception("route agent failed city=%s elapsed_ms=%s", city, elapsed_ms)
            raise
        await asyncio.sleep(2)
        result = await agent.ainvoke(payload)

    parsed = parse_route_plan_result(result)
    normalized = normalize_route_plan_result(parsed)
    elapsed_ms = int((time.perf_counter() - started_at) * 1000)
    logger.info("route agent completed city=%s days=%s elapsed_ms=%s", city, len(normalized), elapsed_ms)
    return normalized
