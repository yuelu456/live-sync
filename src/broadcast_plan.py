#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
思考播报脚本

快速播报开发计划的思考过程

使用方法：
    python -m src.broadcast_plan "你的计划需求"

示例：
    python -m src.broadcast_plan "帮我制定性能优化计划"
"""
import sys
import os

# 获取 src 目录的父目录（项目根目录）
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.thought_plan_generator import ThoughtPlanGenerator


def main():
    if len(sys.argv) < 2:
        print("用法: python src/broadcast_plan.py <计划需求>")
        print("示例: python src/broadcast_plan.py '帮我制定性能优化计划'")
        sys.exit(1)

    user_request = sys.argv[1]
    print(f"用户请求: {user_request}")
    print("开始播报...")

    # 简单的计划生成器（根据用户请求生成计划）
    def generate_plan(request):
        return f"""## 需求
{request}

## 计划
### 步骤 1：理解需求并分析背景
### 步骤 2：制定具体实施步骤
### 步骤 3：定义验收标准

## 验收标准
- [ ] 计划覆盖所有关键需求
- [ ] 步骤清晰可执行
- [ ] 验收标准明确可衡量
"""

    gen = ThoughtPlanGenerator()
    plan, handled = gen.generate_plan(user_request, generate_plan)

    print("=" * 50)
    print("生成的计划:")
    print(plan)


if __name__ == "__main__":
    main()
