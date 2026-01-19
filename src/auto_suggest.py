"""
Auto Suggest - 自动建议模块
检测当前上下文，自动建议使用 Live-Sync 功能
"""

import re
from typing import Optional


class AutoSuggest:
    """自动建议器"""

    # 触发模式（字符串列表）
    PLAN_PATTERNS_STR = [
        r"计划(.*?)如下",
        r"分(.*?)步走",
        r"第一步|第二步|第三步",
        r"TODO|todo",
        r"实施计划",
        r"技术方案",
        r"里程碑",
        r"步骤.*?如下",
        r"我计划",
        r"接下来",
    ]

    COMMIT_PATTERNS_STR = [
        r"已经提交",
        r"commit",
        r"已提交",
        r"刚刚 commit",
        r"git commit",
    ]

    # 预编译正则表达式（类级别缓存）
    _PLAN_PATTERNS = None
    _COMMIT_PATTERNS = None

    # 建议话术
    PLAN_SUGGESTIONS = [
        "计划已经生成好了，要不要来一段语音简报帮你梳理思路？",
        "这个方案我可以用语音帮你总结一下，方便你复盘。",
        "我来给你播报一下接下来的实施计划？",
        "需要我生成一段语音简报吗？",
        "要不要听听我用语音总结的实施计划？",
    ]

    COMMIT_SUGGESTIONS = [
        "这次改动很有价值，要不要生成一段语音汇报？",
        "我来帮你总结一下这次提交，用语音方式方便你向团队同步。",
        "代码已经提交，需要我生成一段工作汇报吗？",
        "要不要来一段语音汇报，总结这次改动的价值？",
    ]

    def __init__(self):
        # 延迟初始化正则表达式（只在第一次需要时编译）
        self.last_plan_detected = False
        self.last_commit_detected = False

    @classmethod
    def _get_plan_patterns(cls):
        """获取预编译的计划检测正则表达式"""
        if cls._PLAN_PATTERNS is None:
            cls._PLAN_PATTERNS = [re.compile(p, re.IGNORECASE) for p in cls.PLAN_PATTERNS_STR]
        return cls._PLAN_PATTERNS

    @classmethod
    def _get_commit_patterns(cls):
        """获取预编译的 commit 检测正则表达式"""
        if cls._COMMIT_PATTERNS is None:
            cls._COMMIT_PATTERNS = [re.compile(p, re.IGNORECASE) for p in cls.COMMIT_PATTERNS_STR]
        return cls._COMMIT_PATTERNS

    def detect_plan(self, text: str) -> bool:
        """
        检测是否包含代码计划

        Args:
            text: 待检测的文本

        Returns:
            如果检测到计划返回 True
        """
        for pattern in self._get_plan_patterns():
            if pattern.search(text):
                self.last_plan_detected = True
                return True
        return False

    def detect_commit(self, text: str) -> bool:
        """
        检测是否提及 git commit

        Args:
            text: 待检测的文本

        Returns:
            如果检测到 commit 返回 True
        """
        for pattern in self._get_commit_patterns():
            if pattern.search(text):
                self.last_commit_detected = True
                return True
        return False

    def should_suggest_plan(self, text: str) -> bool:
        """
        检测是否应该建议有声计划

        Args:
            text: 上下文文本

        Returns:
            如果应该建议返回 True
        """
        return self.detect_plan(text)

    def should_suggest_commit(self, text: str) -> bool:
        """
        检测是否应该建议有声汇报

        Args:
            text: 上下文文本

        Returns:
            如果应该建议返回 True
        """
        return self.detect_commit(text)

    def get_plan_suggestion(self) -> str:
        """获取有声计划建议话术"""
        import random
        return random.choice(self.PLAN_SUGGESTIONS)

    def get_commit_suggestion(self) -> str:
        """获取有声汇报建议话术"""
        import random
        return random.choice(self.COMMIT_SUGGESTIONS)

    def analyze_and_suggest(self, text: str) -> Optional[str]:
        """
        分析文本并返回合适的建议

        Args:
            text: 上下文文本

        Returns:
            建议话术，如果没有建议返回 None
        """
        if self.should_suggest_plan(text):
            return self.get_plan_suggestion()
        if self.should_suggest_commit(text):
            return self.get_commit_suggestion()
        return None


def get_suggestion_for_context(context: str) -> Optional[str]:
    """
    根据上下文获取建议

    Args:
        context: 对话上下文

    Returns:
        建议话术或 None
    """
    suggester = AutoSuggest()
    return suggester.analyze_and_suggest(context)


if __name__ == "__main__":
    # 测试代码
    suggester = AutoSuggest()

    test_cases = [
        "好的，我来帮你实施这个计划：\n1. 修改 auth.ts 解决跨域问题\n2. 重构路由拦截器\n3. 测试验证",
        "我已经完成了 git commit -m '优化性能'",
        "让我来总结一下今天的进度",
        "下一步我打算这样做：首先是调研，然后是实现，最后测试",
    ]

    for case in test_cases:
        suggestion = suggester.analyze_and_suggest(case)
        print(f"输入: {case[:50]}...")
        print(f"建议: {suggestion}")
        print()
