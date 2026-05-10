"""一致性监控器测试"""
from __future__ import annotations

from ai.consistency-monitor.monitor import ConsistencyMonitor

monitor = ConsistencyMonitor()

SAMPLE_STYLE = {
    "tone": {"formality": 0.3, "humor": 0.6, "warmth": 0.8},
    "sentence_stats": {"avg_length": 25.0, "short_pct": 0.4, "long_pct": 0.2},
    "vocabulary": {
        "top_words": [
            {"word": "我跟你说", "count": 20},
            {"word": "故宫", "count": 15},
            {"word": "真的", "count": 12},
            {"word": "特别", "count": 10},
            {"word": "朋友", "count": 8},
        ],
        "diversity": 0.3,
    },
    "particles": {"呢": 5, "吧": 3, "啊": 2, "嘛": 1},
    "word_count_total": 5000,
    "sentence_count_total": 200,
}


def test_keyword_hit():
    """测试关键词命中率"""
    result = monitor.evaluate("我跟你说，故宫真的特别值得去，带朋友去看了都说好！", SAMPLE_STYLE)
    assert result["score"] >= 0.70, f"Expected >= 0.70, got {result['score']}"
    assert result["level"] in ("normal", "review")


def test_poor_consistency():
    """测试低一致性——完全不匹配的文本"""
    result = monitor.evaluate(
        "综上所述，根据最新的研究表明，该领域的范式正在发生深刻的转变。因此，我们必须从多维度重新审视这一议题。",
        SAMPLE_STYLE,
    )
    assert result["score"] < 0.80, f"Expected < 0.80, got {result['score']}"
    assert result["level"] in ("review", "rewrite", "blocked")


def test_level_thresholds():
    """测试分级阈值"""
    # 极高分
    exact_match = "我跟你说，故宫真的特别值得去！"
    r1 = monitor.evaluate(exact_match, SAMPLE_STYLE)
    assert r1["level"] in ("normal", "review")

    # 极低分
    r3 = monitor.evaluate("量子力学是研究微观粒子运动规律的物理学分支。", SAMPLE_STYLE)
    assert r3["level"] in ("review", "rewrite", "blocked")


def test_empty_style():
    """测试空风格档案降级"""
    result = monitor.evaluate("测试文本", {})
    assert result["score"] >= 0.5
    assert result["level"] in ("normal", "review")