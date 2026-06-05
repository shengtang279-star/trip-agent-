import os
from pathlib import Path
from typing import Optional, TypedDict
import json
import re
import time
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END, StateGraph
from app.agent.agent_attractions import fetch_attractions_result
from app.agent.agent_hotel import fetch_hotel_result
from app.agent.agent_weather import fetch_weather_result
from app.agent.llm import get_llm
from app.agent.trip_plan_builder import build_trip_plan_response
from app.agent.trip_prompt_context import build_draft_itinerary_payload, extract_message_content
from app.core.logging import get_logger
from app.agent.prompt import generate_prompt
from app.mcp.client import get_mcp_tool
from app.schemas.datatype import TripPlan, TripPlanRes


# 手动读取项目根目录下的 .env 文件。
# 这里没有额外引入配置类，而是直接把 .env 中的键值灌入当前 Python 进程，
# 让本文件中初始化 LLM 和 MCP 时都能直接通过 os.getenv 读取配置。
def _load_env_file():
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'").strip('"'))


_load_env_file()


logger = get_logger(__name__)
_mcp_tool = None


def call_mcp_tool(tool_name: str, arguments: dict) -> dict:
    global _mcp_tool
    if _mcp_tool is None:
        # MCP startup may require external credentials, so initialize it only
        # when this helper is actually used by the planning workflow.
        _mcp_tool = get_mcp_tool()

    return _mcp_tool.run({
        "action": "call_tool",
        "tool_name": tool_name,
        "arguments": arguments,
    })


# LangGraph 在节点之间流转的状态结构。
# 这里不是前后端接口模型，而是“工作流运行过程中的上下文容器”。
# 每个节点都从这里读取自己需要的数据，并把处理结果写回这里。
class PlannerState(TypedDict, total=False):
    request: TripPlan
    weather_raw: dict
    attractions_raw: list
    hotels_raw: list
    itinerary_draft: str
    parsed_plan: dict
    final_plan: TripPlanRes
    errors: list[str]


