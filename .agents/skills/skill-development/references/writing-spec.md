# SKILL.md 编写规范大全

> 详细规范参考 — 从 Frontmatter 到脚本，从 description 到 Gotchas

---

## 1. 渐进式加载原理

```
┌─────────────────────────────────────────┐
│  L1: Metadata (name + description)       │ ← 常驻上下文 (~100 tokens)
│  AI 看这个决定是否调用                      │
├─────────────────────────────────────────┤
│  L2: SKILL.md Body                       │ ← 触发时加载 (<500行, <5K tokens)
│  AI 读这个了解怎么干                        │
├─────────────────────────────────────────┤
│  L3: references/ scripts/ assets/        │ ← 按需读取
│  AI 需要细节时才去看                        │
└─────────────────────────────────────────┘
```

**为什么这么设计**：上下文窗口是公共资源，需要跟系统 Prompt、对话历史、代码文件共享。如果 10 个 Skill 全部内容都常驻上下文，Token 直接爆了。

---

## 2. Frontmatter 字段详解

### 2.1 完整字段清单

| 字段 | 必填 | 说明 | 约束与示例 |
|------|:--:|------|-----------|
| `name` | ✅ | Skill 唯一标识 | 小写+连字符，1-64 字符，与目录名一致。如 `code-review` |
| `description` | ✅ | 告诉 AI 何时使用 | 1-1024 字符。**最重要字段，决定命中率** |
| `allowed-tools` | 否 | 允许使用的工具白名单 | 逗号分隔。如 `Read, Bash(grep:*), Glob` |
| `disable-model-invocation` | 否 | `true` 时禁止 AI 自动调用 | 仅手动 `/skill-name` 触发 |
| `user-invocable` | 否 | `false` 时从菜单隐藏 | 仅供 AI 内部调用 |
| `context` | 否 | `fork` = 在隔离子代理中执行 | fork / 默认 |
| `agent` | 否 | 指定子代理类型 | 仅 `context: fork` 时有效 |
| `model` | 否 | 指定执行模型 | 如 `claude-sonnet-4` |
| `license` | 否 | 许可证 | MIT、Apache-2.0 等 |
| `hooks` | 否(Beta) | 前置/后置/停止 Hook | 仅 `context: fork` 时生效 |

### 2.2 跨平台字段支持矩阵

| 字段 | Anthropic 标准 | CodeBuddy | OpenAI Codex | 说明 |
|------|:--:|:--:|:--:|------|
| `name` (1-64 字符) | ✅ 必填 | ✅ | ✅ ≤64 字符 | kebab-case，必须与目录名匹配 |
| `description` (1-1024 字符) | ✅ 必填 | ✅ | ✅ | 决定触发命中率 |
| `license` | ✅ 可选 | ✅ | ✅ | Apache-2.0 / MIT 等 |
| `compatibility` | ✅ 可选 | — | — | 环境要求 |
| `metadata` | ✅ 可选 | — | — | 自定义键值 |
| `allowed-tools` | ⚠️ 实验性 | ✅ | — | **空格分隔**(标准) / **逗号分隔**(CodeBuddy) |
| `disable-model-invocation` | ❌ | ✅ 特有 | — | 禁止 AI 自动调用 |
| `user-invocable` | ❌ | ✅ 特有 | — | 从 `/` 菜单隐藏 |
| `context: fork` | ❌ | ✅ 特有 | — | 在独立 subagent 中执行 |
| `agent` | ❌ | ✅ 特有 | — | 指定 subagent 类型 |
| `model` | ❌ | ✅ 特有 | — | 指定执行模型 |
| `hooks` (frontmatter) | ❌ | ✅ 特有(Beta) | — | 仅 `context: fork` 时生效 |
| `command` | ❌ | ❌ | ✅ 特有 | 注册为斜杠命令 |

### 2.3 name 约束

- 不能大写、不能以 `-` 开头/结尾、不能含 `--`
- 必须与目录名一致（`skill-development/SKILL.md` → `name: skill-development`）

### 2.4 跨平台兼容写法

一份 SKILL.md 的写法，让它在所有平台都能用：

```yaml
---
name: my-skill
description: >
  完整描述技能功能和使用场景。
  Use when [触发条件]. Do NOT use when [排除场景].
license: MIT
allowed-tools: Read, Bash(grep:*), Bash(find:*)  # 用逗号分隔（CodeBuddy兼容）
---
```

