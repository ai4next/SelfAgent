"""风格编码器 - 提取并编码个人语言风格"""
from __future__ import annotations

import json
import re
from collections import Counter
from typing import Any

import jieba


class StyleEncoder:
    """风格特征编码器"""

    def extract_profile(self, texts: list[str]) -> dict[str, Any]:
        """从文本列表中提取风格档案"""
        full_text = "\n".join(texts)
        words = list(jieba.cut(full_text))
        sentences = re.split(r"[。！？!?]", full_text)
        sentences = [s.strip() for s in sentences if s.strip()]

        profile = {
            "tone": self._detect_tone(texts),
            "sentence_stats": self._sentence_statistics(sentences),
            "vocabulary": self._vocabulary_features(words),
            "particles": self._particle_analysis(words),
            "word_count_total": len(words),
            "sentence_count_total": len(sentences),
        }
        return profile

    def _detect_tone(self, texts: list[str]) -> dict[str, float]:
        """检测语调特征"""
        full_text = "".join(texts)
        total = len(full_text)
        if total == 0:
            return {"formality": 0.5, "humor": 0.5, "warmth": 0.5}

        # 简单规则检测
        formal_markers = ["因此", "综上所述", "根据", "研究表明", "首先", "其次"]
        humor_markers = ["哈哈", "搞笑", "有趣", "开玩笑"]
        warmth_markers = ["亲", "亲爱的", "朋友", "你", "我们"]

        formality = sum(1 for m in formal_markers if m in full_text) / max(len(formal_markers), 1)
        humor = sum(1 for m in humor_markers if m in full_text) / max(len(humor_markers), 1)
        warmth = sum(1 for m in warmth_markers if m in full_text) / max(len(warmth_markers), 1)

        return {
            "formality": min(formality * 2, 1.0),
            "humor": min(humor * 2, 1.0),
            "warmth": min(warmth * 2, 1.0),
        }

    def _sentence_statistics(self, sentences: list[str]) -> dict[str, Any]:
        """句式统计"""
        if not sentences:
            return {"avg_length": 0, "short_pct": 0, "long_pct": 0}

        lengths = [len(s) for s in sentences]
        avg = sum(lengths) / len(lengths)
        short = sum(1 for l in lengths if l < 20) / len(lengths)
        long_ = sum(1 for l in lengths if l > 50) / len(lengths)

        return {
            "avg_length": round(avg, 1),
            "short_pct": round(short, 2),
            "long_pct": round(long_, 2),
            "max_length": max(lengths),
            "min_length": min(lengths),
        }

    def _vocabulary_features(self, words: list[str]) -> dict[str, Any]:
        """词汇特征"""
        filtered = [w for w in words if len(w) > 1]
        if not filtered:
            return {"top_words": [], "diversity": 0}

        counter = Counter(filtered)
        top_words = [{"word": w, "count": c} for w, c in counter.most_common(20)]
        diversity = len(counter) / len(filtered)

        return {"top_words": top_words, "diversity": round(diversity, 4)}

    def _particle_analysis(self, words: list[str]) -> dict[str, int]:
        """语气词分析"""
        particles = ["呢", "吧", "啊", "嘛", "哦", "呀", "哈", "嗯"]
        counts = {p: words.count(p) for p in particles}
        return {k: v for k, v in counts.items() if v > 0}


style_encoder = StyleEncoder()