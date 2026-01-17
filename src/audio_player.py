"""
Audio Player - 音频播放模块
支持 Windows 平台，使用 pygame 播放音频
支持背景音混合播放
"""
import os
import platform
import json
import logging
from typing import Optional

try:
    import pygame
except ImportError:
    pygame = None

# 配置日志
logger = logging.getLogger("AudioPlayer")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("[AudioPlayer] [%(levelname)s] %(message)s"))
logger.addHandler(handler)


class AudioPlayer:
    """音频播放器"""

    # 默认背景音配置
    DEFAULT_BG_SOUND = "both"  # keyboard + office
    DEFAULT_BG_VOLUME = 0.1    # 10%

    def __init__(self):
        """初始化音频播放器"""
        if pygame is None:
            raise ImportError("请安装 pygame: pip install pygame")

        # 加载配置
        self.config = self._load_config()
        logger.info(f"AudioPlayer initialized, bg_sound: {self.config.get('background_sound')}, volume: {self.config.get('background_volume')}")

    def _load_config(self) -> dict:
        """加载配置文件"""
        config_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'config.json'
        )

        default_config = {
            "background_sound": self.DEFAULT_BG_SOUND,
            "background_volume": self.DEFAULT_BG_VOLUME
        }

        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return {**default_config, **config}
            except:
                pass

        return default_config

    def _wait_for_playback(self, duration_ms: int = 100) -> bool:
        """
        等待音频播放完成

        Args:
            duration_ms: 检查间隔（毫秒）

        Returns:
            如果播放完成返回 True
        """
        import time
        while pygame.mixer.music.get_busy():
            pygame.time.wait(duration_ms)
        return True

    def play(
        self,
        file_path: str,
        bg_sound: str = None,
        bg_volume: float = None,
        wait: bool = True,
        use_mixer: bool = True
    ) -> None:
        """
        播放音频文件

        Args:
            file_path: 音频文件路径
            bg_sound: 背景音类型 (None, "keyboard", "office", "both")
            bg_volume: 背景音音量 (0.0-1.0)
            wait: 是否等待播放完成
            use_mixer: 是否使用混合模式（带背景音）
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"音频文件不存在: {file_path}")

        logger.info(f"Playing audio: {file_path}, bg_sound: {bg_sound}, mixer_mode: {use_mixer}")

        # 使用混合模式播放（带背景音）
        if use_mixer and bg_sound:
            from src.audio_mixer import AudioMixer

            volume = bg_volume if bg_volume is not None else self.config.get(
                "background_volume", self.DEFAULT_BG_VOLUME
            )

            mixer = AudioMixer(bg_volume=volume)
            mixer.play_with_background(
                voice_file=file_path,
                bg_sound=bg_sound,
                bg_volume=volume,
                wait=wait
            )
            return

        # 普通播放模式（无背景音）
        pygame.mixer.init()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()

        if wait:
            self._wait_for_playback()

        pygame.mixer.quit()

        # 清理临时文件
        try:
            os.remove(file_path)
            logger.debug(f"Cleaned up temp file: {file_path}")
        except OSError:
            logger.warning(f"Failed to clean up temp file: {file_path}")

    def play_with_background(
        self,
        file_path: str,
        bg_sound: str = None,
        bg_volume: float = None,
        wait: bool = True
    ) -> None:
        """
        播放音频文件（带背景音）

        Args:
            file_path: 音频文件路径
            bg_sound: 背景音类型，默认从配置读取
            bg_volume: 背景音音量，默认从配置读取
            wait: 是否等待播放完成
        """
        sound = bg_sound if bg_sound else self.config.get(
            "background_sound", self.DEFAULT_BG_SOUND
        )
        self.play(file_path, bg_sound=sound, bg_volume=bg_volume, wait=wait)

    def play_simple(self, file_path: str, wait: bool = True) -> None:
        """
        简单播放（无背景音）

        Args:
            file_path: 音频文件路径
            wait: 是否等待播放完成
        """
        self.play(file_path, bg_sound=None, use_mixer=False, wait=wait)

    def play_and_cleanup(self, file_path: str) -> None:
        """
        播放音频并清理临时文件

        Args:
            file_path: 音频文件路径
        """
        self.play(file_path, wait=True)

    @staticmethod
    def is_available() -> bool:
        """
        检查 pygame 是否可用

        Returns:
            如果可用返回 True
        """
        return pygame is not None


class AudioPlayerSimple:
    """简化版音频播放器 (使用 winsound，仅 Windows)"""

    def __init__(self):
        if platform.system() != "Windows":
            raise OSError("winsound 仅支持 Windows 平台")

    def play(self, file_path: str) -> None:
        """
        使用 winsound 播放音频

        Args:
            file_path: 音频文件路径 (仅支持 WAV)
        """
        logger.info(f"Playing with winsound: {file_path}")
        import winsound
        winsound.PlaySound(file_path, winsound.SND_FILENAME)
        # 清理临时文件
        try:
            os.remove(file_path)
            logger.debug(f"Cleaned up temp file: {file_path}")
        except OSError:
            logger.warning(f"Failed to clean up temp file: {file_path}")


if __name__ == "__main__":
    # 测试代码
    player = AudioPlayer()
    print("AudioPlayer 初始化成功")
    print(f"背景音配置: {player.config}")