class LLMTravelAgent:
    def __init__(self, trip_plan: TripPlan):
        # 从环境变量中读取大模型配置。
        # 初始化 LangChain 的聊天模型封装。
        # 后面 draft_itinerary 节点会使用这个模型生成文本版行程草稿。
        # Keep provider setup centralized so workflow code does not duplicate
        # model, endpoint, and future timeout/retry configuration.
        self.model = get_llm()

        # Prompt 模板单独维护在 app/agent/prompt.py 中，这里只负责加载。
        self.prompt: ChatPromptTemplate = generate_prompt()

        # 初始化工作流的初始状态。
        # request 是用户输入，其余字段会在各节点中逐步填充。
        self.state: PlannerState = {
            "request": trip_plan,
            "weather_raw": [],
            "attractions_raw": [],
            "hotels_raw": [],
            "itinerary_draft": "",
            "parsed_plan": {},
            "errors": [],
        }
        self.graph = self._build_graph()


    def _build_graph(self):
        # 创建 LangGraph 状态图。
        # 当前流程是固定串行流程：
        # 输入校验 -> 查天气 -> 查景点 -> 查酒店 -> 生成草稿 -> 解析草稿 -> 组装最终结果
        graph = StateGraph(PlannerState)
        graph.add_node("validate_input", self.validate_input)
        graph.add_node("fetch_weather", self.fetch_weather)
        graph.add_node("fetch_attractions", self.fetch_attractions)
        graph.add_node("fetch_hotels", self.fetch_hotels)
        graph.add_node("draft_itinerary", self.draft_itinerary)
        graph.add_node("parse_itinerary", self.parse_itinerary)
        graph.add_node("finalize_plan", self.finalize_plan)
        graph.set_entry_point("validate_input")
        graph.add_edge("validate_input", "fetch_weather")
        graph.add_edge("fetch_weather", "fetch_attractions")
        graph.add_edge("fetch_attractions", "fetch_hotels")
        graph.add_edge("fetch_hotels", "draft_itinerary")
        graph.add_edge("draft_itinerary", "parse_itinerary")
        graph.add_edge("parse_itinerary", "finalize_plan")
        graph.add_edge("finalize_plan", END)
        return graph.compile()

    def validate_input(self, state: PlannerState):
        # 输入校验节点。
        # 这里只负责把错误收集到 errors 中，不直接抛异常，
        # 这样后续可以更灵活地扩展统一错误处理。
        request = state["request"]
        errors = list(state.get("errors", []))

        if not request.destination:
            errors.append("destination is required")
        if not request.startDate:
            errors.append("startDate is required")
        if not request.endDate:
            errors.append("endDate is required")
        if request.tripDays <= 0:
            errors.append("tripDays must be greater than 0")
        if request.startDate and request.endDate and request.startDate > request.endDate:
            errors.append("endDate cannot be earlier than startDate")

        return {"errors": errors}

    # MCP 当前返回的是字符串，不是已经解析好的 Python 字典。
    # 这个函数负责从字符串中提取 JSON 片段，再通过 json.loads 转成 dict。
    def parse_mcp_result(self, result: str) -> dict:
        match = re.search(r"\{.*\}", result, re.DOTALL)
        if not match:
            return {}
        return json.loads(match.group())

    async def fetch_weather(self, state: PlannerState):
        # 天气查询节点：
        # 1. 从 request 中取出 destination
        # 2. 调用高德 MCP 的 maps_weather 工具
        # 3. 把字符串返回值解析成字典
        # 4. 把解析后的天气原始结果写回 weather_raw
        city = state["request"].destination
        trip_days = state["request"].tripDays
        start_date = state["request"].startDate
        end_date = state["request"].endDate
        weather_raw = await fetch_weather_result(city, start_date, end_date, trip_days)
        return {"weather_raw": weather_raw}

    async def fetch_attractions(self, state: PlannerState):
        # 景点节点。
        # 当前先写死一组模拟数据，目的是先把主流程跑通。
        # 后面可以替换为真实的 MCP POI 查询结果。
        request = state["request"]
        attractions_data = await fetch_attractions_result(
            location=request.destination,
            preferences=request.preferences,
            day_count=request.tripDays,
        )
        return {"attractions_raw": attractions_data}

    async def fetch_hotels(self, state: PlannerState):
        # 酒店节点。
        # 当前同样是返回模拟数据，后续可以替换成真实酒店/POI 查询逻辑。
        request = state["request"]
        hotels_data = await fetch_hotel_result(
            location=request.destination,
            accommodation=request.accommodation,
            limit=3,
            attractions_context=state.get("attractions_raw", []),
        )
        return {"hotels_raw": hotels_data}

    async def draft_itinerary(self, state: PlannerState):
        # LLM generation stays here; prompt payload construction is pure and
        # tested in trip_prompt_context.py.
        request = state["request"]
        chain = self.prompt | self.model
        payload = build_draft_itinerary_payload(request, state)
        started_at = time.perf_counter()
        try:
            result = await chain.ainvoke(payload)
        except Exception:
            elapsed_ms = int((time.perf_counter() - started_at) * 1000)
            logger.exception("trip draft llm failed destination=%s elapsed_ms=%s", request.destination, elapsed_ms)
            raise

        elapsed_ms = int((time.perf_counter() - started_at) * 1000)
        logger.info("trip draft llm completed destination=%s elapsed_ms=%s", request.destination, elapsed_ms)
        return {"itinerary_draft": extract_message_content(result)}

    def parse_itinerary(self, state: PlannerState):
        # 草稿解析节点。
        # 当前实现很轻，只是把模型草稿原样塞到 parsed_plan 中。
        draft = state.get("itinerary_draft", "")
        return {"parsed_plan": {"overall_suggestions": draft}}

    def finalize_plan(self, state: PlannerState):
        # This node only bridges LangGraph state to the deterministic builder;
        # LLM/MCP calls are already finished before this point.
        request: TripPlan = state["request"]
        final_plan = build_trip_plan_response(
            request=request,
            weather_raw=state.get("weather_raw", []),
            hotels_raw=state.get("hotels_raw", []),
            attractions_raw=state.get("attractions_raw", []),
            parsed_plan=state.get("parsed_plan", {}),
        )
        return {"final_plan": final_plan}


    async def run(self) -> Optional[TripPlanRes]:
        # LangGraph 的统一异步入口。
        # 执行完整工作流后，从最终状态中取出 final_plan 返回。
        result = await self.graph.ainvoke(self.state)
        return result.get("final_plan") if result else None