**要点**：
1. 只用标准字段（name + description），扩展字段按需添加
2. allowed-tools 用逗号分隔 — CodeBuddy 用逗号，标准用空格。逗号在两平台都能工作
3. description 写详细 — 包含中英文触发词、功能清单、负面条件
4. 放 `.claude/skills/` — Claude Code、Cursor、Windsurf 三平台自动可用

---

## 3. description 编写 — 决定命中率的核心

> AI 靠 description 决定什么时候调用你的 Skill。**写差了等于白写。**

### 3.1 推荐模板

```
Use when [触发条件/关键词] to [目标行动] by [核心操作] while [重要限制]
```

### 3.2 质量对比

| 等级 | description | 问题 |
|------|-------------|------|
| ❌ 差 | `处理PDF` | 太笼统，AI 不知道什么时候用 |
| ⚠️ 一般 | `PDF文件处理工具` | 缺少触发条件和能力边界 |
| ✅ 好 | `从PDF文件中提取文本和表格。在用户提到PDF文档处理时使用。` | 触发条件 + 能力范围清晰 |
| 🏆 最佳 | 见下方完整示例 | |

**最佳示例**（中英文双触发词 + 功能清单 + 负面条件）：

```yaml
description: >
  按团队标准审查代码质量。
  Use when users ask to review, audit, or check code quality.
  Covers architecture, error handling, logging, and security dimensions.
  Do NOT use when user only needs a quick syntax check.
```

### 3.3 进阶：加负面触发条件

告诉 AI 什么时候不该用，同样重要：

```yaml
description: >
  生成PPT演示文稿。
  Use when users mention PowerPoint, slides, or presentation.
  Do NOT use when user only needs a quick text summary.
```

### 3.4 触发命中原理

```
用户输入："帮我审查一下这段代码"
    │
    ▼
AI 扫描所有 Skill 的 name + description
    │
    ├── pdf Skill: "PDF文件处理" → 不匹配，跳过
    ├── deploy Skill: "部署流程" → 不匹配，跳过
    └── code-review Skill: "审查代码质量" → 匹配！ → 加载 SKILL.md
```

---

## 4. scripts/ — 确定性脚本编写规范

> 需要精确执行的操作 → 写脚本；需要灵活判断的操作 → 写指令。

### 4.1 脚本路径引用

使用 `${CODEBUDDY_SKILL_DIR}` 或 `${CLAUDE_SKILL_DIR}` 变量：

```markdown
## 部署步骤

### 1. 检查依赖安全
```bash
bash {baseDir}/scripts/check-deps.sh
```

### 2. 验证配置
```bash
python {baseDir}/scripts/validate.py --config ./config.json
```
```

### 4.2 脚本编写五原则

| 原则 | 说明 |
|------|------|
| **确定性输出** | 相同输入 → 相同输出 |
| **命令行参数化** | 所有配置通过参数传入，不硬编码 |
| **退出码规范** | 成功 0，失败非 0（AI 以此判断结果） |
| **stdout 为结果** | 结果输出到 stdout，错误到 stderr |
| **自说明** | `--help` 输出清晰说明，AI 可通过它理解用法 |

### 4.3 为什么用 scripts 而不是让 AI 直接写

| 方式 | 特征 |
|------|------|
| AI 直接执行 | 每次可能写出不同的检查逻辑（不确定性） |
| scripts 执行 | 每次都跑同一个脚本（确定性） |

> 需要精确执行的操作 → 写脚本；需要灵活判断的操作 → 写指令。

### 4.4 Python 脚本示例

```python
#!/usr/bin/env python3
"""配置验证脚本 — 检查项目配置文件是否完整合规。"""
import sys, json, argparse
from pathlib import Path

def validate_config(config_path: Path) -> list[str]:
    """返回所有错误信息，无错误返回空列表。"""
    errors = []
    if not config_path.exists():
        return [f"配置文件不存在: {config_path}"]
    config = json.loads(config_path.read_text())
    for field in ["name", "version", "database"]:
        if field not in config:
            errors.append(f"缺少必填字段: {field}")
    return errors

def main():
    parser = argparse.ArgumentParser(description="验证项目配置文件")
    parser.add_argument("--config", required=True, help="配置文件路径")
    args = parser.parse_args()
    errors = validate_config(Path(args.config))
    if errors:
        for e in errors:
            print(f"❌ {e}", file=sys.stderr)
        sys.exit(1)
    print("✅ 配置验证通过")

if __name__ == "__main__":
    main()
```

### 4.5 Bash 脚本示例

