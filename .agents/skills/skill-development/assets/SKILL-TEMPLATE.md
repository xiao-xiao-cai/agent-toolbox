---
name: [skill-name]                          # 必填：kebab-case，1-64字符，与目录名一致
description: >                               # 必填：中英双语触发词 + 排除条件
  [中文描述 Skill 的功能和适用场景]。
  Use when [触发条件/关键词] to [目标行动] by [核心操作] while [重要限制].
  Do NOT use when [排除场景].
allowed-tools: Read, Write, Edit, Bash       # 可选：逗号分隔（CodeBuddy兼容）
license: MIT                                 # 可选
---

# [Skill 名称]

## Overview
[1-3 句定位说明：这个 Skill 的触发条件和目标；不要摘要输入材料]

## Default Rules
- [每次触发都必须遵守的规则]

## Workflow

### Step 1: [第一步名称]
[具体操作指令或代码示例]

### Step 2: [第二步名称]
[具体操作指令或代码示例]

### Step 3: [第三步名称]
[具体操作指令或代码示例]

## Output Format
[输出模板或格式要求，使用代码块展示]

## Gotchas
- [AI 最容易犯的错误 1 — 为什么容易犯，应该怎么做]
- [AI 最容易犯的错误 2 — 为什么容易犯，应该怎么做]
- [AI 最容易犯的错误 3 — 为什么容易犯，应该怎么做]

## Runtime Rules (optional)
仅当存在特定运行时情境的补充规则时添加：
- `{baseDir}/references/[topic]-rules.md`：[读取条件和可执行规则]
