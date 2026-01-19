"""
Thought Broadcaster - 思考过程语音播报器
在关键思考节点播报 AI 的思考内容
"""
import os
import asyncio
import threading
from typing import Optional

from src.logging_utils import setup_logger
from src.tts_engine import TTSEngine
from src.audio_player import AudioPlayer

# 配置日志
logger = setup_logger("ThoughtBroadcaster")


class BroadcastLevel:
    """播报级别常量"""
    DISABLED = 0   # 禁用
    MINIMAL = 1    # 最小（只有开始和完成）
    NORMAL = 2     # 正常（关键节点）
    VERBOSE = 3    # 详细（所有思考）


class ThoughtBroadcaster:
    """思考过程广播器（单例模式）"""

    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._playback_thread = None
        self._volume = 0.8
        self._tts_engine = None  # 延迟初始化
        self._player = None  # 延迟初始化

        # 从配置文件加载设置
        self._load_config()

        self._initialized = True
        logger.info(f"ThoughtBroadcaster initialized: enabled={self._enabled}, level={self._level}, voice={self._voice}")

    def _load_config(self) -> None:
        """从配置文件加载设置"""
        try:
            from src.config import (
                is_thought_broadcast_enabled,
                get_thought_broadcast_voice,
                get_thought_broadcast_level
            )

            self._enabled = is_thought_broadcast_enabled()
            self._voice = get_thought_broadcast_voice()

            level_str = get_thought_broadcast_level()
            level_map = {
                "disabled": BroadcastLevel.DISABLED,
                "minimal": BroadcastLevel.MINIMAL,
                "normal": BroadcastLevel.NORMAL,
                "verbose": BroadcastLevel.VERBOSE
            }
            self._level = level_map.get(level_str, BroadcastLevel.NORMAL)

        except Exception as e:
            # 使用默认值
            self._enabled = True
            self._level = BroadcastLevel.NORMAL
            self._voice = "female"
            logger.warning(f"Failed to load broadcast config: {e}, using defaults")

    @property
    def enabled(self) -> bool:
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool):
        self._enabled = value
        logger.debug(f"ThoughtBroadcaster enabled: {value}")

    @property
    def level(self) -> int:
        return self._level

    @level.setter
    def level(self, value: int):
        self._level = value
        logger.debug(f"ThoughtBroadcaster level: {value}")

    @property
    def voice(self) -> str:
        return self._voice

    @voice.setter
    def voice(self, value: str):
        self._voice = value
        self._tts_engine = None  # 重置 TTS 引擎

    def _get_tts_engine(self) -> TTSEngine:
        """获取 TTS 引擎（延迟初始化）"""
        if self._tts_engine is None:
            self._tts_engine = TTSEngine(voice=self._voice)
        return self._tts_engine

    def _get_player(self) -> AudioPlayer:
        """获取音频播放器（延迟初始化）"""
        if self._player is None:
            self._player = AudioPlayer()
        return self._player

    def _broadcast_async(self, thought: str, wait: bool = False):
        """
        在后台线程播报

        Args:
            thought: 要播报的内容
            wait: 是否等待播报完成
        """
        if not self._enabled:
            return

        def _play():
            try:
                # 使用子进程生成和播放（避免主进程事件循环冲突）
                import subprocess
                import sys

                thought_escaped = thought.replace("'", "\\'").replace("\n", " ")
                base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

                cmd = [
                    sys.executable, "-c",
                    f"""
import sys
sys.path.insert(0, r'{base_path}')
from src.tts_engine import TTSEngine
from src.audio_player import AudioPlayer
from src.config import get_thought_broadcast_config

config = get_thought_broadcast_config()
if not config.get('enabled', True):
    sys.exit(0)

tts = TTSEngine(voice='{self._voice}')
f = tts.generate('{thought_escaped}')
AudioPlayer().play_simple(f, wait=True)
"""
                ]
                subprocess.run(cmd, check=False)

            except Exception as e:
                logger.warning(f"Broadcast failed: {e}")

        if wait:
            # 阻塞模式：直接执行（不使用线程）
            _play()
        else:
            # 非阻塞模式：在线程中执行
            self._playback_thread = threading.Thread(target=_play, daemon=True)
            self._playback_thread.start()

    def broadcast(self, thought: str, block: bool = False) -> None:
        """
        播报思考内容

        Args:
            thought: 要播报的内容
            block: 是否阻塞等待播报完成
        """
        if not self._enabled:
            return

        thought = thought.strip()
        if not thought:
            return

        # 根据级别过滤
        if self._level == BroadcastLevel.MINIMAL and "..." not in thought:
            return

        logger.info(f"Broadcasting: {thought[:50]}...")

        if block:
            # 同步播报（阻塞）
            self._broadcast_async(thought)
            if self._playback_thread:
                self._playback_thread.join()
        else:
            # 异步播报（非阻塞）
            self._broadcast_async(thought)

    def broadcast_plan_start(self, topic: str) -> None:
        """播报开始制定计划"""
        if not self._enabled:
            return
        self.broadcast(f"好的，我来帮您制定{topic}计划。让我先分析一下需求...", block=True)

    def broadcast_analysis_start(self, area: str) -> None:
        """播报开始分析某个部分"""
        if self._level < BroadcastLevel.VERBOSE:
            return
        self.broadcast(f"正在分析{area}，识别主要模块和依赖关系...", block=True)

    def broadcast_findings(self, findings: str) -> None:
        """播报发现的内容"""
        if self._level < BroadcastLevel.NORMAL:
            return
        self.broadcast(findings, block=True)

    def broadcast_planning(self) -> None:
        """播报正在制定方案"""
        if self._level < BroadcastLevel.NORMAL:
            return
        self.broadcast("现在我来制定具体的优化方案...", block=True)

    def broadcast_complete(self) -> None:
        """播报计划完成"""
        if not self._enabled:
            return
        self.broadcast("计划已经制定完成，我来为您播报一遍...", block=True)

    def stop(self) -> None:
        """停止当前播报"""
        # TODO: 实现停止逻辑
        pass

    def set_config(self, enabled: bool = None, level: int = None, voice: str = None) -> None:
        """设置配置"""
        if enabled is not None:
            self.enabled = enabled
        if level is not None:
            self.level = level
        if voice is not None:
            self.voice = voice


# 便捷函数
def get_broadcaster() -> ThoughtBroadcaster:
    """获取广播器单例"""
    return ThoughtBroadcaster()


def broadcast(thought: str, block: bool = False) -> None:
    """播报思考内容（便捷函数）"""
    get_broadcaster().broadcast(thought, block=block)


def broadcast_plan_start(topic: str) -> None:
    """播报开始制定计划"""
    get_broadcaster().broadcast_plan_start(topic)


def broadcast_complete() -> None:
    """播报计划完成"""
    get_broadcaster().broadcast_complete()


# 上下文管理器
class broadcast_thought:
    """播报思考内容的上下文管理器"""

    def __init__(self, thought: str, block: bool = False):
        self.thought = thought
        self.block = block

    def __enter__(self):
        broadcast(self.thought, block=self.block)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


if __name__ == "__main__":
    # 测试播报器
    print("Testing ThoughtBroadcaster...")

    broadcaster = get_broadcaster()

    # 测试播报
    print("播报测试开始...")
    broadcaster.broadcast("我正在分析项目结构...", block=True)
    broadcaster.broadcast("发现了几个性能瓶颈...", block=True)
    broadcaster.broadcast("现在我来制定优化方案...", block=True)
    print("播报测试完成")
