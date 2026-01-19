"""
Plan Intent Detector - 计划意图检测器
检测用户是否在请求制定计划
"""
import re
from typing import Tuple, Optional


class PlanIntentDetector:
    """计划意图检测器"""

    # 制定计划相关模式
    PLAN_PATTERNS = [
        r"制定.*?计划",
        r"制定.*?方案",
        r"生成.*?计划",
        r"写.*?计划",
        r"帮我.*?计划",
        r"帮我制定",
        r"帮我生成",
        r"做一个.*?计划",
        r"规划.*?一下",
        r"需要.*?计划",
        r"拟.*?计划",
    ]

    # 优化计划模式
    OPTIMIZE_PATTERNS = [
        r"性能优化",
        r"优化.*?计划",
        r"优化.*?方案",
        r"重构",
        r"优化性能",
        r"调优",
    ]

    # 功能计划模式
    FEATURE_PATTERNS = [
        r"新功能",
        r"添加.*?功能",
        r"实现.*?功能",
        r"开发.*?功能",
        r"功能开发",
    ]

    # 测试计划模式
    TEST_PATTERNS = [
        r"测试.*?计划",
        r"测试方案",
        r"测试用例",
    ]

    def __init__(self):
        self._compile_patterns()

    def _compile_patterns(self):
        self._plan_re = [re.compile(p, re.IGNORECASE) for p in self.PLAN_PATTERNS]
        self._optimize_re = [re.compile(p, re.IGNORECASE) for p in self.OPTIMIZE_PATTERNS]
        self._feature_re = [re.compile(p, re.IGNORECASE) for p in self.FEATURE_PATTERNS]
        self._test_re = [re.compile(p, re.IGNORECASE) for p in self.TEST_PATTERNS]

    def detect(self, message: str) -> Tuple[bool, Optional[str], str]:
        """
        检测用户意图

        Args:
            message: 用户消息

        Returns:
            (is_plan_request, plan_type, description)
        """
        # 检查是否为计划请求
        for re_pattern in self._plan_re:
            if re_pattern.search(message):
                # 确定计划类型
                plan_type = self._detect_type(message)
                description = self._extract_description(message)
                return True, plan_type, description

        return False, None, ""

    def _detect_type(self, message: str) -> str:
        """检测计划类型"""
        # 按优先级检测
        for re_pattern in self._optimize_re:
            if re_pattern.search(message):
                return "optimize"

        for re_pattern in self._feature_re:
            if re_pattern.search(message):
                return "feature"

        for re_pattern in self._test_re:
            if re_pattern.search(message):
                return "test"

        return "general"

    def _extract_description(self, message: str) -> str:
        """提取计划描述"""
        # 提取引号内的内容
        match = re.search(r'["""](.+?)["""]', message)
        if match:
            return match.group(1).strip()

        match = re.search(r'[「」](.+?)[「」]', message)
        if match:
            return match.group(1).strip()

        # 或者提取关键词后的内容
        for keyword in ["制定", "优化", "添加", "实现", "生成", "写"]:
            if keyword in message:
                idx = message.index(keyword)
                desc = message[idx + len(keyword):].strip()
                # 清理常见前缀
                for prefix in ["一个", "一下", "个"]:
                    if desc.startswith(prefix):
                        desc = desc[len(prefix):].strip()
                if desc:
                    return desc[:100]  # 限制长度

        return message[:100]

    def is_plan_request(self, message: str) -> bool:
        """快速检查是否为计划请求"""
        for re_pattern in self._plan_re:
            if re_pattern.search(message):
                return True
        return False


def detect_plan_intent(message: str) -> Tuple[bool, Optional[str], str]:
    """检测用户是否在请求制定计划"""
    detector = PlanIntentDetector()
    return detector.detect(message)


def is_plan_request(message: str) -> bool:
    """快速检查是否为计划请求"""
    detector = PlanIntentDetector()
    return detector.is_plan_request(message)


if __name__ == "__main__":
    # 测试意图检测
    print("Testing PlanIntentDetector...")

    tests = [
        ("帮我制定性能优化计划", True, "optimize", "性能优化"),
        ("制定一个代码重构方案", True, "optimize", "代码重构"),
        ("生成用户认证功能开发计划", True, "feature", "用户认证功能开发"),
        ("帮我写一个测试计划", True, "test", "测试"),
        ("帮我制定清理临时文件的开发计划", True, "general", "清理临时文件的开发"),
        ("今天的天气怎么样", False, None, ""),
        ("需要制定一个计划", True, "general", "一个计划"),
    ]

    for msg, expected_is_plan, expected_type, expected_desc in tests:
        is_plan, plan_type, desc = detect_plan_intent(msg)
        result = "PASS" if (is_plan == expected_is_plan and
                           (not is_plan or plan_type == expected_type)) else "FAIL"
        print(f"[{result}] {msg[:30]}... -> is_plan={is_plan}, type={plan_type}, desc={desc}")

    print("\nAll tests completed")
