"""
Audio Player - 音频播放模块
支持 Windows 平台，使用 pygame 播放音频
"""
import os
import platform
from typing import Optional

try:
    import pygame
except ImportError:
    pygame = None


class AudioPlayer:
    """音频播放器"""

    def __init__(self):
        """初始化音频播放器"""
        if pygame is None:
            raise ImportError("请安装 pygame: pip install pygame")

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

    def play(self, file_path: str, wait: bool = True) -> None:
        """
        播放音频文件

        Args:
            file_path: 音频文件路径
            wait: 是否等待播放完成
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"音频文件不存在: {file_path}")

        pygame.mixer.init()
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()

        if wait:
            self._wait_for_playback()

        pygame.mixer.quit()

        # 清理临时文件
        try:
            os.remove(file_path)
        except OSError:
            pass  # 忽略删除失败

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
        import winsound
        winsound.PlaySound(file_path, winsound.SND_FILENAME)
        # 清理临时文件
        try:
            os.remove(file_path)
        except OSError:
            pass


if __name__ == "__main__":
    # 测试代码
    player = AudioPlayer()
    print("AudioPlayer 初始化成功")
