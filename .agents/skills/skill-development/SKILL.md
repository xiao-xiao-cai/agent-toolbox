---
name: skill-development
description: >
  创建和优化 AI Agent SKILL.md 文件的完整指南。涵盖编写规范、设计模式、反模式避坑和质量检查清单。 Use when users ask
  to create, write, or author a new skill, improve an existing skill, or ask
  about SKILL.md format and best practices. Includes distilling documents,
  SOPs, and recurring operations into pure AI-usage rules after confirming
  scope; do not turn source material into a summary. Do NOT use for general AI agent
  development unrelated to skill creation.
allowed-tools: Read, Write, Edit, Bash, Glob
disable: true
---

# Skill Development Guide

指导 AI Agent 创建高质量 SKILL.md 文件的完整工作流。本 Skill 实践自身倡导的原则：渐进式披露（核心流程在正文，详细规范在 references/）、代码先于文字、规则优于摘要、Gotchas 防翻车。

---

## Quick Start — 5 分钟创建第一个 Skill

```yaml
---
name: my-first-skill
description: 当用户想 [做某事] 时使用，[一句话描述能力边界]。
---

# My First Skill

## 步骤
1. [第一步做什么]
2. [第二步做什么]
3. [第三步做什么]

## Gotchas
- [AI 最容易犯的错误 1]
- [AI 最容易犯的错误 2]
```

保存到 `.claude/skills/my-first-skill/SKILL.md` 即可生效。Claude Code、Cursor、Windsurf 三平台自动可用。

---

## Phase 1: Discovery — 需求收集

在动手写之前，先回答以下 5 个问题：

| # | 问题 | 为什么重要 |
|---|------|----------|
| 1 | **这个 Skill 解决什么问题？** | 定义单一职责（1 Skill = 1 问题） |
| 2 | **AI 什么时候应该自动触发？** | 写入 description 的触发词 |
| 3 | **什么时候不应该触发？** | 写入 description 的排除条件 |
| 4 | **AI 需要什么领域知识？** | 决定 references/ 内容 |
| 5 | **输出格式是什么？** | 决定 Body 中的模板/代码示例 |

### 蒸馏请求：先检查结构，再确认范围

当用户要求从文档、既有流程或常用操作创建 Skill 时，立即读取 `{baseDir}/references/distillation.md`，再读取材料的标题、目录或操作边界，列出可选范围；这是结构检查，不是语义提取。然后必须确认：
- 覆盖的任务和明确不覆盖的范围；
- 每次触发都必须遵守的默认规则；
- 是否存在仅在特定运行时情境才需要读取的补充规则。

范围未经确认时，只允许检查结构并提问，不得提取语义内容或创建产物。

**判断 Skill vs MCP**：
- 内部方法论（怎么做）→ Skill
- 外部 API/工具接入（用什么）→ MCP
- 纯文字即时指令 → Prompt（不需要 Skill）

---

## Phase 2: Design — 结构设计

### 选择设计模式

| 模式 | 适用场景 | Body 结构 |
|------|---------|----------|
| **线性流程** | 部署、安装、迁移 | 前置条件 → 步骤 1/2/3 → 降级 → 故障排除 |
| **决策树+按需加载** | 平台选型、诊断 | 认证 → 决策树 → 按需读取 references/ |
| **循环迭代** | TDD、代码审查 | 铁律 → 循环体(执行→验证→改进) → 确认清单 |
| **接力棒循环** | 跨 session 项目 | 读接力棒 → 执行 → 更新接力棒 → 写接力棒 |
| **多阶段+检查点** | 复杂多周流程 | 阶段模板(活动→产出→决策) → 子 Skill 编排 |
| **强制性流水线** | 大型开发项目 | 不可跳过的步骤门禁 + 子代理执行 |
| **目标驱动** | Bug 修复、重构 | 成功标准 → AI 自主迭代直到达标 |
| **Grilling 质询** | 需求对齐 | AI 主动提问 → 消除模糊 → 再动手 |
| **共享语言** | 长期维护项目 | CONTEXT.md + ADR 减少重复解释 |
| **子代理驱动** | 大功能开发 | 主代理制定计划 → 子代理逐任务执行 → 两阶段审查 |

> 详细模式说明和反模式避坑指南见 `references/design-patterns.md`

### 规划目录结构

```
my-skill/
├── SKILL.md              ← 唯一必需（<500 行）
├── scripts/              ← 可选：确定性执行的自动化脚本
├── references/           ← 可选：AI 按需读取的参考文档
└── assets/               ← 可选：模板、配置等资源文件
```

