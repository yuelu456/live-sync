---
name: live-sync
description: "有声同步 - 让 AI 成为你的项目语音协作者。当需要为代码计划生成语音简报，或在 git commit 后自动生成工作汇报时使用。支持两种场景：(1) Pre-Code Sync - 计划阶段的语音梳理 (2) Post-Commit Sync - 提交后的语音汇报"
---

# Live-Sync: 有声同步

## 概述

让 AI 从"文本框里的助手"变成"有声的项目协作者"，提升开发者的心理获得感。

## 核心行为规则

**重要**：当满足以下条件时，**必须立即执行**语音生成，而不是询问用户。

### 规则 1：生成代码计划后
当生成了实施计划（步骤 1/2/3...）后，**立即执行**：
```
/live-sync plan-brief -f 计划文件.txt --tone excited --no-verify
```

**执行方式**（Claude 应该）：
1. 将计划内容保存到临时文件（如 `temp_plan.txt`）
2. 立即执行命令：`/live-sync plan-brief -f temp_plan.txt --tone excited --no-verify`
3. 使用 `--tone excited` 生成亢奋型语音
4. 使用 `--no-verify` 跳过确认弹窗

### 规则 2：用户完成 git commit 后
当用户执行了 `git commit` 后，**立即执行**：
```
/live-sync commit-brief --no-verify
```
无需额外参数，命令会自动读取 git 信息。

## 使用场景

### 场景 1：有声计划 (Pre-Code Sync)
当完成代码计划生成后，**立即**保存到 `temp_plan.txt` 并**立即执行**语音生成。

**示例流程**：
1. 用户请求："帮我制定一个开发计划"
2. Claude 生成计划内容
3. Claude **立即**将计划保存到 `temp_plan.txt`
4. Claude **立即**执行：`/live-sync plan-brief -f temp_plan.txt --tone excited --no-verify`
5. 自动播放亢奋型语音简报

### 场景 2：有声汇报 (Post-Commit Sync)
当完成 git commit 后，**立即调用** `/live-sync commit-brief --no-verify`。

**示例流程**：
1. 用户执行 `git commit -m "xxx"`
2. Claude 检测到 commit 完成
3. Claude **立即**执行：`/live-sync commit-brief --no-verify`
4. 自动播放语音汇报

## 命令使用

### Pre-Code Sync 命令
```bash
# 亢奋型语音（推荐）
/live-sync plan-brief -f 计划文件.txt --tone excited --no-verify

# 鼓励型语音（默认）
/live-sync plan-brief -f 计划文件.txt --tone encouraging --no-verify

# 专业型语音
/live-sync plan-brief -f 计划文件.txt --tone professional --no-verify
```

### Post-Commit Sync 命令
```bash
/live-sync commit-brief --no-verify
```
命令会自动读取最近一次 commit 的信息。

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
