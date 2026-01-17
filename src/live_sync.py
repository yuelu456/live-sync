"""
Live-Sync Main Entry - 有声同步主入口
提供 plan-brief 和 commit-brief 两个核心功能
"""
import subprocess
import sys
import os
import re

# Windows 终端编码支持
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加 src 目录到 Python 路径
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_SCRIPT_DIR, '..'))

from src.tts_engine import TTSEngine
from src.audio_player import AudioPlayer
from src.prompts import format_prompt
from src.llm_client import LLMClient, ModelType


def remove_emoji(text: str) -> str:
    """移除文本中的 emoji"""
    emoji_pattern = re.compile("["
        u"\U0001F600-\U0001F64F"  # emoticons
        u"\U0001F300-\U0001F5FF"  # symbols & pictographs
        u"\U0001F680-\U0001F6FF"  # transport & map symbols
        u"\U0001F1E0-\U0001F1FF"  # flags
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        "]+", flags=re.UNICODE)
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

    # 获取模型类型
    model_type = ModelType(model.lower()) if model else None

    # 调用 LLM
    client = LLMClient(model_type)
    print(f"使用模型: {client.model_type.value} ({client.config['model']})")

    return client.generate(prompt)


def plan_brief(plan: str, model: str = None) -> None:
    """
    有声计划 - 为代码计划生成语音简报

    Args:
        plan: 代码计划内容
        model: 模型选择
    """
    print("正在生成有声计划...")

    # 生成语音脚本
    script = generate_script("plan", model=model, plan=plan)
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        tts = TTSEngine(voice="male")
        # 移除 emoji，避免 TTS 解析错误
        clean_script = remove_emoji(script)
        audio_file = tts.generate(clean_script)
        print(f"生成音频: {audio_file}")

        player = AudioPlayer()
        player.play(audio_file)
        print("播放完成！")
    except Exception as e:
        print(f"语音生成/播放失败: {e}")


def commit_brief(model: str = None) -> None:
    """
    有声汇报 - 为 git commit 生成语音汇报

    Args:
        model: 模型选择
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
        tts = TTSEngine(voice="male")
        # 移除 emoji，避免 TTS 解析错误
        clean_script = remove_emoji(script)
        audio_file = tts.generate(clean_script)
        print(f"生成音频: {audio_file}")

        player = AudioPlayer()
        player.play(audio_file)
        print("播放完成！")
    except Exception as e:
        print(f"语音生成/播放失败: {e}")


def test_tts() -> None:
    """测试 TTS 功能"""
    print("测试 TTS 功能...")

    test_text = "你好，我是 Live-Sync 语音助手。测试语音生成功能。"

    try:
        tts = TTSEngine(voice="male")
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

    args = parser.parse_args()

    if args.command == "plan-brief":
        # 读取计划内容
        plan = sys.stdin.read()
        if not plan:
            print("错误: 需要提供计划内容")
            print("用法: echo '计划内容' | python live_sync.py plan-brief")
            sys.exit(1)
        plan_brief(plan, model=args.model)

    elif args.command == "commit-brief":
        commit_brief(model=args.model)

    elif args.command == "test-tts":
        test_tts()

    elif args.command == "test-llm":
        test_llm(model=args.model)


if __name__ == "__main__":
    main()
