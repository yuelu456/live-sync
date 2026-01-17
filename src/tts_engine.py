"""
TTS Engine - Edge-TTS 语音引擎封装
支持中文语音合成，使用微软 Azure TTS 服务
"""
import asyncio
import os
import logging
from typing import Optional

try:
    import edge_tts
except ImportError:
    edge_tts = None

# 配置日志
logger = logging.getLogger("TTS-Engine")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("[TTS-Engine] [%(levelname)s] %(message)s"))
logger.addHandler(handler)


class TTSEngine:
    """Edge-TTS 语音引擎"""

    # 音色配置
    VOICES = {
        "male": "zh-CN-YunxiNeural",       # 磁性男声，适合技术汇报
        "female": "zh-CN-XiaoxiaoNeural",  # 亲和女声，适合日常同步
        "enthusiastic": "zh-CN-YunyangNeural",  # 热情男声
    }

    def __init__(self, voice: str = "male"):
        """
        初始化 TTS 引擎

        Args:
            voice: 音色选择 ("male", "female", "enthusiastic")
        """
        if edge_tts is None:
            raise ImportError("请安装 edge-tts: pip install edge-tts")

        self.voice = self.VOICES.get(voice, self.VOICES["male"])
        logger.info(f"TTSEngine initialized, voice: {voice} -> {self.voice}")

    async def _generate_async(self, text: str) -> str:
        """
        异步生成语音

        Args:
            text: 要转换的文本

        Returns:
            生成的音频文件路径
        """
        logger.info(f"Starting TTS generation, text length: {len(text)} chars")
        communicate = edge_tts.Communicate(text, self.voice)
        output_file = f"temp_{os.getpid()}.mp3"
        await communicate.save(output_file)
        logger.info(f"TTS generated: {output_file}")
        return output_file

    def generate(self, text: str) -> str:
        """
        生成语音（同步接口）

        Args:
            text: 要转换的文本

        Returns:
            生成的音频文件路径
        """
        return asyncio.run(self._generate_async(text))

    def generate_and_play(self, text: str, voice: str = "male") -> None:
        """
        生成语音并返回文件路径

        Args:
            text: 要转换的文本
            voice: 音色选择

        Returns:
            音频文件路径
        """
        self.voice = self.VOICES.get(voice, self.VOICES["male"])
        return self.generate(text)


if __name__ == "__main__":
    # 测试代码
    tts = TTSEngine()
    audio_file = tts.generate("你好，我是 Live-Sync 语音助手")
    print(f"生成的音频文件: {audio_file}")
