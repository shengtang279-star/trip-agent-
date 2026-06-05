from typing import TypedDict

from langgraph.graph import END, StateGraph

from app.rag.retriever import retrieve_documents


class RagState(TypedDict, total=False):
    # LangGraph 在节点之间传递的共享状态。
    conversation_id: str
    question: str
    context: dict
    summary: str
    recent_messages: list[dict]
    retrieved_docs: list[dict]
    references: list[str]
    prompt: str


class RagGraphRunner:
    def __init__(self) -> None:
        self.graph = self._build_graph()

    def _build_graph(self):
        # 这里保持一个很小的图：解析 -> 检索 -> 组装 prompt。
        graph = StateGraph(RagState)
        graph.add_node("parse_request", self.parse_request)
        graph.add_node("retrieve_documents", self.retrieve_documents)
        graph.add_node("build_prompt", self.build_prompt)
        graph.set_entry_point("parse_request")
        graph.add_edge("parse_request", "retrieve_documents")
        graph.add_edge("retrieve_documents", "build_prompt")
        graph.add_edge("build_prompt", END)
        return graph.compile()

    def parse_request(self, state: RagState) -> RagState:
        # 只做输入归一化，不做复杂业务逻辑。
        context = state.get("context", {}) or {}
        return {
            "question": state.get("question", "").strip(),
            "context": context,
            "summary": state.get("summary", "").strip(),
            "recent_messages": state.get("recent_messages", []),
        }

    def retrieve_documents(self, state: RagState) -> RagState:
        # 根据问题和上下文，从本地知识文件里取相关片段。
        docs = retrieve_documents(
            question=state.get("question", ""),
            context=state.get("context", {}),
        )
        return {
            "retrieved_docs": docs,
            "references": [doc["ref"] for doc in docs],
        }

    def build_prompt(self, state: RagState) -> RagState:
        # 把问题、历史摘要、最近消息、检索结果拼成最终提示词。
        context = state.get("context", {})
        recent_messages = state.get("recent_messages", [])
        retrieved_docs = state.get("retrieved_docs", [])

        recent_text = "\n".join(
            f"{item.get('role', 'user')}: {item.get('content', '')}"
            for item in recent_messages
        )

        docs_text = "\n\n".join(
            f"[{doc['ref']}]\n{doc['content']}"
            for doc in retrieved_docs
        )

        prompt = f"""
你是旅行规划前问答助手。你的职责是：
1. 根据用户问题给出清晰、可执行、简洁的建议。
2. 只做规划前建议，不要假装提供实时景点、酒店价格或路线结果。
3. 如果上下文不足，要在回答里明确提醒用户补充城市、天数、预算、人群或偏好。
4. 用中文回答。

当前问题：
{state.get("question", "")}

当前表单上下文：
{context}

会话历史摘要：
{state.get("summary", "") or "无"}

最近消息：
{recent_text or "无"}

检索到的知识：
{docs_text or "无"}

请直接输出最终回答，不要输出 JSON，不要输出多余标题。
""".strip()

        return {"prompt": prompt}

    async def run(self, state: RagState) -> RagState:
        return await self.graph.ainvoke(state)
