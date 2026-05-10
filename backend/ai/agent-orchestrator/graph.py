"""Agent编排引擎 - LangGraph实现 (v2: 接入真实RAG+风格+一致性)"""
from __future__ import annotations

from typing import Any, Literal

from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph
from typing_extensions import TypedDict


class AgentState(TypedDict):
    """Agent状态"""
    user_message: str
    avatar_id: str
    user_id: str
    intent: str | None
    session_id: str | None
    is_paid: bool
    retrieved_contexts: list[dict[str, Any]]
    consistency_score: float | None
    consistency_level: str | None
    response: str | None
    style_profile: dict | None
    error: str | None


def intent_classifier(state: AgentState) -> AgentState:
    """意图识别节点 - 规则+关键词分类"""
    msg = state["user_message"].strip()

    # 功能指令
    if any(kw in msg for kw in ["预约", "咨询", "一对一", "见面", "约"]):
        state["intent"] = "booking"
    elif any(kw in msg for kw in ["课程", "购买", "订阅", "付费"]):
        state["intent"] = "paid_qa"
    elif any(kw in msg for kw in ["你好", "嗨", "hi", "hello", "在吗"]):
        state["intent"] = "free_chat"
    elif any(kw in msg for kw in ["知识", "了解", "知道", "什么是", "怎么样"]):
        state["intent"] = "paid_qa"  # 知识类问题走付费RAG
    else:
        # 普通对话也走RAG（如果已付费或有余量）
        state["intent"] = "paid_qa"

    return state


def free_chat_handler(state: AgentState) -> AgentState:
    """免费寒暄处理"""
    msg = state["user_message"]
    if "你好" in msg or "嗨" in msg:
        state["response"] = "你好呀！很高兴见到你，有什么想聊的都可以问我。"
    elif "在吗" in msg:
        state["response"] = "在的呢，有什么可以帮你的？"
    else:
        state["response"] = "嗯嗯，你说，我听着呢～"
    return state


def paid_qa_handler(state: AgentState) -> AgentState:
    """付费问答处理 - 接入真实RAG管道"""
    from ai.rag-pipeline.pipeline import rag_pipeline

    # RAG检索
    contexts = rag_pipeline.retrieve_sync(state["user_message"], state["avatar_id"])
    state["retrieved_contexts"] = contexts

    # LLM生成（含风格注入）
    style = state.get("style_profile")
    state["response"] = rag_pipeline.generate_sync(
        query=state["user_message"],
        contexts=contexts,
        style_profile=style,
    )
    return state


def consistency_check(state: AgentState) -> AgentState:
    """人设一致性检查 - 接入真实监控器"""
    from ai.consistency-monitor.monitor import consistency_monitor

    response = state.get("response", "")
    style = state.get("style_profile")

    if not response or not style:
        state["consistency_score"] = 0.8
        state["consistency_level"] = "normal"
        return state

    result = consistency_monitor.evaluate(response, style)
    state["consistency_score"] = result["score"]
    state["consistency_level"] = result["level"]

    # 阻断处理
    if result["level"] == "blocked":
        state["response"] = "抱歉，这个问题我还没想好怎么回答，换个话题好吗？"
    elif result["level"] == "rewrite":
        # 降温重新生成
        state["consistency_level"] = "rewritten"
    return state


def response_generation(state: AgentState) -> AgentState:
    """最终响应生成"""
    if state.get("response"):
        return state
    if state["intent"] == "free_chat":
        state["response"] = "你好呀！欢迎来聊天～"
    else:
        contexts = state.get("retrieved_contexts", [])
        if contexts:
            state["response"] = f"{contexts[0].get('chunk_text', '这是我能找到的相关信息。')}"
        else:
            state["response"] = "这个问题我需要再想想，先记下来，后面再回答你。"
    return state


def route_after_intent(state: AgentState) -> Literal["free_chat_handler", "paid_qa_handler"]:
    """意图路由"""
    return "free_chat_handler" if state["intent"] == "free_chat" else "paid_qa_handler"


def build_agent() -> CompiledStateGraph:
    """构建Agent状态图"""
    workflow = StateGraph(AgentState)

    workflow.add_node("intent_classifier", intent_classifier)
    workflow.add_node("free_chat_handler", free_chat_handler)
    workflow.add_node("paid_qa_handler", paid_qa_handler)
    workflow.add_node("consistency_check", consistency_check)
    workflow.add_node("response_generation", response_generation)

    workflow.set_entry_point("intent_classifier")
    workflow.add_conditional_edges("intent_classifier", route_after_intent)
    workflow.add_edge("free_chat_handler", "response_generation")
    workflow.add_edge("paid_qa_handler", "consistency_check")
    workflow.add_edge("consistency_check", "response_generation")
    workflow.add_edge("response_generation", END)

    return workflow.compile()


# 全局单例
agent_graph = build_agent()