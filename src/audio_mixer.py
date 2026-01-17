"""
Audio Mixer - 音频混合器
支持语音和背景音混合播放
"""
import os
import wave
import struct
import random
import tempfile
from typing import Optional, List

try:
    import pygame
except ImportError:
    pygame = None


class AudioMixer:
    """音频混合器 - 同时播放语音和背景音"""

    # 默认背景音配置
    DEFAULT_BG_VOLUME = 0.1  # 10%
    MAX_BG_VOLUME = 0.15     # 15%

    # 背景音类型
    SOUND_KEYBOARD = "keyboard"
    SOUND_OFFICE = "office"
    SOUND_BOTH = "both"

    def __init__(self, bg_volume: float = None):
        """
        初始化音频混合器

        Args:
            bg_volume: 背景音音量 (0.0-1.0)，默认 0.1
        """
        if pygame is None:
            raise ImportError("请安装 pygame: pip install pygame")

        self.bg_volume = bg_volume if bg_volume else self.DEFAULT_BG_VOLUME
        self.sounds_dir = self._get_sounds_dir()

    def _get_sounds_dir(self) -> str:
        """获取背景音目录"""
        # 优先使用项目目录下的 sounds
        project_sounds = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'src', 'sounds'
        )
        if os.path.exists(project_sounds):
            return project_sounds

        # 如果不存在，返回当前目录的 sounds
        return os.path.join(os.path.dirname(__file__), 'sounds')

    def _find_sound_file(self, sound_type: str) -> Optional[str]:
        """查找背景音文件"""
        extensions = ['.wav', '.mp3', '.ogg']

        for ext in extensions:
            file_path = os.path.join(self.sounds_dir, f"{sound_type}{ext}")
            if os.path.exists(file_path):
                return file_path

        return None

    def _generate_white_noise(self, duration: float, volume: float = 0.1) -> str:
        """
        生成白噪声 WAV 文件（备选方案，无需外部文件）

        Args:
            duration: 时长（秒）
            volume: 音量 (0.0-1.0)

        Returns:
            WAV 文件路径
        """
        sample_rate = 44100
        num_samples = int(sample_rate * duration)

        # 生成白噪声数据
        noise_data = []
        for _ in range(num_samples):
            value = int((random.random() * 2 - 1) * 32767 * volume)
            noise_data.append(struct.pack('<h', value))

        # 创建 WAV 文件
        temp_file = os.path.join(tempfile.gettempdir(), f"whitenoise_{int(duration)}s.wav")

        with wave.open(temp_file, 'w') as wav_file:
            wav_file.setnchannels(1)  # 单声道
            wav_file.setsampwidth(2)  # 2 bytes = 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(b''.join(noise_data))

        return temp_file

    def _generate_office_noise(self, duration: float, volume: float = 0.1) -> str:
        """
        生成模拟办公室环境音（白噪声 + 低频过滤）

        Args:
            duration: 时长（秒）
            volume: 音量 (0.0-1.0)

        Returns:
            WAV 文件路径
        """
        sample_rate = 44100
        num_samples = int(sample_rate * duration)

        # 生成更柔和的噪声（低频更多）
        noise_data = []
        for i in range(num_samples):
            # 添加一些规律性，模拟空调/环境声
            base = random.random() * 0.3 + random.random() * 0.3
            value = int(base * 32767 * volume * 0.5)
            noise_data.append(struct.pack('<h', value))

        temp_file = os.path.join(tempfile.gettempdir(), f"officenoise_{int(duration)}s.wav")

        with wave.open(temp_file, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(b''.join(noise_data))

        return temp_file

    def _load_background_sounds(self, sound_type: str, duration: float) -> List[str]:
        """
        加载背景音文件

        Args:
            sound_type: 背景音类型
            duration: 预计播放时长（秒）

        Returns:
            音频文件路径列表
        """
        sounds = []

        if sound_type in [self.SOUND_KEYBOARD, self.SOUND_BOTH]:
            # 尝试加载键盘声
            keyboard_file = self._find_sound_file(self.SOUND_KEYBOARD)
            if keyboard_file:
                sounds.append(keyboard_file)
            else:
                # 生成模拟键盘声（随机点击声）
                sounds.append(self._generate_keyboard_sound(duration))

        if sound_type in [self.SOUND_OFFICE, self.SOUND_BOTH]:
            # 尝试加载办公室白噪声
            office_file = self._find_sound_file(self.SOUND_OFFICE)
            if office_file:
                sounds.append(office_file)
            else:
                # 生成办公室环境音
                sounds.append(self._generate_office_noise(duration, self.bg_volume))

        return sounds

    def _generate_keyboard_sound(self, duration: float) -> str:
        """生成模拟键盘打字声"""
        sample_rate = 44100
        num_samples = int(sample_rate * duration)

        # 随机生成打字声
        noise_data = []
        for i in range(num_samples):
            # 模拟打字：稀疏的点击声
            if random.random() < 0.02:  # 2% 的概率产生点击
                # 短促的点击声
                for _ in range(50):  # 50个采样点的点击
                    value = int(random.randint(-10000, 10000) * self.bg_volume)
                    noise_data.append(struct.pack('<h', value))
            else:
                noise_data.append(b'\x00\x00')

        temp_file = os.path.join(tempfile.gettempdir(), f"keyboard_{int(duration)}s.wav")

        with wave.open(temp_file, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(b''.join(noise_data))

        return temp_file

    def play_with_background(
        self,
        voice_file: str,
        bg_sound: str = None,
        bg_volume: float = None,
        wait: bool = True
    ) -> None:
        """
        播放语音，同时混合背景音

        Args:
            voice_file: 语音文件路径
            bg_sound: 背景音类型 (None, "keyboard", "office", "both")
            bg_volume: 背景音音量 (0.0-1.0)
            wait: 是否等待播放完成
        """
        if not os.path.exists(voice_file):
            raise FileNotFoundError(f"语音文件不存在: {voice_file}")

        volume = bg_volume if bg_volume is not None else self.bg_volume

        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)

        # 获取语音文件时长
        try:
            voice_sound = pygame.mixer.Sound(voice_file)
            voice_duration = voice_sound.get_length()
        except:
            voice_duration = 30  # 默认30秒

        # 加载并播放背景音
        background_channels = []
        if bg_sound:
            bg_files = self._load_background_sounds(bg_sound, voice_duration)

            for bg_file in bg_files:
                if os.path.exists(bg_file):
                    bg_sound_obj = pygame.mixer.Sound(bg_file)
                    bg_sound_obj.set_volume(volume)
                    channel = bg_sound_obj.play(-1)  # -1 表示循环播放
                    if channel:
                        background_channels.append(channel)

        # 播放语音
        try:
            voice_sound.set_volume(1.0)  # 语音正常音量
            voice_channel = voice_sound.play()

            if wait and voice_channel:
                # 等待语音播放完成
                while voice_channel.get_busy():
                    pygame.time.wait(100)

        except Exception as e:
            print(f"播放语音失败: {e}")

        # 停止背景音
        for channel in background_channels:
            channel.stop()

        # 清理临时文件
        try:
            os.remove(voice_file)
        except:
            pass

        pygame.mixer.quit()

    def play(
        self,
        voice_file: str,
        bg_sound: str = "both",
        bg_volume: float = None,
        wait: bool = True
    ) -> None:
        """
        便捷方法：播放语音（默认带背景音）

        Args:
            voice_file: 语音文件路径
            bg_sound: 背景音类型
            bg_volume: 背景音音量
            wait: 是否等待播放完成
        """
        self.play_with_background(voice_file, bg_sound, bg_volume, wait)


class ConfigManager:
    """配置管理器"""

    def __init__(self):
        self.config_file = self._get_config_file()
        self.config = self._load_config()

    def _get_config_file(self) -> str:
        """获取配置文件路径"""
        return os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            'config.json'
        )

    def _load_config(self) -> dict:
        """加载配置"""
        default_config = {
            "background_sound": "both",
            "background_volume": 0.1
        }

        if os.path.exists(self.config_file):
            try:
                import json
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return {**default_config, **config}
            except:
                pass

        return default_config

    def get(self, key: str, default=None):
        """获取配置项"""
        return self.config.get(key, default)


if __name__ == "__main__":
    # 测试代码
    print("AudioMixer 测试")
    print("=" * 50)

    mixer = AudioMixer(bg_volume=0.1)

    # 测试白噪声生成
    print("生成测试白噪声...")
    noise_file = mixer._generate_white_noise(5, volume=0.1)
    print(f"白噪声文件: {noise_file}")

    # 测试办公室噪声
    print("生成测试办公室噪声...")
    office_file = mixer._generate_office_noise(5, volume=0.1)
    print(f"办公室噪声文件: {office_file}")

    print("\n提示: 实际使用时会自动生成背景音")