**内容分配原则**：
- SKILL.md 正文 → 每次触发都适用的 AI 使用规则、流程、约束和验证标准
- 产出 Skill 的 references/ → 可选；仅放特定运行时情境按需读取的补充规则
- scripts/ → 需要确定性执行的逻辑（脚本比 AI 生成代码更可靠）
- assets/ → 配置模板、JSON Schema

本 Skill 自身的 references/ 用于编写阶段按需读取的规范；以上 references/ 规则针对正在创建的目标 Skill。蒸馏型 Skill 的输入材料只用于规则化，不进入产物；不得保留叙述性原文、摘要、背景、来源或文件路径，但可保留执行规则所需的命令、字段名、阈值和固定值。

### 规划 SKILL.md 大纲

写下 Body 的段落标题和每段预估行数。总行数必须 <500。超过就该拆成多个 Skill。

---

## Phase 3: Implementation — 编写实施

### Step 1: 编写 Frontmatter

```yaml
---
name: skill-name                       # 必填：kebab-case，1-64字符，与目录名一致
description: >                          # 必填：中英双语触发词 + 排除条件
  [中文描述]。
  Use when [触发条件] to [目标] by [核心操作] while [限制].
  Do NOT use when [排除场景].
allowed-tools: Read, Write, Bash        # 可选：逗号分隔（CodeBuddy兼容）
license: MIT                            # 可选
---
```

**description 是灵魂** — 它决定 AI 是否能正确触发。写差了等于白写。

> 跨平台字段差异详见 `references/writing-spec.md`

### Step 2: 编写 Body

Body 结构模板（按需裁剪）：

```markdown
# Skill 名称

## Overview
[1-3 句定位说明]

## Workflow
### Step 1: [第一步]
[具体操作指令或代码示例]

### Step 2: [第二步]
[具体操作指令或代码示例]

## Output Format
[输出模板/格式要求]

## Gotchas
- [AI 最容易犯的错误 1]
- [AI 最容易犯的错误 2]
```

**编写原则**：

| 原则 | 一句话 | 优先级 |
|------|--------|:--:|
| **代码先于文字** | 用命令/模板代替冗长描述 | 最高 |
| **目标驱动优于指令驱动** | 给成功标准而非步骤清单 | 高 |
| **强制性优于建议性** | "必须"而非"建议" | 高 |
| **每个 Skill 只干一件事** | 超过 500 行就该拆 | 高 |
| **规则优于摘要** | 将资料转成触发、动作、决策、约束、例外和验证 | 高 |
| **Gotchas 防翻车** | 写 AI 最容易犯的错误 | 最高 |

蒸馏型 Skill 未确认范围时，只提问；确认后默认将所有规则写入 SKILL.md。若默认规则过长，应拆分 Skill，而不是移入 references/。

**代码先于文字示例**：

```markdown
# Bad — 纯文字描述
检查代码中是否有硬编码密钥，搜索包含 password、secret 等关键词的行...

# Good — 代码 + 命令
## 检查硬编码密钥
!`grep -rn "password\|secret\|api_key" src/ --include="*.py" | grep -v test`
有匹配则标记为安全风险。
```

AI 读代码的准确度远高于读自然语言。

### Step 3: 创建 scripts/（如需要）

脚本编写五原则：

| 原则 | 说明 |
|------|------|
| 确定性输出 | 相同输入 → 相同输出 |
| 命令行参数化 | 所有配置通过参数传入 |
| 退出码规范 | 成功 0，失败非 0 |
| stdout 为结果 | 结果 stdout，错误 stderr |
| 自说明 | `--help` 输出清晰用法 |

SKILL.md 中引用：`python {baseDir}/scripts/validate.py --config ./config.json`

### Step 4: 创建 references/（仅特定运行时规则需要时）

仅当某些规则只在特定运行时情境需要时，才创建 references/。SKILL.md 中必须用简短引用说明读取条件：

每个目标 Skill reference 只能包含可执行规则及其读取条件；不得包含来源、叙述性原文、摘要、背景或默认规则。规则所需的命令、字段名、阈值和固定值可以保留。

```markdown
## 运行时补充规则
当满足特定运行时条件时，读取 `{baseDir}/references/<topic>-rules.md`。
```

**关键**：references/ 保持一层深度（SKILL.md → references/ 文件），避免深层嵌套。

### Step 5: 创建 assets/（如需要）

