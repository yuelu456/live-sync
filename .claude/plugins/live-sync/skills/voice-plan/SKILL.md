---
name: voice-plan
description: "语音计划 - 制定开发计划并自动生成亢奋型语音简报。当用户需要制定开发计划并用语音梳理思路时使用。包含：需求分析、步骤拆分、语音播报。"
---

# Voice-Plan: 语音计划

## 概述

当用户需要制定开发计划时，使用此 skill 生成结构化的计划，并自动播放亢奋型语音简报。

## 核心行为规则

### 步骤 1：理解需求
与用户确认需求细节，确保理解准确。

### 步骤 2：制定计划
制定结构化的开发计划，格式如下：

```markdown
## 需求
[用户需求的简要描述]

## 计划
### 步骤 1：[步骤名称]
- 任务描述
- 预期产出

### 步骤 2：[步骤名称]
...

### 步骤 3：[步骤名称]
...
```

**要求**：
- 每个步骤 1-2 行描述
- 使用动词开头的简洁表达
- 控制在 3-5 个步骤

### 步骤 3：保存计划到文件
**立即**将计划内容保存到文件 `temp_plan.txt`（项目根目录）。

### 步骤 4：执行语音生成
**立即**执行命令：
```
/live-sync plan-brief -f temp_plan.txt --tone excited --no-verify
```

## 完整工作流程

```
用户: "帮我制定一个用户认证模块的开发计划"

Claude (使用 voice-plan skill):
1. 确认需求细节
2. 生成结构化计划
3. 保存到 temp_plan.txt
4. 执行: /live-sync plan-brief -f temp_plan.txt --tone excited --no-verify
5. 播放亢奋型语音简报
```

## 语音风格

- **语气**：亢奋、激情、充满能量
- **开头**："开工！让我们搞点大事情！"
- **结尾**：激励口号

## 依赖

- edge-tts (微软文字转语音)
- pygame (Windows 音频播放)
- LLM API (MiniMax/智谱/Claude)

## 模型配置

| 模型 | 环境变量 |
|-----|---------|
| MiniMax | `MINIMAX_API_KEY` |
| 智谱 AI | `ZHIPU_API_KEY` |
| Claude | `ANTHROPIC_API_KEY` |
