"""内容采编API路由 - 上传/管理/重建"""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.session import get_session
from services.content_service.service import ContentService

router = APIRouter(prefix="/api/v1/avatars/{avatar_id}/content", tags=["内容采编"])


@router.post("/upload")
async def upload_content(
    avatar_id: uuid.UUID,
    file: UploadFile = File(...),
    source_type: str = Form("text"),
    session: AsyncSession = Depends(get_session),
):
    """上传内容文件（文本/音频/视频）"""
    service = ContentService(session)
    file_data = await file.read()
    result = await service.upload_and_process(avatar_id, source_type, file_data, file.filename or "unknown")
    return {"code": 0, "message": "success", "data": result}


@router.post("/text")
async def upload_text(
    avatar_id: uuid.UUID,
    text: str = Form(...),
    title: str | None = Form(None),
    session: AsyncSession = Depends(get_session),
):
    """直接上传文本内容"""
    service = ContentService(session)
    result = await service.upload_text(avatar_id, text, title)
    return {"code": 0, "message": "success", "data": result}


@router.post("/import-url")
async def import_url(
    avatar_id: uuid.UUID,
    url: str = Form(...),
    session: AsyncSession = Depends(get_session),
):
    """从URL导入内容"""
    service = ContentService(session)
    result = await service.import_url(avatar_id, url)
    return {"code": 0 if result.get("status") == "done" else 1001, "message": result.get("message", "success"), "data": result}


@router.get("/sources")
async def list_sources(avatar_id: uuid.UUID, session: AsyncSession = Depends(get_session)):
    """内容源列表"""
    from sqlalchemy import select
    from infrastructure.database.models import ContentSource

    result = await session.execute(
        select(ContentSource)
        .where(ContentSource.avatar_id == avatar_id)
        .order_by(ContentSource.created_at.desc())
    )
    sources = list(result.scalars().all())
    return {
        "code": 0,
        "message": "success",
        "data": [
            {
                "id": str(s.id),
                "source_type": s.source_type,
                "source_url": s.source_url,
                "word_count": s.word_count,
                "duration_secs": s.duration_secs,
                "process_status": s.process_status,
                "created_at": s.created_at.isoformat(),
            }
            for s in sources
        ],
    }


@router.delete("/sources/{source_id}")
async def delete_source(avatar_id: uuid.UUID, source_id: uuid.UUID, session: AsyncSession = Depends(get_session)):
    """删除内容源"""
    service = ContentService(session)
    await service.delete_source(source_id)
    return {"code": 0, "message": "success", "data": None}


@router.get("/chunks")
async def list_chunks(
    avatar_id: uuid.UUID,
    page: int = 1,
    size: int = 50,
    session: AsyncSession = Depends(get_session),
):
    """知识块列表"""
    service = ContentService(session)
    chunks, total = await service.get_chunks_by_avatar(avatar_id, page, size)
    return {
        "code": 0,
        "message": "success",
        "data": [
            {
                "id": str(c.id),
                "chunk_index": c.chunk_index,
                "chunk_text": c.chunk_text[:200],
                "content_type": c.content_type,
                "quality_score": c.quality_score,
                "usage_count": c.usage_count,
                "created_at": c.created_at.isoformat(),
            }
            for c in chunks
        ],
        "total": total,
    }


@router.post("/rebuild")
async def rebuild_knowledge_base(avatar_id: uuid.UUID, session: AsyncSession = Depends(get_session)):
    """重建知识库索引"""
    service = ContentService(session)
    result = await service.rebuild_knowledge_base(avatar_id)
    return {"code": 0, "message": "success", "data": result}


@router.post("/extract-style")
async def extract_style(avatar_id: uuid.UUID, session: AsyncSession = Depends(get_session)):
    """从知识库提取风格档案"""
    service = ContentService(session)
    result = await service.extract_style_profile(avatar_id)
    return {"code": 0, "message": "success", "data": result}