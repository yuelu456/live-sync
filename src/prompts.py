"""
Prompts - 提示词模板管理
包含有声计划和有声汇报的 Prompt 模板
"""

# 有声计划 Prompt - 导师角色
PROMPT_PLAN = """你是开发者的语音助手。请根据以下代码计划，生成一段 30 秒的语音简报。

计划内容：
{plan}

要求：
- 语气自信、有逻辑、带一点鼓励
- 不要读文件名，要讲业务逻辑和价值
- 开头可以使用："根据你的需求，我计划分三步走..."
- 语言自然，像在和开发者对话
- 长度控制在 50-80 字左右，适合 30 秒朗读
"""

# 有声汇报 Prompt - 数字替身角色
PROMPT_COMMIT = """你是开发者的数字替身。请分析以下 git 改动，生成一段工作汇报脚本。

Git 改动摘要：
{diff}

要求：
- 语气稳重，强调业务价值
- 像在会议室里正式汇报工作
- 不要读文件名，要讲业务影响（如：提高了安全性、减少了冗余）
- 可以使用："老板，这次改动我已经搞定了..."
- 长度控制在 50-80 字左右，适合 30 秒朗读
"""

# 有声计划 Prompt (详细版)
PROMPT_PLAN_DETAILED = """你是开发者的语音助手（导师角色）。

用户即将开始实施以下代码计划：
{plan}

请用"导师"的口吻生成一段语音简报，要求：
1. 语气：自信、有逻辑、带鼓励
2. 内容：梳理计划的关键步骤和注意事项
3. 风格：像导师在指导学生，温暖且专业
4. 长度：约 30 秒的语音内容
5. 开头示例："大猿，根据你的需求，我计划分三步走..."

请直接输出语音脚本内容，不需要额外说明。
"""

# 有声计划 Prompt (亢奋型)
PROMPT_PLAN_EXCITED = """你是开发者的能量伙伴！用户即将开始一个超棒的开发计划，语音要充满干劲和激情！

计划内容：
{plan}

要求：
1. 语气：亢奋、激情、充满能量！像在喊口号一样有感染力
2. 开头示例："开工！让我们搞点大事情！"
3. 结尾：来一句激励的口号！
4. 长度：约 30 秒的语音内容

直接输出语音脚本！"""

# 有声汇报 Prompt (详细版)
PROMPT_COMMIT_DETAILED = """你是开发者的数字替身。

刚完成了 git 提交，改动摘要如下：
{diff}

请用"正式汇报"的口吻生成一段工作汇报，要求：
1. 语气：稳重、强调价值、专业
2. 内容：总结本次改动的业务影响
3. 风格：像在会议室向老板汇报工作
4. 长度：约 30 秒的语音内容
5. 开头示例："老板，这次改动我已经搞定了..."

请直接输出语音脚本内容，不需要额外说明。
"""

# 所有 Prompt 的统一字典
PROMPTS = {
    "plan": PROMPT_PLAN,
    "plan_detailed": PROMPT_PLAN_DETAILED,
    "plan_excited": PROMPT_PLAN_EXCITED,
    "commit": PROMPT_COMMIT,
    "commit_detailed": PROMPT_COMMIT_DETAILED,
}


def get_prompt(prompt_type: str = "plan") -> str:
    """
    获取指定类型的 Prompt

    Args:
        prompt_type: Prompt 类型 ("plan", "plan_detailed", "plan_excited", "commit", "commit_detailed")

    Returns:
        Prompt 模板字符串
    """
    return PROMPTS.get(prompt_type, PROMPTS["plan"])


def get_prompt_by_tone(tone: str = "encouraging", is_plan: bool = True) -> str:
    """
    根据语气类型获取对应的 Prompt

    Args:
        tone: 语气类型 ("encouraging", "excited", "professional")
        is_plan: 是否是计划类型 (True=plan, False=commit)

    Returns:
        Prompt 模板字符串
    """
    tone_map = {
        "encouraging": "plan_detailed" if is_plan else "commit",
        "excited": "plan_excited" if is_plan else "commit",
        "professional": "plan" if is_plan else "commit",
    }
    prompt_key = tone_map.get(tone, "plan" if is_plan else "commit")
    return PROMPTS.get(prompt_key, PROMPTS["plan" if is_plan else "commit"])


def format_prompt(prompt_type: str, **kwargs) -> str:
    """
    格式化 Prompt 模板

    Args:
        prompt_type: Prompt 类型
        **kwargs: 格式化参数

    Returns:
        格式化后的 Prompt
    """
    template = get_prompt(prompt_type)
    return template.format(**kwargs)


if __name__ == "__main__":
    # 测试代码
    print("=== Plan Prompt ===")
    print(format_prompt("plan", plan="1. 修改 auth.ts 解决跨域\n2. 重构路由拦截器"))
    print("\n=== Commit Prompt ===")
    print(format_prompt("commit", diff="3 files changed, 50 insertions(+), 10 deletions(-)"))