放配置模板、JSON Schema 等结构化资源。AI 在生成代码时直接引用保证符合规范。

---

## Phase 4: Verification — 质量验证

### 15 项质量检查清单

| # | 检查项 | 通过标准 |
|---|--------|---------|
| 1 | description 有触发条件 + 能力边界 + 排除条件？ | 中英双语、含 Use when / Do NOT use |
| 2 | name 是 kebab-case（1-64 字符）？ | 与目录名一致 |
| 3 | SKILL.md < 500 行？ | 超过就该拆 |
| 4 | 每个 Skill 只解决一个问题？ | 单一职责 |
| 5 | 有代码示例/命令模板而非纯文字？ | 代码先于文字 |
| 6 | 有 Gotchas 部分？ | 列出 AI 易犯错误 |
| 7 | 可选 reference 只包含特定运行时规则，并写明读取条件？ | 不含默认规则或输入材料 |
| 8 | 确定性操作写成 scripts/？ | 脚本 > AI 生成 |
| 9 | description 有负面触发条件？ | 不适用场景明确 |
| 10 | 工具依赖已声明（allowed-tools）？ | 不假设工具已安装 |
| 11 | 流程该"强制"而非"建议"？ | 安全/合规类必须强制 |
| 12 | 可用"成功标准"替代"步骤指令"？ | 目标驱动模式 |
| 13 | 需要 CONTEXT.md 共享语言？ | 长期项目考虑建立 |
| 14 | 在 3 个场景测试过？ | 正常/边缘/不适用 |
| 15 | 蒸馏型 Skill 已确认范围且只保留规则？ | 不含原文、摘要、背景、来源或文件路径 |

### 三场景测试

| 场景 | 测试什么 |
|------|---------|
| **正常场景** | AI 正确触发、按流程执行、产出达标 |
| **边缘场景** | 大文件/异常输入/边界条件时 Gotchas 是否生效 |
| **不适用场景** | description 的排除条件是否阻止误触 |

蒸馏型测试：是否先检查结构并列候选、再等待确认；确认后产物是否只保留规则，同时保留必要的可执行字面量。

---

## Gotchas

1. **不要写全能型 Skill** — 超过 500 行、涵盖多个职责 → 拆分
2. **不要用纯文字描述操作** — AI 读代码/命令比读自然语言准确 10 倍
3. **不要凭经验直接写** — 先调研最佳实践，基于调研结果写质量翻倍
4. **不要忘记负面触发条件** — "Do NOT use when..." 和触发条件同等重要
5. **不要假设工具已安装** — 在 allowed-tools 中声明，或在步骤中写安装命令
6. **不要把外部 API 调用细节写在 Skill 中** — 那是 MCP 的职责
7. **不要把内部知识做成 MCP Server** — 那是 Skill 的职责
8. **不要全部用指令驱动** — 给成功标准让 AI 自主迭代，比列步骤更有效
9. **不要忽略 CONTEXT.md** — 长期项目建共享语言，减少 ~75% token 消耗
10. **不要"建议"而要"必须"** — 安全合规类 Skill 用强制措辞，AI 会跳过"建议"
11. **不要把蒸馏写成摘要** — 输入材料只用于规则化；叙述性内容不得进入产物，必要的可执行字面量可以保留

---

## Reference Navigation

按需读取以下参考文档，不要一次性全部加载：

| 文件 | 内容 | 何时读取 |
|------|------|---------|
| `{baseDir}/references/writing-spec.md` | Frontmatter 字段矩阵、跨平台差异、scripts/references/规范、变量占位符、内联命令、9 大编写技巧、完整示例 | 写 SKILL.md 需要查具体字段或写法时 |
| `{baseDir}/references/distillation.md` | 将文档或常用操作转换为纯 AI 使用规则的流程与检查清单 | 新 Skill 以文档、SOP、笔记或常用操作为输入时 |
| `{baseDir}/references/design-patterns.md` | 10 种设计模式详解、8 个反模式、Skill vs MCP 边界、开发工作流 | 选择设计模式或避坑时 |
| `{baseDir}/references/four-pillars.md` | 4 大开源仓库深度分析、设计哲学演进、场景推荐 | 参考顶级 Skill 设计方法论时 |
| `{baseDir}/references/ecosystem.md` | SkillsMP 生态、跨平台兼容矩阵、Harness Engineering、行业趋势 | 了解分发渠道或跨平台策略时 |

空白模板文件：`{baseDir}/assets/SKILL-TEMPLATE.md` — 可直接复制使用。
