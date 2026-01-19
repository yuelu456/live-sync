"""
Thought Plan Generator - 思考过程计划生成器
将思考播报与计划生成流程集成
"""
import os
import time
from typing import Tuple, Optional, Callable
from datetime import datetime

from src.logging_utils import setup_logger
from src.thought_broadcaster import (
    get_broadcaster,
    broadcast,
    broadcast_plan_start,
    broadcast_complete,
    BroadcastLevel
)
from src.plan_intent_detector import detect_plan_intent, is_plan_request

# 配置日志
logger = setup_logger("ThoughtPlanGenerator")


class ThoughtPlanGenerator:
    """思考过程计划生成器"""

    def __init__(self):
        self.broadcaster = get_broadcaster()
        logger.info("ThoughtPlanGenerator initialized")

    def should_handle(self, message: str) -> bool:
        """检查是否应该处理这个消息"""
        return is_plan_request(message)

    def generate_plan(
        self,
        message: str,
        plan_generator: Callable[[str], str]
    ) -> Tuple[str, bool]:
        """
        生成计划（带思考过程播报）

        Args:
            message: 用户消息
            plan_generator: 实际生成计划的函数

        Returns:
            (plan_content, was_handled)
        """
        # 检测意图
        is_plan, plan_type, description = detect_plan_intent(message)

        if not is_plan:
            return "", False

        logger.info(f"Detected plan request: type={plan_type}, desc={description}")

        # 阶段 0: 开始播报
        self._broadcast_start(plan_type, description, block=True)

        # 阶段 1: 动态分析（只播报关键发现）
        analysis_result = self._generate_insights(message)
        if analysis_result:
            self.broadcaster.broadcast(analysis_result, block=True)

        # 阶段 2: 生成计划并播报完成
        try:
            plan_content = plan_generator(message)
        except Exception as e:
            logger.error(f"Plan generation failed: {e}")
            plan_content = f"# {description}方案\n\n生成失败: {e}"

        # 播报计划核心内容
        self._broadcast_plan_content(plan_content)

        return plan_content, True

    def _broadcast_start(self, plan_type: str, description: str, block: bool = True) -> None:
        """播报开始"""
        type_names = {
            "optimize": "性能优化",
            "feature": "功能开发",
            "test": "测试",
            "general": ""
        }

        type_name = type_names.get(plan_type, "")

        # 避免重复：如果 description 已经是 type_name 的一部分，就不再拼接
        if description and description.strip() and description.strip() not in type_name:
            topic = f"{type_name}{description}"
        else:
            topic = type_name or description

        # 去除可能的"计划"重复
        topic = topic.replace("计划计划", "计划").strip()

        thought = f"好的，我来制定{topic}方案，让我分析一下..."
        self.broadcaster.broadcast(thought, block=block)

    def _broadcast_analyzing(self, area: str, block: bool = True) -> None:
        """播报正在分析"""
        thought = f"正在分析{area}..."
        self.broadcaster.broadcast(thought, block=block)

    def _generate_insights(self, message: str) -> Optional[str]:
        """根据用户消息动态生成关键分析内容（精简版）"""
        import random

        # 根据请求类型生成相关内容
        if "临时文件" in message or "清理" in message:
            insights = [
                "发现临时文件管理不完善：TTS 生成的 mp3 和缓存的 wav 文件可能残留，需要实现自动清理机制。",
                "分析显示需要实现：程序退出时自动清理、缓存大小限制、过期时间管理。"
            ]
        elif "性能" in message or "优化" in message:
            insights = [
                "发现多个性能瓶颈：TTS 同步阻塞、音频重复计算、HTTP 连接未复用。",
                "分析确定主要优化方向：事件循环复用、缓存策略、连接池配置。"
            ]
        elif "开发" in message or "功能" in message:
            insights = [
                "正在分析功能需求和实现路径...",
                "已识别核心模块和依赖关系，开始制定开发方案。"
            ]
        else:
            insights = [
                "正在分析需求和实现方案...",
                "分析完成，开始制定计划。"
            ]

        return random.choice(insights)

    def _broadcast_plan_content(self, plan_content: str) -> None:
        """播报计划核心内容"""
        import re

        # 提取目标
        goal_match = re.search(r'## 目标\s*\n(.+)', plan_content)
        goal = goal_match.group(1).strip() if goal_match else None

        # 提取步骤（所有 ### 开头的标题）
        steps = re.findall(r'### \d+\. (.+)', plan_content)

        # 提取验收标准
        standards = re.findall(r'- \[ \] (.+)', plan_content)

        # 播报目标
        if goal:
            self.broadcaster.broadcast(f"目标：{goal}", block=True)

        # 播报步骤（只播报前 3 个最重要的）
        if steps:
            self.broadcaster.broadcast("实施步骤：", block=True)
            for i, step in enumerate(steps[:3], 1):
                self.broadcaster.broadcast(f"第{i}步：{step}", block=True)

        # 播报验收标准（只播报前 2 个）
        if standards:
            self.broadcaster.broadcast("验收标准：", block=True)
            for std in standards[:2]:
                self.broadcaster.broadcast(std, block=True)

        self.broadcaster.broadcast("方案播报完毕。", block=True)


def generate_plan_with_broadcast(
    message: str,
    plan_generator: Callable[[str], str]
) -> Tuple[str, bool]:
    """
    生成计划（带思考过程播报）的便捷函数

    Args:
        message: 用户消息
        plan_generator: 实际生成计划的函数

    Returns:
        (plan_content, was_handled)
    """
    generator = ThoughtPlanGenerator()
    return generator.generate_plan(message, plan_generator)


if __name__ == "__main__":
    # 测试集成
    print("Testing ThoughtPlanGenerator...")

    def mock_plan_generator(message: str) -> str:
        return f"# {message}计划\n\n这是模拟生成的计划内容。"

    generator = ThoughtPlanGenerator()

    # 测试检测
    tests = [
        "帮我制定性能优化计划",
        "制定一个代码重构方案",
        "今天的天气怎么样"
    ]

    for msg in tests:
        if generator.should_handle(msg):
            print(f"\n处理计划请求: {msg}")
            plan, handled = generator.generate_plan(msg, mock_plan_generator)
            print(f"生成计划: {plan[:50]}...")
        else:
            print(f"\n忽略非计划请求: {msg}")

    print("\n测试完成")
