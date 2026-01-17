"""
配置管理模块
读取插件目录下的 config.json 配置文件
"""
import os
import json
from typing import Optional

# 插件根目录
_PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CONFIG_PATH = os.path.join(_PLUGIN_ROOT, "config.json")

# 默认配置
DEFAULT_CONFIG = {
    "background_sound": "both",
    "background_volume": 0.1,
    "default_model": "zhipu",
    "tts_voice": "male"
}

# 缓存的配置
_cached_config: Optional[dict] = None


def get_config() -> dict:
    """
    获取配置文件

    Returns:
        配置字典
    """
    global _cached_config

    if _cached_config is not None:
        return _cached_config

    if os.path.exists(_CONFIG_PATH):
        try:
            with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
                config = json.load(f)
                _cached_config = {**DEFAULT_CONFIG, **config}
        except Exception as e:
            print(f"警告: 读取配置文件失败 ({e})，使用默认配置")
            _cached_config = DEFAULT_CONFIG.copy()
    else:
        print(f"警告: 配置文件不存在 ({_CONFIG_PATH})，使用默认配置")
        _cached_config = DEFAULT_CONFIG.copy()

    return _cached_config


def get_tts_voice() -> str:
    """获取 TTS 语音设置"""
    config = get_config()
    return config.get("tts_voice", "male")


def get_default_model() -> str:
    """获取默认模型"""
    config = get_config()
    return config.get("default_model", "zhipu")


def get_background_sound() -> str:
    """获取背景音设置"""
    config = get_config()
    return config.get("background_sound", "both")


def get_background_volume() -> float:
    """获取背景音音量"""
    config = get_config()
    return config.get("background_volume", 0.1)


def get_voice_options() -> list:
    """获取可选音色列表"""
    config = get_config()
    return config.get("voice_options", [
        {"value": "male", "name": "磁性男声", "voice_id": "zh-CN-YunxiNeural", "description": "适合技术汇报、专业场景"},
        {"value": "female", "name": "亲和女声", "voice_id": "zh-CN-XiaoxiaoNeural", "description": "适合日常同步、进度汇报"},
        {"value": "enthusiastic", "name": "热情男声", "voice_id": "zh-CN-YunyangNeural", "description": "适合激励场景、活跃气氛"}
    ])


def reset_config_cache():
    """重置配置缓存（用于测试）"""
    global _cached_config
    _cached_config = None


if __name__ == "__main__":
    # 测试配置读取
    config = get_config()
    print("当前配置:")
    for key, value in config.items():
        print(f"  {key}: {value}")
