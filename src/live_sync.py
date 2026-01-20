"""
Live-Sync Main Entry - 有声同步主入口
提供 plan-brief 和 commit-brief 两个核心功能
"""
import sys
import os

# 添加项目根目录到 Python 路径（必须在其他 import 之前）
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_SCRIPT_DIR)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import subprocess
import re

from src.logging_utils import setup_logger

# 配置日志
logger = setup_logger("LiveSync")

# Windows 终端编码支持
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from src.tts_engine import TTSEngine
from src.audio_player import AudioPlayer
from src.prompts import format_prompt, get_prompt_by_tone
from src.llm_client import LLMClient, ModelType
from src.config import get_default_tone, get_voice_options, get_tts_voice


def remove_emoji(text: str) -> str:
    """移除文本中的 emoji"""
    # 只匹配真正的 emoji 字符，不包含中文方框等
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons :)
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U00002702-\U000027B0"  # misc symbols
        "\U0001F900-\U0001F9FF"  # supplemental symbols
        "\U0001FA00-\U0001FA6F"  # chess symbols
        "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended
        "\U00002600-\U000026FF"  # misc symbols
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub('', text)


def get_git_diff() -> str:
    """获取最近一次 commit 的改动摘要"""
    try:
        result = subprocess.run(
            ["git", "show", "--stat", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
            encoding='utf-8',  # 明确指定编码
            errors='replace'   # 处理编码问题
        )
        output = result.stdout or ""
        # 提取关键信息，去掉冗余行
        lines = output.strip().split('\n')
        # 取前几行和文件统计
        summary_lines = [l for l in lines if l and not l.startswith('commit') and not l.startswith('Author') and not l.startswith('Date')]
        return '\n'.join(summary_lines[:8]) if summary_lines else "暂无改动"
    except subprocess.CalledProcessError:
        return "无法获取 git 改动"
    except Exception as e:
        return f"获取 git 改动出错: {e}"


def get_git_commit_message() -> str:
    """获取最近一次提交的 commit message"""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--pretty=%B"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return ""


def generate_script(template: str = "plan", model: str = None, tone: str = None, **kwargs) -> str:
    """
    调用 LLM 生成语音脚本

    Args:
        template: Prompt 模板类型 ("plan", "commit", "plan_excited", etc.)
        model: 模型选择 ("minimax", "zhipu", "anthropic")
        tone: 语气类型 ("encouraging", "excited", "professional")，会覆盖 template
        **kwargs: 格式化参数

    Returns:
        生成的语音脚本
    """
    # 根据 tone 选择正确的 prompt
    if tone:
        is_plan = template.startswith("plan")
        prompt_template = get_prompt_by_tone(tone, is_plan)
    else:
        prompt_template = format_prompt(template, **kwargs)

    # 如果没有 kwargs，格式化 prompt_template
    if kwargs:
        prompt = prompt_template.format(**kwargs)
    else:
        prompt = prompt_template

    # 获取模型类型
    model_type = ModelType(model.lower()) if model else None

    # 调用 LLM
    client = LLMClient(model_type)
    print(f"使用模型: {client.model_type.value} ({client.config['model']})")

    return client.generate(prompt)


def plan_brief(plan: str, model: str = None, tone: str = None, speed: str = "+0%") -> None:
    """
    有声计划 - 为代码计划生成语音简报

    Args:
        plan: 代码计划内容
        model: 模型选择
        tone: 语气类型 ("encouraging", "excited", "professional")，None 则使用配置默认值
        speed: 语速设置 ("+0%"默认, "+50%"快, "-25%"慢)
    """
    logger.info("=" * 50)
    logger.info(f"[plan_brief] Starting plan brief... (speed: {speed})")
    print("正在生成有声计划...")

    # 如果未指定 tone，使用配置中的默认语气
    if tone is None:
        tone = get_default_tone()
        logger.info(f"[plan_brief] Using default tone from config: {tone}")

    # 生成语音脚本
    script = generate_script("plan", model=model, tone=tone, plan=plan)
    logger.info(f"[plan_brief] Script generated, length: {len(script)} chars")
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        logger.info("[plan_brief] Starting TTS generation...")
        tts = TTSEngine(voice="male", rate=speed)
        # 移除 emoji，避免 TTS 解析错误
        clean_script = remove_emoji(script)
        audio_file = tts.generate(clean_script)
        logger.info(f"[plan_brief] TTS generated: {audio_file}")
        print(f"生成音频: {audio_file}")

        logger.info("[plan_brief] Starting audio playback...")
        player = AudioPlayer()
        player.play(audio_file)
        logger.info("[plan_brief] Playback completed")
        print("播放完成！")
    except Exception as e:
        logger.error(f"[plan_brief] TTS/Playback failed: {e}")
        print(f"语音生成/播放失败: {e}")


def commit_brief(model: str = None, speed: str = "+0%") -> None:
    """
    有声汇报 - 为 git commit 生成语音汇报

    Args:
        model: 模型选择
        speed: 语速设置
    """
    logger.info("=" * 50)
    logger.info(f"[commit_brief] Starting commit brief... (speed: {speed})")
    print("正在生成有声汇报...")

    # 获取 git 改动
    diff = get_git_diff()
    logger.info("[commit_brief] Git diff retrieved")
    print(f"Git 改动: {diff}")

    # 生成语音脚本
    script = generate_script("commit", model=model, diff=diff)
    logger.info(f"[commit_brief] Script generated, length: {len(script)} chars")
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        logger.info("[commit_brief] Starting TTS generation...")
        tts = TTSEngine(voice="male", rate=speed)
        # 移除 emoji，避免 TTS 解析错误
        clean_script = remove_emoji(script)
        audio_file = tts.generate(clean_script)
        logger.info(f"[commit_brief] TTS generated: {audio_file}")
        print(f"生成音频: {audio_file}")

        logger.info("[commit_brief] Starting audio playback...")
        player = AudioPlayer()
        player.play(audio_file)
        logger.info("[commit_brief] Playback completed")
        print("播放完成！")
    except Exception as e:
        logger.error(f"[commit_brief] TTS/Playback failed: {e}")
        print(f"语音生成/播放失败: {e}")


def test_tts() -> None:
    """测试 TTS 功能"""
    logger.info("=" * 50)
    logger.info("[test_tts] Starting TTS test...")
    print("测试 TTS 功能...")

    test_text = "你好，我是 Live-Sync 语音助手。测试语音生成功能。"

    try:
        logger.info("[test_tts] Initializing TTS engine...")
        tts = TTSEngine(voice="male")
        logger.info("[test_tts] Starting TTS generation...")
        audio_file = tts.generate(test_text)
        logger.info(f"[test_tts] TTS generated: {audio_file}")
        print(f"生成音频: {audio_file}")

        logger.info("[test_tts] Starting audio playback...")
        player = AudioPlayer()
        player.play(audio_file)
        logger.info("[test_tts] Test completed")
        print("测试完成！")
    except Exception as e:
        logger.error(f"[test_tts] Test failed: {e}")
        print(f"测试失败: {e}")


def test_llm(model: str = None) -> None:
    """测试 LLM 功能"""
    logger.info("=" * 50)
    logger.info("[test_llm] Starting LLM test...")
    print("测试 LLM 功能...")

    test_prompt = "用一句话介绍 Live-Sync 有声同步工具"

    try:
        logger.info("[test_llm] Generating script...")
        script = generate_script("plan", model=model, plan=test_prompt)
        logger.info(f"[test_llm] Script generated, length: {len(script)} chars")
        print(f"生成的脚本: {script}")
    except Exception as e:
        logger.error(f"[test_llm] Test failed: {e}")
        print(f"测试失败: {e}")


def auto_broadcast_command(message: str = None) -> None:
    """
    自动检测消息中的计划意图并播报

    Args:
        message: 用户消息（可选，从 stdin 读取）
    """
    logger.info("=" * 50)
    logger.info("[auto-broadcast] Starting auto broadcast...")

    # 获取消息
    if message is None:
        message = sys.stdin.read().strip()
    if not message:
        print("错误: 需要提供消息内容")
        print("用法: echo '帮我制定性能优化计划' | python live_sync.py auto-broadcast")
        print("或: python live_sync.py auto-broadcast '帮我制定性能优化计划'")
        sys.exit(1)

    # 导入自动触发模块
    try:
        from src.auto_trigger import auto_broadcast
        if auto_broadcast(message):
            print("播报完成")
        else:
            print("未检测到计划意图")
    except ImportError as e:
        print(f"错误: 无法导入自动触发模块: {e}")
        sys.exit(1)


def main():
    """主入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Live-Sync: 有声同步")
    parser.add_argument("command", choices=["plan-brief", "commit-brief", "test-tts", "test-llm", "auto-broadcast"],
                       help="命令: plan-brief(有声计划), commit-brief(有声汇报), test-tts(测试TTS), test-llm(测试LLM), auto-broadcast(自动播报)")
    parser.add_argument("--model", "-m", choices=["minimax", "zhipu", "anthropic"],
                       help="指定模型: minimax, zhipu, anthropic")
    parser.add_argument("--tone", "-t", choices=["encouraging", "excited", "professional"],
                       default="encouraging", help="指定语气: encouraging(鼓励), excited(亢奋), professional(专业)")
    parser.add_argument("--speed", "-s",
                       default="+0%",
                       help="语速设置: slow(-25%%), normal(+0%%), fast(+50%%), ultra(+100%%)，或直接写百分比如 +50%%")
    parser.add_argument("--plan-file", "-f",
                       help="从文件读取计划内容")
    parser.add_argument("message", nargs="*", default=None,
                       help="auto-broadcast 命令的消息内容")

    args = parser.parse_args()

    if args.command == "plan-brief":
        # 读取计划内容（优先级：stdin > 环境变量 > 文件参数）
        plan = sys.stdin.read()
        if not plan:
            plan = os.environ.get("LIVESYNC_PLAN_CONTENT", "")
        if not plan and args.plan_file:
            if os.path.exists(args.plan_file):
                with open(args.plan_file, 'r', encoding='utf-8') as f:
                    plan = f.read()
        if not plan:
            print("错误: 需要提供计划内容")
            print("用法: echo '计划内容' | python live_sync.py plan-brief")
            print("或: set LIVESYNC_PLAN_CONTENT=计划内容 && python live_sync.py plan-brief")
            print("或: python live_sync.py plan-brief -f plan.txt")
            sys.exit(1)
        plan_brief(plan, model=args.model, tone=args.tone, speed=args.speed)

    elif args.command == "commit-brief":
        commit_brief(model=args.model, speed=args.speed)

    elif args.command == "test-tts":
        test_tts()

    elif args.command == "test-llm":
        test_llm(model=args.model)

    elif args.command == "auto-broadcast":
        message = " ".join(args.message) if args.message else None
        auto_broadcast_command(message=message)


if __name__ == "__main__":
    main()
