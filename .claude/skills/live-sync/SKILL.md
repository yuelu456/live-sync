---
name: live-sync
description: "有声同步 - 让 AI 成为你的项目语音协作者。当需要为代码计划生成语音简报，或在 git commit 后自动生成工作汇报时使用。支持两种场景：(1) Pre-Code Sync - 计划阶段的语音梳理 (2) Post-Commit Sync - 提交后的语音汇报"
---

# Live-Sync: 有声同步

## 概述

让 AI 从"文本框里的助手"变成"有声的项目协作者"，提升开发者的心理获得感。

## 自动触发条件

当出现以下情况时，**应该主动建议**用户使用有声功能：

### 触发条件 1：生成完代码计划后
当完成以下操作后，主动询问是否需要语音简报：
- 生成了实施计划（步骤 1/2/3...）
- 完成了技术方案设计
- 输出了 TODO 列表或里程碑

**触发关键词**：计划完成、方案确定、TODO 列表、技术设计

### 触发条件 2：用户完成 git commit 后
当用户执行了 `git commit` 操作后，自动建议生成语音汇报。

**触发关键词**：commit 完成、已提交、刚刚 commit

## 使用场景

### 场景 1：有声计划 (Pre-Code Sync)
当完成代码计划生成后，调用此功能播放语音简报。

**建议话术**：
> "计划已经生成好了，要不要来一段语音简报帮你梳理思路？"
> "这个方案我可以用语音帮你总结一下，方便你复盘。"
> "我来给你播报一下接下来的实施计划？"

### 场景 2：有声汇报 (Post-Commit Sync)
当完成 git commit 后，调用此功能生成语音汇报。

**建议话术**：
> "这次改动很有价值，要不要生成一段语音汇报？"
> "我来帮你总结一下这次提交，用语音方式方便你向团队同步。"
> "代码已经提交，需要我生成一段工作汇报吗？"

## 工作流程

### Pre-Code Sync
1. 获取 Claude 生成的代码计划
2. 构建"导师"角色 Prompt
3. 调用 LLM 生成 30 秒语音脚本
4. Edge-TTS 生成音频 (zh-CN-YunxiNeural)
5. Windows 播放音频

### Post-Commit Sync
1. git diff --cached --stat 获取改动摘要
2. git log -1 获取提交信息
3. 构建"数字替身"角色 Prompt
4. 调用 LLM 生成汇报脚本
5. Edge-TTS 生成音频
6. Windows 播放音频

## 提示词风格

- **有声计划**: 自信、有逻辑、带一点鼓励
- **有声汇报**: 稳重、强调业务价值、正式汇报风格

## 使用方法

### 方法 1：Claude Code 命令
```
/live-sync plan-brief    # 生成语音计划
/live-sync commit-brief  # 生成语音汇报
```

### 方法 2：Git Hook (自动触发)
安装 post-commit hook 后，每次 commit 自动播放语音汇报：
```bash
python install_hooks.py
```

### 方法 3：管道输入
```bash
echo "计划内容" | python src/live_sync.py plan-brief
```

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
