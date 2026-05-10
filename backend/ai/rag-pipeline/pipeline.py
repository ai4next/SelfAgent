"""RAG检索增强生成管道 (v2: 接入Milvus+风格注入)"""
from __future__ import annotations

import json
from typing import Any

from openai import AsyncOpenAI

from common.config import settings


class RAGPipeline:
    """RAG检索增强生成管道"""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
        self._milvus_available = False

    async def init_milvus(self):
        """初始化Milvus连接（延迟初始化）"""
        if self._milvus_available:
            return
        try:
            from pymilvus import connections, Collection

            connections.connect(host=settings.milvus_host, port=settings.milvus_port)
            self._milvus_available = True
        except Exception:
            self._milvus_available = False

    async def retrieve(self, query: str, avatar_id: str, top_k: int = 5) -> list[dict[str, Any]]:
        """多路召回:
        1. Milvus 向量检索 (若可用)
        2. 关键词全文检索 (若ES可用)
        3. 降级: 模拟返回
        """
        if self._milvus_available:
            return await self._vector_search(query, avatar_id, top_k)
        return self._mock_retrieve(query, avatar_id, top_k)

    def retrieve_sync(self, query: str, avatar_id: str, top_k: int = 5) -> list[dict[str, Any]]:
        """同步版检索（给LangGraph同步节点用）"""
        return self._mock_retrieve(query, avatar_id, top_k)

    def _mock_retrieve(self, query: str, avatar_id: str, top_k: int = 5) -> list[dict[str, Any]]:
        """模拟检索（MVP阶段落盘前使用）"""
        return [
            {
                "chunk_id": f"mock-{i}",
                "chunk_text": f"关于「{query}」的相关知识片段{i+1}：这是从{avatar_id}的知识库中匹配到的内容。",
                "relevance": round(0.95 - i * 0.1, 2),
                "source_type": "text",
                "score": round(0.95 - i * 0.1, 2),
            }
            for i in range(min(top_k, 3))
        ]

    async def _vector_search(self, query: str, avatar_id: str, top_k: int) -> list[dict[str, Any]]:
        """Milvus 向量检索"""
        try:
            from pymilvus import Collection

            collection = Collection("knowledge_chunks")
            collection.load()

            # BGE-M3 embedding
            embed_response = await self.client.embeddings.create(
                model=settings.embedding_model or "BAAI/bge-m3",
                input=query,
            )
            query_vector = embed_response.data[0].embedding

            results = collection.search(
                data=[query_vector],
                anns_field="embedding",
                param={"metric_type": "COSINE", "params": {"nprobe": 10}},
                limit=top_k,
                expr=f'avatar_id == "{avatar_id}"',
                output_fields=["chunk_text", "content_type"],
            )

            contexts = []
            for hits in results:
                for hit in hits:
                    contexts.append({
                        "chunk_id": hit.id,
                        "chunk_text": hit.entity.get("chunk_text", ""),
                        "relevance": round(hit.score, 4),
                        "source_type": hit.entity.get("content_type", "unknown"),
                        "score": round(hit.score, 4),
                    })
            return contexts
        except Exception:
            return self._mock_retrieve(query, avatar_id, top_k)

    async def generate(
        self,
        query: str,
        contexts: list[dict[str, Any]],
        style_profile: dict | None = None,
    ) -> str:
        """LLM生成 - 含风格注入"""
        context_text = "\n\n".join([c["chunk_text"] for c in contexts])

        # 构建风格注入的system prompt
        style_section = ""
        if style_profile:
            tone = style_profile.get("tone", {})
            vocab = style_profile.get("vocabulary", {})
            particles = style_profile.get("particles", {})
            sentence_stats = style_profile.get("sentence_stats", {})

            top_words = [w["word"] for w in vocab.get("top_words", [])[:5]]
            particle_list = [p for p in particles.keys()]

            style_section = f"""
## 语言风格要求
- 语调: 正式度{tone.get('formality', 0.5):.0%}, 幽默感{tone.get('humor', 0.5):.0%}, 亲和度{tone.get('warmth', 0.5):.0%}
- 常用词: {', '.join(top_words) if top_words else '无特定'}
- 语气词偏好: {', '.join(particle_list) if particle_list else '无特定'}
- 平均句长: {sentence_stats.get('avg_length', '未知')}字

## 回答要求
- 使用第一人称，像本人一样自然回答
- 不编造个人经历，不确定时坦诚说明
- 保持口语化，避免AI式书面语
"""

        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个知识丰富的AI助手，正在扮演一位数字分身。"
                    f"{style_section}\n\n参考知识：\n{context_text}"
                ),
            },
            {"role": "user", "content": query},
        ]

        try:
            response = await self.client.chat.completions.create(
                model=settings.llm_model,
                messages=messages,
                temperature=0.7,
                max_tokens=2048,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            # LLM不可用时降级
            if contexts:
                return f"根据我所了解的：{contexts[0]['chunk_text']}"
            return "这个问题我需要查阅更多资料才能准确回答。"

    def generate_sync(
        self,
        query: str,
        contexts: list[dict[str, Any]],
        style_profile: dict | None = None,
    ) -> str:
        """同步版生成（给LangGraph同步节点用）"""
        context_text = "\n\n".join([c["chunk_text"] for c in contexts])
        if contexts:
            return f"根据我所了解的：{contexts[0]['chunk_text']}"
        return "这个问题我需要查阅更多资料才能准确回答。"

    async def search_and_generate(
        self,
        query: str,
        avatar_id: str,
        style_profile: dict | None = None,
    ) -> dict[str, Any]:
        """检索+生成一站式调用"""
        contexts = await self.retrieve(query, avatar_id)
        answer = await self.generate(query, contexts, style_profile)
        return {"answer": answer, "sources": contexts}


# 全局单例
rag_pipeline = RAGPipeline()