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

from src.tts_engine import TTSEngine
from src.audio_player import AudioPlayer
from src.prompts import format_prompt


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


def generate_script_with_claude(template: str, **kwargs) -> str:
    """
    调用 Claude API 生成语音脚本

    Args:
        template: Prompt 模板
        **kwargs: 格式化参数

    Returns:
        生成的语音脚本
    """
    # 尝试导入 anthropic
    try:
        import anthropic
    except ImportError:
        print("警告: 未安装 anthropic 库，使用默认脚本")
        return "这是测试语音，Claude 集成功能需要安装 anthropic 库。"

    # 获取 API key
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("警告: 未设置 ANTHROPIC_API_KEY 环境变量")
        return "请设置 ANTHROPIC_API_KEY 环境变量以使用 AI 生成功能。"

    # 格式化 Prompt
    prompt = format_prompt(template, **kwargs)

    try:
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()
    except Exception as e:
        print(f"调用 Claude API 失败: {e}")
        return f"生成语音脚本失败: {e}"


def plan_brief(plan: str) -> None:
    """
    有声计划 - 为代码计划生成语音简报

    Args:
        plan: 代码计划内容
    """
    print("正在生成有声计划...")

    # 生成语音脚本
    script = generate_script_with_claude("plan", plan=plan)
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        tts = TTSEngine(voice="male")
        audio_file = tts.generate(script)
        print(f"生成音频: {audio_file}")

        player = AudioPlayer()
        player.play(audio_file)
        print("播放完成！")
    except Exception as e:
        print(f"语音生成/播放失败: {e}")


def commit_brief() -> None:
    """有声汇报 - 为 git commit 生成语音汇报"""
    print("正在生成有声汇报...")

    # 获取 git 改动
    diff = get_git_diff()
    print(f"Git 改动: {diff}")

    # 生成语音脚本
    script = generate_script_with_claude("commit", diff=diff)
    print(f"语音脚本: {script}")

    # 生成并播放语音
    try:
        tts = TTSEngine(voice="male")
        audio_file = tts.generate(script)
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


def main():
    """主入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Live-Sync: 有声同步")
    parser.add_argument("command", choices=["plan-brief", "commit-brief", "test"],
                       help="命令: plan-brief(有声计划), commit-brief(有声汇报), test(测试)")

    args = parser.parse_args()

    if args.command == "plan-brief":
        # 读取计划内容
        plan = sys.stdin.read()
        if not plan:
            print("错误: 需要提供计划内容")
            print("用法: echo '计划内容' | python live_sync.py plan-brief")
            sys.exit(1)
        plan_brief(plan)

    elif args.command == "commit-brief":
        commit_brief()

    elif args.command == "test":
        test_tts()


if __name__ == "__main__":
    main()
