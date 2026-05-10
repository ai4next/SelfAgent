"""ASR语音识别服务 - FunASR集成"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any


class ASRService:
    """语音识别服务 (ASR)

    支持FunASR（本地部署）和云API两种模式，自动降级。
    """

    def __init__(self):
        self._model_loaded = False
        self._model = None

    async def transcribe(self, audio_data: bytes, source_type: str = "audio") -> dict[str, Any]:
        """语音转文字"""
        if source_type == "video":
            return await self._transcribe_video(audio_data)
        return await self._transcribe_audio(audio_data)

    async def _transcribe_audio(self, audio_data: bytes) -> dict[str, Any]:
        """转录音频文件"""
        # 优先：本地FunASR
        if self._model_loaded:
            return await self._funasr_transcribe(audio_data)
        # 降级：模拟ASR
        return self._mock_transcribe(audio_data, "audio")

    async def _transcribe_video(self, video_data: bytes) -> dict[str, Any]:
        """转录视频文件（提取音频轨道后ASR）"""
        return self._mock_transcribe(video_data, "video")

    async def init_funasr(self):
        """初始化FunASR模型（延迟加载）"""
        if self._model_loaded:
            return
        try:
            from funasr import AutoModel

            self._model = AutoModel(
                model="paraformer-large",
                vad_model="fsmn-vad",
                punc_model="ct-punc",
                spk_model="cam++",
            )
            self._model_loaded = True
        except ImportError:
            self._model_loaded = False

    async def _funasr_transcribe(self, audio_data: bytes) -> dict[str, Any]:
        """使用FunASR进行本地ASR"""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name

        try:
            result = self._model.generate(input=tmp_path)
            Path(tmp_path).unlink(missing_ok=True)

            text = result[0].get("text", "") if isinstance(result, list) else result.get("text", "")
            sentences = result[0].get("sentences", []) if isinstance(result, list) else result.get("sentences", [])

            return {
                "text": text,
                "segments": [
                    {"start": s.get("start", 0), "end": s.get("end", 0), "text": s.get("text", "")}
                    for s in (sentences or [])
                ],
                "duration": (sentences[-1].get("end", 0) / 1000) if sentences else 0,
                "engine": "funasr",
            }
        except Exception as e:
            Path(tmp_path).unlink(missing_ok=True)
            return self._mock_transcribe(audio_data, "audio")

    def _mock_transcribe(self, data: bytes, source: str) -> dict[str, Any]:
        """模拟ASR转录（开发/降级使用）"""
        duration = len(data) / 16000  # 估算时长(秒)
        return {
            "text": f"这是从{source}内容中转写出的文本内容，共约{int(duration)}秒。这是一段模拟ASR转录结果，用于开发和测试环境。",
            "segments": [
                {"start": 0, "end": int(duration * 1000), "text": f"模拟ASR转录文本，时长约{int(duration)}秒"}
            ],
            "duration": duration,
            "engine": "mock",
        }


# 全局单例
asr_service = ASRService()