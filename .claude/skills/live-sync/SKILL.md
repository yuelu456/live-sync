---
name: live-sync
description: "有声同步 - 让 AI 成为你的项目语音协作者。当需要为代码计划生成语音简报，或在 git commit 后自动生成工作汇报时使用。支持两种场景：(1) Pre-Code Sync - 计划阶段的语音梳理 (2) Post-Commit Sync - 提交后的语音汇报"
---

# Live-Sync: 有声同步

## 概述

让 AI 从"文本框里的助手"变成"有声的项目协作者"，提升开发者的心理获得感。

## 使用场景

### 场景 1：有声计划 (Pre-Code Sync)
当完成代码计划生成后，调用此功能播放语音简报。

### 场景 2：有声汇报 (Post-Commit Sync)
当完成 git commit 后，调用此功能生成语音汇报。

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

## 依赖

- edge-tts (微软文字转语音)
- pygame (Windows 音频播放)
