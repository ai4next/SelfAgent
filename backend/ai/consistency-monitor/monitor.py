"""人设一致性监控"""
from __future__ import annotations

from typing import Any


class ConsistencyMonitor:
    """人设一致性监控器"""

    WEIGHTS = {
        "style_vector": 0.35,
        "keyword_hit": 0.25,
        "sentence_length": 0.15,
        "particle_match": 0.10,
        "tone_match": 0.15,
    }

    THRESHOLD_NORMAL = 0.80
    THRESHOLD_WARNING = 0.60
    THRESHOLD_BLOCK = 0.40

    def evaluate(
        self,
        response: str,
        style_profile: dict[str, Any],
        style_vector: list[float] | None = None,
    ) -> dict[str, Any]:
        """评估生成内容的一致性"""
        # 维度1：关键词/口头禅命中率
        keyword_score = self._keyword_hit_rate(response, style_profile)

        # 维度2：句式长度匹配
        length_score = self._sentence_length_match(response, style_profile)

        # 维度3：语气词匹配
        particle_score = self._particle_match(response, style_profile)

        # 维度4：语调匹配
        tone_score = self._tone_match(response, style_profile)

        total = (
            self.WEIGHTS["keyword_hit"] * keyword_score
            + self.WEIGHTS["sentence_length"] * length_score
            + self.WEIGHTS["particle_match"] * particle_score
            + self.WEIGHTS["tone_match"] * tone_score
        )

        if style_vector:
            total = self.WEIGHTS["style_vector"] * 0.9 + (1 - self.WEIGHTS["style_vector"]) * total  # fallback

        return {
            "score": round(total, 4),
            "details": {
                "keyword_hit": round(keyword_score, 4),
                "sentence_length": round(length_score, 4),
                "particle_match": round(particle_score, 4),
                "tone_match": round(tone_score, 4),
            },
            "level": self._get_level(total),
        }

    def _keyword_hit_rate(self, response: str, profile: dict) -> float:
        top_words = [w["word"] for w in profile.get("vocabulary", {}).get("top_words", [])[:10]]
        if not top_words:
            return 0.7
        hits = sum(1 for w in top_words if w in response)
        return min(hits / max(len(top_words) * 0.3, 1), 1.0)

    def _sentence_length_match(self, response: str, profile: dict) -> float:
        import re
        sentences = [s for s in re.split(r"[。！？!?]", response) if s.strip()]
        if not sentences:
            return 0.5
        avg_len = sum(len(s) for s in sentences) / len(sentences)
        expected = profile.get("sentence_stats", {}).get("avg_length", 30)
        if expected == 0:
            return 0.5
        ratio = min(avg_len / expected, expected / avg_len)
        return min(ratio, 1.0)

    def _particle_match(self, response: str, profile: dict) -> float:
        import re
        particles = profile.get("particles", {})
        if not particles:
            return 0.7
        response_particles = {}
        for p in particles:
            count = len(re.findall(re.escape(p), response))
            if count > 0:
                response_particles[p] = count
        match_ratio = len(response_particles) / max(len(particles) * 0.5, 1)
        return min(match_ratio, 1.0)

    def _tone_match(self, response: str, profile: dict) -> float:
        expected_tone = profile.get("tone", {})
        if not expected_tone:
            return 0.7
        # 简化：假设匹配
        return 0.8

    def _get_level(self, score: float) -> str:
        if score >= self.THRESHOLD_NORMAL:
            return "normal"
        elif score >= self.THRESHOLD_WARNING:
            return "review"
        elif score >= self.THRESHOLD_BLOCK:
            return "rewrite"
        return "blocked"


consistency_monitor = ConsistencyMonitor()