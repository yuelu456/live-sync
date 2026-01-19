"""
配置管理模块
读取插件目录下的 config.json 配置文件
"""
import os
import json
from typing import Optional

# 插件根目录
_PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_PLUGIN_ROOT = os.path.join(_PLUGIN_ROOT, '.claude', 'plugins', 'live-sync')
_CONFIG_PATH = os.path.join(_PLUGIN_ROOT, "config.json")

# 默认配置
DEFAULT_CONFIG = {
    "background_sound": "both",
    "background_volume": 0.1,
    "default_model": "zhipu",
    "tts_voice": "male",
    "default_tone": "excited",
    # 思考播报配置
    "thought_broadcast": {
        "enabled": True,
        "voice": "female",
        "volume": 0.8,
        "level": "normal"  # disabled/minimal/normal/verbose
    }
}

# 缓存的配置
_cached_config: Optional[dict] = None


def get_config() -> dict:
    """获取配置文件"""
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


def get_default_tone() -> str:
    """获取默认语气"""
    config = get_config()
    return config.get("default_tone", "excited")


def get_tone_options() -> list:
    """获取可选语气列表"""
    config = get_config()
    return config.get("tone_options", [
        {"value": "encouraging", "name": "鼓励型", "description": "温暖鼓励，适合日常计划"},
        {"value": "excited", "name": "亢奋型", "description": "激情澎湃，适合启动打气"},
        {"value": "professional", "name": "专业型", "description": "冷静专业，适合正式汇报"}
    ])


def get_thought_broadcast_config() -> dict:
    """获取思考播报配置"""
    config = get_config()
    return config.get("thought_broadcast", {
        "enabled": True,
        "voice": "female",
        "volume": 0.8,
        "level": "normal"
    })


def is_thought_broadcast_enabled() -> bool:
    """检查思考播报是否启用"""
    config = get_thought_broadcast_config()
    return config.get("enabled", True)


def get_thought_broadcast_voice() -> str:
    """获取思考播报音色"""
    config = get_thought_broadcast_config()
    return config.get("voice", "female")


def get_thought_broadcast_level() -> str:
    """获取思考播报级别"""
    config = get_thought_broadcast_config()
    return config.get("level", "normal")


def set_default_tone(tone: str) -> bool:
    """设置默认语气"""
    global _cached_config

    valid_tones = [opt["value"] for opt in get_tone_options()]
    if tone not in valid_tones:
        print(f"错误: 无效的语气值 '{tone}'，可选值: {valid_tones}")
        return False

    if os.path.exists(_CONFIG_PATH):
        try:
            with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
                config = json.load(f)
            config["default_tone"] = tone
            with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            _cached_config = {**DEFAULT_CONFIG, **config}
            print(f"已设置默认语气为: {tone}")
            return True
        except Exception as e:
            print(f"错误: 保存配置失败 ({e})")
            return False
    else:
        print(f"错误: 配置文件不存在 ({_CONFIG_PATH})")
        return False


def set_tts_voice(voice: str) -> bool:
    """设置默认语音"""
    global _cached_config

    valid_voices = [opt["value"] for opt in get_voice_options()]
    if voice not in valid_voices:
        print(f"错误: 无效的语音值 '{voice}'，可选值: {valid_voices}")
        return False

    if os.path.exists(_CONFIG_PATH):
        try:
            with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
                config = json.load(f)
            config["tts_voice"] = voice
            with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            _cached_config = {**DEFAULT_CONFIG, **config}
            print(f"已设置默认语音为: {voice}")
            return True
        except Exception as e:
            print(f"错误: 保存配置失败 ({e})")
            return False
    else:
        print(f"错误: 配置文件不存在 ({_CONFIG_PATH})")
        return False


def reset_config_cache():
    """重置配置缓存（用于测试）"""
    global _cached_config
    _cached_config = None


if __name__ == "__main__":
    config = get_config()
    print("当前配置:")
    for key, value in config.items():
        print(f"  {key}: {value}")