```bash
#!/bin/bash
# 依赖安全检查脚本
set -euo pipefail
echo "正在检查依赖安全..."
npm audit --production 2>&1
exit_code=$?
if [ $exit_code -ne 0 ]; then
    echo "⚠️ 发现安全漏洞，请查看上方详情"
    exit 1
fi
echo "✅ 未发现安全漏洞"
```

### 4.6 scripts/ vs 内联命令 vs references/

| 类型 | 适用场景 | 位置 |
|------|---------|------|
| **scripts/** | 确定性复杂逻辑，反复执行 | Python/Bash/Node 脚本 |
| **内联命令** | 简单一次性 Shell 命令 | 直接写 SKILL.md 中 |
| **references/** | 目标 Skill 仅在运行时需按情境读取的补充规则时创建 | Markdown |

---

## 5. 目标 Skill 的 references/ — 按需加载的运行时规则

本指南自身的 references/ 还可用于编写阶段的规范与方法；以下规则描述正在创建的目标 Skill 的 references/。

```markdown
# references/<topic>-rules.md

## 读取条件
- 仅在满足特定运行时条件时读取。

## 运行时规则
- [仅适用于该情境的可执行规则]
```

**如何在 SKILL.md 中引用**：

```markdown
## 运行时补充规则
当满足特定运行时条件时，读取 `{baseDir}/references/<topic>-rules.md`。
```

**使用原则**：把仅在特定运行时情境需要、但不适合放在目标 Skill 的 SKILL.md 正文里的补充规则放入 references/。AI 按需读取 — 需要的时候再去看。默认规则必须留在 SKILL.md；不要把编写时使用的输入文档、叙述性原文、摘要、背景或来源信息放入产物。规则所需的命令、字段名、阈值和固定值可以保留。

**关键**：references/ 保持一层深度（SKILL.md → references/ 文件），避免深层嵌套导致部分读取。

### 5.1 从文档或常用操作蒸馏

当用户要求依据文档、SOP、笔记或常用操作创建 Skill 时，先读取材料标题、目录或操作边界，列出候选章节或操作组，并等待用户明确选择范围；不得默认蒸馏整份材料。范围未确认时，可以进行结构检查，但不得提取语义内容或创建文件。

确认后，将内容改写为 AI 可执行的触发条件、前置条件、步骤、决策、必须/禁止项、例外和验证标准。所有默认规则直接写入 SKILL.md；只有特定运行时情境的补充规则才放入 references/，并在 SKILL.md 中写明读取条件。

具体转换流程和检查清单见 `{baseDir}/references/distillation.md`。

---

## 6. 变量占位符完整清单

| 占位符 | 替换为 |
|--------|--------|
| `${CODEBUDDY_SKILL_DIR}` | 当前 SKILL.md 所在目录的绝对路径 |
| `${CODEBUDDY_SESSION_ID}` | 当前会话 ID |
| `${CODEBUDDY_PROJECT_DIR}` | 项目根目录 |
| `${CODEBUDDY_PLUGIN_ROOT}` | 插件安装根目录（仅插件来源） |
| `${MY_ENV_VAR}` | 环境变量值 |
| `${MY_ENV_VAR:-default}` | 环境变量，缺失时用默认值 |

**兼容别名**：`${CLAUDE_SKILL_DIR}`、`${CLAUDE_SESSION_ID}` 等效。

**在 SKILL.md 中使用 `{baseDir}`** 指代本 Skill 目录路径，更简洁可读。

---

## 7. 内联 Shell 命令语法

使用 `!`command`` 语法在 Skill 触发时执行 Shell 命令，输出注入指令内容：

```markdown
### 当前项目状态

Git 状态：
!`git status --short`

最近提交：
!`git log --oneline -5`

请基于以上信息分析项目当前状态。
```

**处理管道**：`$ARGUMENTS` 替换 → `!`command`` 执行 → 输出注入

---

## 8. 9 个关键编写技巧

### 技巧 1：description 是灵魂
见第 3 章。这是决定 Skill 命中率的核心字段。

### 技巧 2：先调研再写
让 AI 调研最佳实践 → 基于调研结果写 → 质量翻倍。

### 技巧 3：每个 Skill 只干一件事
超过 500 行 → 该拆了。

### 技巧 4：用代码代替文字
AI 读代码的准确度比读自然语言高得多。用命令/模板/代码示例代替冗长描述。

### 技巧 5：加 Gotchas 部分
ROI 最高的改进。专门写 AI 容易犯的错误和陷阱。

### 技巧 6：用目标驱动替代指令驱动（Karpathy）
给成功标准而非步骤清单。LLM 在循环迭代方面异常出色。

| 场景 | 推荐方式 |
|------|---------|
| 需要严格合规的操作 | 指令驱动 |
| 需要灵活判断的操作 | 目标驱动 |
| 混合场景 | 目标驱动 + Gotchas 约束边界 |

### 技巧 7：建立共享语言减少 Token 消耗（Matt Pocock）
CONTEXT.md 定义领域术语，所有 SKILL.md 中统一引用。一个术语节省 50-200 tokens/次。

### 技巧 8：用强制性替代建议性（Superpowers）
"建议" → AI 可能跳过。"必须" → AI 不可跳过。

| 适用场景 | 建议 |
|---------|------|
| 安全合规类 Skill | ✅ 必须强制 |
| 代码规范类 Skill | ✅ 强烈建议强制 |
| 创意设计类 Skill | ⚠️ 不建议强制 |

### 技巧 9：Behavioral Guideline 模式（Karpathy）
不针对特定任务，而是塑造 AI 的普适工作风格。与传统 Skill 叠加使用：原则层约束风格，操作层定义流程。

---

## 9. 完整 Skill 示例

### 目录结构

```
.claude/skills/code-review/
├── SKILL.md
└── scripts/
    └── check-deps.sh
```

### SKILL.md

```yaml
---
name: code-review
description: >
  按团队标准审查代码质量。
  Use when users ask to review, audit, or check code quality.
  Covers architecture, error handling, logging, and security dimensions.
  Do NOT use when user only needs a quick syntax check.
allowed-tools: Read, Bash(grep:*), Bash(find:*)
---

# 代码审查 Skill

## 审查流程

### Step 1: 架构检查
- 模块拆分是否合理，职责是否单一
- 执行 `{baseDir}/scripts/check-deps.sh` 检查依赖安全

### Step 2: 异常处理
- 外部调用是否有 try-catch
- 错误是否包含错误码和消息
- 是否吞掉异常

### Step 3: 日志规范
- 关键操作是否有 structlog 日志
- 是否包含 trace_id

### Step 4: 安全检查
!`grep -rn "password\|secret\|api_key" src/ --include="*.go" | grep -v test`

## 输出格式
```
=== 代码审查报告 ===
[✓/✗] [类别] 问题描述及修复建议
=== 总结 ===
通过: X/4  风险等级: 高/中/低
```

## Gotchas
- 不要修改代码，只做审查
- 大文件(>1000行)分段审查
- 遇到生成代码(.gen.go)跳过
- 遇到二进制文件直接跳过
- 数据库操作前必须先备份
```

---

## 10. Anthropic 官方标准详解

> 基于 [anthropics/skills](https://github.com/anthropics/skills)（146k+ stars）—— SKILL 标准的源头。

### 官方极简哲学

整个规范中仅 `name` 和 `description` 两个字段为必填：

```yaml
---
name: my-skill-name          # 唯一必填：1-64 字符，kebab-case
description: >               # 唯一必填：1-1024 字符，决定触发命中率
  A clear description of what this skill does and when to use it.
  Use when [trigger conditions]. Do NOT use when [exclusion].
license: Apache-2.0          # 可选
---
```

**为什么只定义两个必填字段？**
- AI Agent 需要快速扫描所有 Skill 的元数据来判断是否触发
- 元数据越少，扫描越快，上下文消耗越低
- 所有具体指令都在 Body 中，触发时才加载 → 渐进式加载的基础

### 官方模板

```markdown
---
name: template-skill
description: [Describe what this skill does and when to use it]
---

# Skill Name

## Overview
[Brief overview of the skill's purpose]

## Workflow
### Step 1: [First step]
### Step 2: [Second step]

## Resources
### references/
- [Reference document]: [Description]

### scripts/
- [Script name]: [Description]
```

### 技能分类体系

| 分类 | 目录 | 典型技能 |
|------|------|---------|
| **创意与设计** | `creative-and-design/` | 图像生成、视频编辑 |
| **开发与技术** | `development-and-technical/` | 代码审查、测试生成 |
| **企业与沟通** | `enterprise-and-communication/` | 邥件撰写、会议记录 |
| **文档技能** | `document-skills/` | PDF 处理、文档生成 |

---

> **信息来源**：
> - [anthropics/skills](https://github.com/anthropics/skills)（146k+ stars）
> - [编写 SKILL.md | Open Agent Skills](https://openagentskills.dev/zh/docs/writing-skill-md)
> - [Cursor Skills Docs](https://cursor.com/docs/skills)
> - [CodeBuddy Skills 文档](https://www.codebuddy.cn/docs/cli/skills)
