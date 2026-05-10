"""对话API路由 - v2: 接入RAG+Redis会话+参数校验"""
from __future__ import annotations

import json
from uuid import UUID

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, WebSocketException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai.agent-orchestrator.graph import AgentState, agent_graph
from infrastructure.cache.redis import redis_client
from infrastructure.database.models import Avatar, Conversation
from infrastructure.database.session import get_session

router = APIRouter(prefix="/api/v1/conversations", tags=["对话服务"])


class ConnectionManager:
    """WebSocket连接管理"""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, session_id: str, ws: WebSocket):
        await ws.accept()
        self.active_connections[session_id] = ws

    def disconnect(self, session_id: str):
        self.active_connections.pop(session_id, None)

    async def send_json(self, session_id: str, data: dict):
        ws = self.active_connections.get(session_id)
        if ws:
            try:
                await ws.send_json(data)
            except Exception:
                self.disconnect(session_id)


manager = ConnectionManager()


async def validate_session_params(
    avatar_id: str = Query(...),
    user_id: str = Query(...),
    token: str = Query(""),
) -> tuple[str, str]:
    """验证WebSocket连接参数"""
    if not avatar_id or not user_id:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION, reason="缺少必要参数")
    try:
        UUID(avatar_id)
        UUID(user_id)
    except ValueError:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION, reason="参数格式无效")
    return avatar_id, user_id


async def get_avatar_profile(avatar_id: str) -> dict | None:
    """获取分身风格档案（Redis缓存）"""
    cache_key = f"avatar:profile:{avatar_id}"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached) if isinstance(cached, str) else cached
    return None


@router.websocket("/ws/{session_id}")
async def chat_websocket(
    ws: WebSocket,
    session_id: str,
    avatar_id: str = Query(...),
    user_id: str = Query(...),
    token: str = Query(""),
):
    """WebSocket实时对话"""
    avatar_id, user_id = await validate_session_params(avatar_id, user_id, token)
    await manager.connect(session_id, ws)

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            msg_type = msg.get("type", "")

            if msg_type == "ping":
                await ws.send_json({"type": "pong"})
                continue

            if msg_type == "stop":
                await ws.send_json({"type": "stopped", "payload": {"message_id": msg.get("message_id", "")}})
                continue

            if msg_type == "message":
                user_text = msg.get("payload", {}).get("text", "")
                message_id = msg.get("payload", {}).get("message_id", "")

                if not user_text.strip():
                    await ws.send_json({"type": "error", "payload": {"code": "EMPTY_MESSAGE", "message": "消息不能为空"}})
                    continue

                # 发送thinking状态
                await ws.send_json({
                    "type": "thinking",
                    "payload": {"status": "思考中...", "message_id": message_id},
                })

                # 获取风格档案
                style_profile = await get_avatar_profile(avatar_id)

                # 查询免费额度
                quota_key = f"quota:daily:{user_id}:{avatar_id}"
                daily_used = await redis_client.get(quota_key)
                daily_used = int(daily_used) if daily_used else 0
                is_paid_user = daily_used < 3  # 前3次免费

                # 构建Agent状态
                state: AgentState = {
                    "user_message": user_text,
                    "avatar_id": avatar_id,
                    "user_id": user_id,
                    "intent": None,
                    "session_id": session_id,
                    "is_paid": is_paid_user,
                    "retrieved_contexts": [],
                    "consistency_score": None,
                    "consistency_level": None,
                    "response": None,
                    "style_profile": style_profile,
                    "error": None,
                }

                # 运行Agent
                result = agent_graph.invoke(state)
                response_text = result.get("response", "抱歉，我暂时无法回答。")
                intent = result.get("intent", "unknown")
                consistency_score = result.get("consistency_score")

                # 流式模拟（先发完整token，后续升级为真实流式）
                await ws.send_json({
                    "type": "token",
                    "payload": {"token": response_text, "index": 0, "message_id": message_id},
                })

                # 发送完成消息
                await ws.send_json({
                    "type": "complete",
                    "payload": {
                        "message_id": message_id,
                        "full_text": response_text,
                        "metadata": {
                            "intent": intent,
                            "consistency_score": consistency_score,
                            "is_paid": is_paid_user,
                            "quota_remaining": max(0, 3 - daily_used - 1),
                        },
                    },
                })

                # 更新免费额度计数
                if not is_paid_user:
                    await redis_client.incr(quota_key)
                    await redis_client.expire(quota_key, 86400)  # 24h过期

    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        try:
            await ws.send_json({"type": "error", "payload": {"code": "INTERNAL_ERROR", "message": "服务内部错误"}})
        except Exception:
            pass
        manager.disconnect(session_id)


@router.get("/sessions/{session_id}")
async def get_session_history(session_id: str, session: AsyncSession = Depends(get_session)):
    """获取会话历史"""
    result = await session.execute(
        select(Conversation)
        .where(Conversation.session_id == session_id)
        .order_by(Conversation.created_at)
    )
    conversations = result.scalars().all()
    return {
        "code": 0,
        "message": "success",
        "data": [
            {
                "id": str(c.id),
                "user_message": c.user_message,
                "ai_response": c.ai_response,
                "intent": c.intent,
                "is_paid": c.is_paid,
                "consistency_score": c.consistency_score,
                "user_rating": c.user_rating,
                "created_at": c.created_at.isoformat(),
            }
            for c in conversations
        ],
    }


@router.post("/sessions/{session_id}/messages")
async def send_message(
    session_id: str,
    avatar_id: str,
    user_id: str,
    text: str,
    session: AsyncSession = Depends(get_session),
):
    """HTTP版发送消息"""
    if not text.strip():
        return {"code": 1001, "message": "消息不能为空", "data": None}

    style_profile = None
    avatar_obj = await session.get(Avatar, UUID(avatar_id))
    if avatar_obj:
        style_profile = avatar_obj.style_profile

    state: AgentState = {
        "user_message": text,
        "avatar_id": avatar_id,
        "user_id": user_id,
        "intent": None,
        "session_id": session_id,
        "is_paid": False,
        "retrieved_contexts": [],
        "consistency_score": None,
        "consistency_level": None,
        "response": None,
        "style_profile": style_profile,
        "error": None,
    }

    result = agent_graph.invoke(state)

    # 保存对话
    conv = Conversation(
        avatar_id=UUID(avatar_id),
        user_id=UUID(user_id),
        session_id=session_id,
        user_message=text,
        ai_response=result.get("response"),
        intent=result.get("intent"),
        retrieval_used=bool(result.get("retrieved_contexts")),
        consistency_score=result.get("consistency_score"),
    )
    session.add(conv)
    await session.flush()

    return {
        "code": 0,
        "message": "success",
        "data": {
            "response": result.get("response"),
            "intent": result.get("intent"),
            "consistency_score": result.get("consistency_score"),
        },
    }


@router.post("/messages/{message_id}/rate")
async def rate_message(
    message_id: UUID,
    rating: int,
    feedback: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    """评价回复"""
    if rating < 1 or rating > 5:
        return {"code": 1001, "message": "评分必须在1-5之间", "data": None}

    conv = await session.get(Conversation, message_id)
    if not conv:
        return {"code": 404, "message": "消息不存在", "data": None}

    conv.user_rating = rating
    conv.user_feedback = feedback
    await session.flush()

    return {"code": 0, "message": "success", "data": {"id": str(message_id), "rating": rating}}