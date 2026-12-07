<!--
CLAUDE.md 模板（v4.1.0）

先判断是否真的需要 CLAUDE.md：
- 没有 Claude 专属内容 → 不创建；Claude Code 在无项目 CLAUDE.md 时会回退读 AGENTS.md。
- 有 Claude 专属内容 → 默认用“薄派生”20–40 行，第一行 `@AGENTS.md`。
- 两个平台都需要完整文件 → 才用“独立承载”130–250 行，并明确声明唯一副本。

这是菜单，不是清单；用不上就整节删除。交付前替换或删除所有 `{{...}}`。
不要用 CLAUDE.local.md 做个人偏好；用 `@~/.claude/my-project.md` 导入。
-->

# CLAUDE.md — {{PROJECT_NAME}}

@AGENTS.md

<!-- 上面这行是薄派生的关键：公共规则只维护 AGENTS.md，本文件只写 Claude 专属内容。
     如果选择独立承载，删掉 @AGENTS.md，并在下面写明“唯一副本：本文件”。 -->

<!-- 独立承载才启用这一组；薄派生保持注释，公共内容只放 AGENTS.md。
## Project Overview

{{PROJECT_NAME}} 是 {{ONE_LINE_PURPOSE}}。
公共开发规则见 `AGENTS.md`；本文件只补充 Claude Code 的加载、工作流和工具偏好。

## Commands

- 只写 Claude Code 特有的启动、验证命令：`{{CLAUDE_SPECIFIC_COMMAND}}`
-->

## Model & Mode

<!-- 可选。写模型/模式选择；留空就用宿主默认。 -->

- 复杂重构、跨文件改动：先进入 plan 模式，给出步骤和影响范围。
- 单文件小改、明确 bug 修复：直接执行，改完给 diff 和验证结果。
- 不确定需求或存在多种合理方案：先问 1–3 个带推荐项的问题。

## Workflow

- 3 个文件以上的重构，先给步骤和风险，再动手。
- 需要隔离上下文或并行调研时，分派子代理；子代理提示要自包含。
- 上下文变长或切换任务时用 `/clear`；阶段收尾用 `/compact`。
- 不猜命令；命令以 `AGENTS.md` 的 Commands 为准。

## Rules Directory

<!-- 只有需要按路径生效的规则才保留；否则删除本节。 -->

- 路径规则放在 `.claude/rules/*.md`，只通过 `paths` 触发；其他字段不会被读取。
- YAML 解析失败时规则可能被当作全局规则加载；改完检查加载范围。
- 预算：1,000 个模式、4 MiB；超了要拆分或删除。

## Tooling Preferences

- 搜索优先 `rg`，不要用 `grep`。
- 包管理器统一用 {{PACKAGE_MANAGER}}；不要混用。
- 提交前运行 {{CLAUDE_PRE_COMMIT_CHECK}}。

## Local Preferences

<!-- 个人偏好不要写进本文件，也不要建 CLAUDE.local.md；用下面这行导入。 -->

@~/.claude/my-project.md
