"""
使用示例：如何在 Claude Code 中实现自动建议

由于 Claude Code 的 Skill 机制是基于语义理解的，
我们可以通过以下方式让 AI 自动建议使用 Live-Sync：

## 方法 1：在 SKILL.md 中定义触发条件 (已完成)

Claude 会根据 SKILL.md 中的描述自动判断何时触发建议。

## 方法 2：手动调用 auto_suggest.py

在对话中，如果检测到计划或 commit，可以手动建议：
"""

from src.auto_suggest import AutoSuggest, get_suggestion_for_context


def example_plan_detection():
    """示例：检测代码计划"""
    plan_text = """
    根据你的需求，我计划分三步走：
    1. 修改 auth.ts 解决跨域
    2. 重构路由拦截器
    3. 重点提醒：这里的旧逻辑可能会导致 token 失效
    """

    suggester = AutoSuggest()
    if suggester.should_suggest_plan(plan_text):
        print("检测到计划，AI 应该建议：")
        print(suggester.get_plan_suggestion())


def example_commit_detection():
    """示例：检测 git commit"""
    commit_text = "我已经完成了 git commit -m '优化性能'"

    suggester = AutoSuggest()
    if suggester.should_suggest_commit(commit_text):
        print("检测到 commit，AI 应该建议：")
        print(suggester.get_commit_suggestion())


def example_context_analysis():
    """示例：分析上下文并给出建议"""
    context = """
    用户：帮我看看这个功能怎么实现
    AI：好的，我来分析一下。我的计划如下：

    1. 首先调研现有代码结构
    2. 然后设计实现方案
    3. 最后编写测试用例

    现在开始实施第一步...
    """

    suggestion = get_suggestion_for_context(context)
    if suggestion:
        print("根据上下文，AI 应该建议：")
        print(f'>> {suggestion}')


if __name__ == "__main__":
    print("=" * 60)
    print("Live-Sync 自动建议测试")
    print("=" * 60)

    print("\n【示例 1：检测代码计划】")
    example_plan_detection()

    print("\n【示例 2：检测 commit】")
    example_commit_detection()

    print("\n【示例 3：上下文分析】")
    example_context_analysis()

    print("\n" + "=" * 60)
    print("提示：在 Claude Code 中，这些建议会由 AI 自动判断并输出")
    print("=" * 60)
