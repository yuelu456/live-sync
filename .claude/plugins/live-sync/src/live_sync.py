"""
Live-Sync Main Entry - 有声同步主入口
提供 plan-brief 和 commit-brief 两个核心功能
"""
import subprocess
import sys
import os

# 添加 src 目录到 Python 路径
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_SCRIPT_DIR, '..'))

from src.config import get_config, get_tts_voice, get_default_model
from src.tts_engine import TTSEngine
from src.audio_player import AudioPlayer
from src.prompts import format_prompt
from src.llm_client import LLMClient, ModelType


def get_git_diff() -> str:
    """获取 git 暂存区的改动摘要"""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--stat"],
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip() or "暂无改动"
    except subprocess.CalledProcessError:
        return "无法获取 git 改动"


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


def generate_script(template: str, model: str = None, **kwargs) -> str:
    """
    调用 LLM 生成语音脚本

    Args:
        template: Prompt 模板类型 ("plan", "commit")
        model: 模型选择 ("minimax", "zhipu", "anthropic")
        **kwargs: 格式化参数

    Returns:
        生成的语音脚本
    """
    # 格式化 Prompt
    prompt = format_prompt(template, **kwargs)

    # 获取模型类型（优先使用参数，否则从配置读取）
    if model is None:
        model = get_default_model()
    model_type = ModelType(model.lower()) if model else None

    # 调用 LLM
    client = LLMClient(model_type)
    print(f"使用模型: {client.model_type.value} ({client.config['model']})")

    return client.generate(prompt)


def plan_brief(plan: str, model: str = None, voice: str = None) -> None:
    """
    有声计划 - 为代码计划生成语音简报

    Args:
        plan: 代码计划内容
        model: 模型选择
        voice: 音色选择
    """
    print("正在生成有声计划...")

    # 生成语音脚本
    script = generate_script("plan", model=model, plan=plan)
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        voice = voice or get_tts_voice()
        tts = TTSEngine(voice=voice)
        audio_file = tts.generate(script)
        print(f"生成音频: {audio_file}")

        player = AudioPlayer()
        player.play(audio_file)
        print("播放完成！")
    except Exception as e:
        print(f"语音生成/播放失败: {e}")


def commit_brief(model: str = None, voice: str = None) -> None:
    """
    有声汇报 - 为 git commit 生成语音汇报

    Args:
        model: 模型选择
        voice: 音色选择
    """
    print("正在生成有声汇报...")

    # 获取 git 改动
    diff = get_git_diff()
    print(f"Git 改动: {diff}")

    # 生成语音脚本
    script = generate_script("commit", model=model, diff=diff)
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        voice = voice or get_tts_voice()
        tts = TTSEngine(voice=voice)
        audio_file = tts.generate(script)
        print(f"生成音频: {audio_file}")

        player = AudioPlayer()
        player.play(audio_file)
        print("播放完成！")
    except Exception as e:
        print(f"语音生成/播放失败: {e}")


def test_tts(voice: str = None) -> None:
    """测试 TTS 功能"""
    print("测试 TTS 功能...")

    test_text = "你好，我是 Live-Sync 语音助手。测试语音生成功能。"

    try:
        voice = voice or get_tts_voice()
        tts = TTSEngine(voice=voice)
        audio_file = tts.generate(test_text)
        print(f"生成音频: {audio_file}")

        player = AudioPlayer()
        player.play(audio_file)
        print("测试完成！")
    except Exception as e:
        print(f"测试失败: {e}")


def test_llm(model: str = None) -> None:
    """测试 LLM 功能"""
    print("测试 LLM 功能...")

    test_prompt = "用一句话介绍 Live-Sync 有声同步工具"

    try:
        script = generate_script("plan", model=model, plan=test_prompt)
        print(f"生成的脚本: {script}")
    except Exception as e:
        print(f"测试失败: {e}")


def main():
    """主入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Live-Sync: 有声同步")
    parser.add_argument("command", choices=["plan-brief", "commit-brief", "test-tts", "test-llm"],
                       help="命令: plan-brief(有声计划), commit-brief(有声汇报), test-tts(测试TTS), test-llm(测试LLM)")
    parser.add_argument("--model", "-m", choices=["minimax", "zhipu", "anthropic"],
                       help="指定模型: minimax, zhipu, anthropic")
    parser.add_argument("--voice", "-v", choices=["male", "female", "enthusiastic"],
                       help="指定音色: male(磁性男声), female(亲和女声), enthusiastic(热情男声)")

    args = parser.parse_args()

    if args.command == "plan-brief":
        # 读取计划内容
        plan = sys.stdin.read()
        if not plan:
            print("错误: 需要提供计划内容")
            print("用法: echo '计划内容' | python live_sync.py plan-brief")
            sys.exit(1)
        plan_brief(plan, model=args.model, voice=args.voice)

    elif args.command == "commit-brief":
        commit_brief(model=args.model, voice=args.voice)

    elif args.command == "test-tts":
        test_tts(voice=args.voice)

    elif args.command == "test-llm":
        test_llm(model=args.model)


if __name__ == "__main__":
    main()
