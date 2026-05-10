"""内容采编服务 v2 - 完整处理管道: 上传→ASR→分块→索引"""
from __future__ import annotations

import hashlib
import uuid
from typing import Any, BinaryIO

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ai.inference-service.asr import asr_service
from ai.style-encoder.encoder import style_encoder
from common.exceptions.error import NotFoundError
from infrastructure.database.models import Avatar, ContentSource, KnowledgeChunk
from infrastructure.storage.minio import storage_service


class ContentService:
    """内容采编服务"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def upload_and_process(
        self,
        avatar_id: uuid.UUID,
        source_type: str,
        file_data: bytes,
        filename: str,
    ) -> dict[str, Any]:
        """上传并处理内容文件"""
        # 1. 保存到 MinIO
        object_path = await storage_service.build_path(str(avatar_id), filename, "raw")
        await storage_service.upload(
            "raw-content",
            object_path,
            file_data,
            content_type=self._guess_content_type(filename, source_type),
        )

        # 2. 创建内容源记录
        source = ContentSource(
            avatar_id=avatar_id,
            source_type=source_type,
            file_path=object_path,
            process_status="processing",
        )
        self.session.add(source)
        await self.session.flush()

        # 3. ASR转写（音频/视频）
        transcript_text = None
        if source_type in ("audio", "video"):
            asr_result = await asr_service.transcribe(file_data, source_type)
            transcript_text = asr_result.get("text", "")
            source.original_text = transcript_text
            source.duration_secs = int(asr_result.get("duration", 0))
            await self.session.flush()

        # 4. 文本分块 + 入库
        process_text = transcript_text or file_data.decode("utf-8", errors="ignore")
        chunks = await self._chunk_and_save(source, process_text)

        # 5. 更新统计
        source.process_status = "done"
        await self._update_avatar_stats(avatar_id, len(chunks), len(process_text))
        await self.session.flush()

        return {
            "source_id": str(source.id),
            "source_type": source_type,
            "chunks_count": len(chunks),
            "word_count": len(process_text),
            "duration_secs": source.duration_secs,
            "status": "done",
        }

    async def upload_text(self, avatar_id: uuid.UUID, text: str, title: str | None = None) -> dict[str, Any]:
        """直接上传文本内容"""
        source = ContentSource(
            avatar_id=avatar_id,
            source_type="text",
            original_text=text,
            word_count=len(text),
            process_status="processing",
        )
        self.session.add(source)
        await self.session.flush()

        chunks = await self._chunk_and_save(source, text)
        source.process_status = "done"
        await self._update_avatar_stats(avatar_id, len(chunks), len(text))
        await self.session.flush()

        return {
            "source_id": str(source.id),
            "source_type": "text",
            "chunks_count": len(chunks),
            "word_count": len(text),
            "status": "done",
        }

    async def import_url(self, avatar_id: uuid.UUID, url: str) -> dict[str, Any]:
        """从URL导入内容（公众号文章/网页）"""
        import httpx

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                html_text = resp.text
        except Exception as e:
            return {"status": "error", "message": f"URL访问失败: {str(e)}"}

        # 简易HTML清洗
        import re
        clean_text = re.sub(r"<[^>]+>", " ", html_text)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        return await self.upload_text(avatar_id, clean_text[:50000], title=url)

    async def rebuild_knowledge_base(self, avatar_id: uuid.UUID) -> dict[str, Any]:
        """重建知识库索引"""
        result = await self.session.execute(
            select(ContentSource).where(
                ContentSource.avatar_id == avatar_id,
                ContentSource.process_status == "done",
            )
        )
        sources = list(result.scalars().all())
        total_chunks = 0

        for source in sources:
            text = source.original_text
            if text:
                chunks = await self._chunk_and_save(source, text, rebuild=True)
                total_chunks += len(chunks)

        await self._update_avatar_stats(avatar_id, total_chunks)
        return {"total_sources": len(sources), "total_chunks": total_chunks}

    async def extract_style_profile(self, avatar_id: uuid.UUID) -> dict[str, Any]:
        """从知识库提取风格档案"""
        result = await self.session.execute(
            select(KnowledgeChunk)
            .where(KnowledgeChunk.avatar_id == avatar_id)
            .order_by(KnowledgeChunk.created_at.desc())
            .limit(100)
        )
        chunks = list(result.scalars().all())
        texts = [c.chunk_text for c in chunks if c.chunk_text]

        if not texts or sum(len(t) for t in texts) < 500:
            return {"status": "skipped", "message": "知识库内容不足(需至少500字)"}

        profile = style_encoder.extract_profile(texts)

        # 保存到avatar
        avatar = await self.session.get(Avatar, avatar_id)
        if avatar:
            avatar.style_profile = profile
            await self.session.flush()

        return {"status": "done", "profile": profile, "texts_analyzed": len(texts)}

    async def get_chunks_by_avatar(self, avatar_id: uuid.UUID, page: int = 1, size: int = 50) -> tuple[list[KnowledgeChunk], int]:
        """获取知识块列表"""
        result = await self.session.execute(
            select(KnowledgeChunk)
            .where(KnowledgeChunk.avatar_id == avatar_id)
            .order_by(KnowledgeChunk.created_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        chunks = list(result.scalars().all())
        return chunks, len(chunks)

    async def delete_source(self, source_id: uuid.UUID) -> None:
        """删除内容源及其知识块"""
        source = await self.session.get(ContentSource, source_id)
        if not source:
            raise NotFoundError("内容源不存在")

        # 删除关联知识块
        await self.session.execute(
            select(KnowledgeChunk).where(KnowledgeChunk.source_id == source_id)
        )
        await self.session.execute(
            KnowledgeChunk.__table__.delete().where(KnowledgeChunk.source_id == source_id)
        )
        await self.session.delete(source)
        await self.session.flush()

    async def _chunk_and_save(
        self,
        source: ContentSource,
        text: str,
        rebuild: bool = False,
    ) -> list[KnowledgeChunk]:
        """文本分块并存入知识库"""
        if rebuild:
            await self.session.execute(
                KnowledgeChunk.__table__.delete().where(KnowledgeChunk.source_id == source.id)
            )

        paragraphs = [p.strip() for p in text.replace("\n", " ").split("。") if p.strip()]
        chunks = []

        for i, para in enumerate(paragraphs):
            if len(para) < 10:
                continue
            chunk = KnowledgeChunk(
                avatar_id=source.avatar_id,
                source_id=source.id,
                chunk_index=i,
                chunk_text=para + ("。" if not para.endswith(("。", "！", "？", "!")) else ""),
                content_type=source.source_type,
            )
            chunks.append(chunk)

        if chunks:
            self.session.add_all(chunks)
            await self.session.flush()

        return chunks

    async def _update_avatar_stats(self, avatar_id: uuid.UUID, chunks_added: int = 0, text_len: int = 0) -> None:
        """更新分身知识库统计"""
        avatar = await self.session.get(Avatar, avatar_id)
        if not avatar:
            return

        stats = dict(avatar.knowledge_stats) if avatar.knowledge_stats else {}
        stats["total_chunks"] = (stats.get("total_chunks", 0) or 0) + chunks_added
        stats["total_tokens"] = (stats.get("total_tokens", 0) or 0) + text_len
        from datetime import datetime, timezone
        stats["last_updated"] = datetime.now(timezone.utc).isoformat()
        avatar.knowledge_stats = stats
        await self.session.flush()

    def _guess_content_type(self, filename: str, source_type: str) -> str:
        """猜测Content-Type"""
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        mapping = {
            "mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4",
            "mp4": "video/mp4", "mov": "video/quicktime",
            "pdf": "application/pdf", "doc": "application/msword",
            "txt": "text/plain", "md": "text/markdown",
        }
        return mapping.get(ext, "application/octet-stream")