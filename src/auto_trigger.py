"""
自动触发思考播报模块

提供简洁的自动触发接口，检测用户消息中的计划意图并播报。
"""
import sys
import os
from typing import Tuple, Optional

# 确保 src 目录在路径中
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.dirname(_SCRIPT_DIR)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src.plan_intent_detector import detect_plan_intent, is_plan_request
from src.thought_plan_generator import ThoughtPlanGenerator
from src.logging_utils import setup_logger

logger = setup_logger("AutoTrigger")


class AutoTrigger:
    """自动触发器"""

    def __init__(self):
        self.generator = ThoughtPlanGenerator()

    def check_and_trigger(self, message: str) -> Tuple[bool, Optional[str]]:
        """
        检查消息是否包含计划意图，如果是则触发播报

        Args:
            message: 用户消息

        Returns:
            (was_triggered, response_message)
        """
        if not is_plan_request(message):
            return False, None

        logger.info(f"Detected plan intent in message: {message[:50]}...")

        # 生成播报（使用简单的计划生成器）
        def simple_plan_generator(msg: str) -> str:
            is_plan, plan_type, desc = detect_plan_intent(msg)
            if not is_plan:
                return ""

            type_names = {
                "optimize": "性能优化",
                "feature": "功能开发",
                "test": "测试",
                "general": "开发"
            }
            type_name = type_names.get(plan_type, "开发")

            return f"""## 需求
{desc}

## 计划
### 步骤 1：理解需求并分析背景
### 步骤 2：制定具体实施方案
### 步骤 3：定义验收标准

## 验收标准
- [ ] 覆盖所有关键需求
- [ ] 步骤清晰可执行
- [ ] 验收标准可衡量
"""

        try:
            plan_content, was_handled = self.generator.generate_plan(
                message, simple_plan_generator
            )
            if was_handled:
                return True, "播报完成"
            return False, None
        except Exception as e:
            logger.error(f"Auto-trigger failed: {e}")
            return False, None


def auto_broadcast(message: str) -> bool:
    """
    自动播报用户消息中的计划意图

    Args:
        message: 用户消息

    Returns:
        是否触发了播报
    """
    trigger = AutoTrigger()
    triggered, _ = trigger.check_and_trigger(message)
    return triggered


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="自动触发思考播报")
    parser.add_argument("message", nargs="?", help="用户消息（可选，从 stdin 读取）")
    parser.add_argument("--stdin", action="store_true", help="从 stdin 读取消息")

    args = parser.parse_args()

    if args.stdin:
        message = sys.stdin.read().strip()
    elif args.message:
        message = args.message
    else:
        # 交互模式
        print("输入消息进行自动检测（输入 q 退出）：")
        while True:
            msg = input("> ")
            if msg.lower() in ("q", "quit", "exit"):
                break
            if auto_broadcast(msg):
                print("[已触发播报]")
            else:
                print("[无计划意图]")

    if message:
        if auto_broadcast(message):
            print("播报完成")
        else:
            print("未检测到计划意图")
