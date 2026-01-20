"""
TTS Engine - Edge-TTS 语音引擎封装
支持中文语音合成，使用微软 Azure TTS 服务
"""
import asyncio
import os
from typing import Optional

from src.logging_utils import setup_logger

try:
    import edge_tts
except ImportError:
    edge_tts = None

# 配置日志
logger = setup_logger("TTS-Engine")


class TTSEngine:
    """Edge-TTS 语音引擎"""

    # 音色配置
    VOICES = {
        "male": "zh-CN-YunxiNeural",       # 磁性男声，适合技术汇报
        "female": "zh-CN-XiaoxiaoNeural",  # 亲和女声，适合日常同步
        "enthusiastic": "zh-CN-YunyangNeural",  # 热情男声
    }

    # 语速预设
    SPEED_PRESETS = {
        "ultra_slow": "-50%",  # 0.5x
        "slow": "-25%",        # 0.75x
        "normal": "+0%",       # 1.0x (默认)
        "fast": "+50%",        # 1.5x
        "ultra_fast": "+100%", # 2.0x
    }

    # 类级别的共享事件循环，避免重复创建
    _shared_loop = None

    def __init__(self, voice: str = "male", rate: str = "+0%"):
        """
        初始化 TTS 引擎

        Args:
            voice: 音色选择 ("male", "female", "enthusiastic")
            rate: 语速设置 ("+0%"默认, "+50%"快, "-25%"慢)
        """
        if edge_tts is None:
            raise ImportError("请安装 edge-tts: pip install edge-tts")

        self.voice = self.VOICES.get(voice, self.VOICES["male"])
        self.rate = self._parse_rate(rate)
        logger.info(f"TTSEngine initialized, voice: {voice} -> {self.voice}, rate: {self.rate}")

    @classmethod
    def _get_event_loop(cls):
        """获取或创建共享的事件循环"""
        if cls._shared_loop is None or cls._shared_loop.is_closed():
            cls._shared_loop = asyncio.new_event_loop()
        return cls._shared_loop

    # 中文自然语言映射
    CHINESE_SPEED_MAP = {
        # 慢速
        "慢一点": "-25%",
        "慢点": "-25%",
        "慢速": "-25%",
        "慢": "-25%",
        "很慢": "-50%",
        "太慢了": "-50%",
        "非常慢": "-50%",
        "超级慢": "-50%",
        # 正常
        "正常": "+0%",
        "正常速度": "+0%",
        "普通": "+0%",
        "一般": "+0%",
        "default": "+0%",
        # 快速
        "快一点": "+50%",
        "快点": "+50%",
        "快速": "+50%",
        "快": "+50%",
        "很快": "+100%",
        "太快了": "+100%",
        "非常快": "+100%",
        "超级快": "+100%",
    }

    @staticmethod
    def _parse_rate(rate: str) -> str:
        """
        解析语速参数

        Args:
            rate: 语速值，支持：
                - 预设快捷键: s/n/f, slow/normal/fast
                - 中文自然语言: 快一点/慢点/正常
                - 百分比格式: +50%, -25%
                - 相对调整: 再慢一点/再快一点

        Returns:
            Edge-TTS 格式的语速字符串
        """
        import re

        # 预设快捷键映射
        shortcuts = {
            "s": "-25%",
            "n": "+0%",
            "f": "+50%",
            "slow": "-25%",
            "normal": "+0%",
            "fast": "+50%",
            "ultra_slow": "-50%",
            "ultra_fast": "+100%",
        }

        rate_lower = rate.lower().strip()
        rate_stripped = rate.strip()

        # 1. 检查预设快捷键
        if rate_lower in shortcuts:
            return shortcuts[rate_lower]

        # 2. 检查中文自然语言（精确匹配）
        if rate_stripped in TTSEngine.CHINESE_SPEED_MAP:
            return TTSEngine.CHINESE_SPEED_MAP[rate_stripped]

        # 3. 百分比格式校验
        if re.match(r'^[+-]?\d+%$', rate):
            return rate

        # 4. 相对调整表达（再慢一点、再快一点）
        relative_pattern = r'^(再|更)?(慢|快)(一点)?$'
        relative_match = re.match(relative_pattern, rate_stripped)
        if relative_match:
            prefix = relative_match.group(1) or ""
            direction = relative_match.group(2)
            has_diminutive = bool(relative_match.group(3))

            if direction == "慢":
                if prefix or has_diminutive:
                    return "-25%"
                else:
                    return "-25%"
            else:  # 快
                if prefix or has_diminutive:
                    return "+50%"
                else:
                    return "+50%"

        # 5. 模糊匹配（包含"慢"或"快"关键词）
        if "慢" in rate_stripped:
            if "很" in rate_stripped or "太" in rate_stripped or "非常" in rate_stripped:
                return "-50%"
            return "-25%"
        if "快" in rate_stripped:
            if "很" in rate_stripped or "太" in rate_stripped or "非常" in rate_stripped:
                return "+100%"
            return "+50%"

        # 无效值使用默认
        logger.warning(f"无效的语速值: {rate}，使用默认 +0%")
        return "+0%"

    async def _generate_async(self, text: str) -> str:
        """
        异步生成语音

        Args:
            text: 要转换的文本

        Returns:
            生成的音频文件路径
        """
        logger.info(f"Starting TTS generation, text length: {len(text)} chars, rate: {self.rate}")
        communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
        output_file = f"temp_{os.getpid()}.mp3"
        await communicate.save(output_file)
        logger.info(f"TTS generated: {output_file}")
        return output_file

    def generate(self, text: str, rate: str = None) -> str:
        """
        生成语音（同步接口）

        Args:
            text: 要转换的文本
            rate: 语速设置，为空则使用实例默认值

        Returns:
            生成的音频文件路径
        """
        # 如果提供了新的 rate，更新实例
        if rate is not None:
            self.rate = self._parse_rate(rate)

        # 使用共享事件循环，避免每次创建新的
        loop = self._get_event_loop()
        return loop.run_until_complete(self._generate_async(text))

    def generate_and_play(self, text: str, voice: str = "male", rate: str = "+0%") -> None:
        """
        生成语音并返回文件路径

        Args:
            text: 要转换的文本
            voice: 音色选择
            rate: 语速设置

        Returns:
            音频文件路径
        """
        self.voice = self.VOICES.get(voice, self.VOICES["male"])
        self.rate = self._parse_rate(rate)
        return self.generate(text)


if __name__ == "__main__":
    # 测试代码
    tts = TTSEngine()
    audio_file = tts.generate("你好，我是 Live-Sync 语音助手")
    print(f"生成的音频文件: {audio_file}")
