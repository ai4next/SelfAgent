"""风格编码器测试"""
from __future__ import annotations

from ai.style-encoder.encoder import style_encoder


def test_extract_profile():
    """测试风格档案提取"""
    texts = [
        "我跟你说，故宫真的特别值得去！带朋友去了好几次，每次都有新发现。",
        "你知道吗，故宫的每个角落都有故事。下次来北京一定要找我！",
        "其实吧，故宫最美的时候是下雪天，那个美呀，真的无法形容。",
    ]
    profile = style_encoder.extract_profile(texts)

    assert "tone" in profile
    assert "sentence_stats" in profile
    assert "vocabulary" in profile
    assert "particles" in profile
    assert profile["word_count_total"] > 0
    assert profile["sentence_count_total"] > 0


def test_tone_detection():
    """测试语调检测"""
    informal = ["我跟你说，真的特别好！哈哈，太有意思了。"]
    tone = style_encoder._detect_tone(informal)
    assert "formality" in tone
    assert "humor" in tone
    assert "warmth" in tone
    assert 0 <= tone["formality"] <= 1
    assert 0 <= tone["humor"] <= 1
    assert 0 <= tone["warmth"] <= 1


def test_sentence_statistics():
    """测试句式统计"""
    sentences = ["今天天气真好。", "我们去故宫吧！", "你知道故宫的来历吗？"]
    stats = style_encoder._sentence_statistics(sentences)
    assert stats["avg_length"] > 0
    assert 0 <= stats["short_pct"] <= 1
    assert 0 <= stats["long_pct"] <= 1


def test_vocabulary_features():
    """测试词汇特征"""
    words = ["我", "跟", "你", "说", "故宫", "真的", "特别", "好", "故宫", "真的"]
    vocab = style_encoder._vocabulary_features(words)
    assert len(vocab["top_words"]) > 0
    assert 0 < vocab["diversity"] <= 1


def test_empty_text():
    """测试空文本处理"""
    profile = style_encoder.extract_profile([])
    assert profile["sentence_stats"]["avg_length"] == 0
    assert profile["word_count_total"] == 0


def test_particle_analysis():
    """测试语气词分析"""
    words = list("你好呢？这个不错吧？好的啊！")
    particles = style_encoder._particle_analysis(words)
    assert isinstance(particles, dict)
    # 中文语气词分析依赖分词，至少返回空字典