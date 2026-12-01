---
name: project-rules-generator
description: >
  交互式生成、更新、维护和同步项目的 AGENTS.md 与 CLAUDE.md 规则文件。
  Use when users ask to create, initialize, update, modify, maintain, sync,
  reconcile, or add rules to AGENTS.md or CLAUDE.md. Also use when users
  explicitly name a nested AGENTS.md, nested CLAUDE.md, or CLAUDE.local.md.
  Inspect the project, ask focused questions, propose changes, and wait for
  explicit approval before writing. Do NOT use for GEMINI.md, Cursor rules,
  other AI-agent configuration, general documentation, or explanations of
  existing rule files that do not request a change.
allowed-tools: Read, Write, Edit, Glob, Bash, Grep
license: MIT
metadata:
  author: Based on Linux Foundation AGENTS.md spec and Anthropic CLAUDE.md best
    practices
  version: 3.0.1
---

# Project Rules Generator — 交互式 AGENTS.md & CLAUDE.md 生成与更新器

生成或安全更新项目的 AGENTS.md 和 CLAUDE.md。创建可使用模板；更新必须先读取现状、判断两文件关系、提出最小补丁并等待明确批准。

## 支持范围与成功标准

- 默认只处理根 `AGENTS.md` 和 `CLAUDE.md`。
- 嵌套 `AGENTS.md`、嵌套 `CLAUDE.md` 或 `CLAUDE.local.md` 仅在用户明确点名时处理；不要扩展到其他 AI 配置文件。
- 更新前必须有可审阅提案；未获明确批准不得写入。
- 保留用户自定义内容，只修改获批文件和章节。
- 按实际关系同步公共规则；不因模板默认值迁移关系。

## 总流程

| 阶段 | 操作 | 产出 |
|------|------|------|
| Scan | 读取配置、规则文件和目录 | 技术栈草稿、现有文件 |
| Classify | 判断文件关系和更新范围 | 关系判定、冲突列表 |
| Ask | 创建走九轮；更新走 Update Preflight | 确认后的需求 |
| Propose | 给出最小补丁和审批项 | 待审批提案 |
| Apply | 仅应用获批补丁 | 已修改文件 |
| Validate | 检查结构、路径、命令和关系不变量 | 验证结果 |
| Deliver | 汇总变更和未决事项 | 交付摘要 |

## Step 1: Scan — 自动扫描

不要询问可以从仓库得到的信息。先运行只读扫描，再读取命中的配置与规则文件：

```bash
rg --files -g 'package.json' -g 'pyproject.toml' -g 'go.mod' -g 'pom.xml' -g 'Cargo.toml' -g 'tsconfig.json' -g 'ruff.toml' -g 'pytest.ini' -g 'Dockerfile' -g 'docker-compose*' -g '.github/workflows/*'
rg --files -g 'AGENTS.md' -g 'CLAUDE.md' -g 'CLAUDE.local.md'
```

- 扫描运行时、包管理器、语言/测试配置、基础设施和顶层结构；将发现结果先展示为默认值。
- 更新时完整读取范围内的根 `AGENTS.md` 与 `CLAUDE.md`。报告嵌套规则和 `CLAUDE.local.md`，但除非明确点名，不纳入补丁。
- 不要将 `CLAUDE.local.md` 的个人覆盖内容同步到版本控制文件。
- 若更新请求下根 `AGENTS.md` 与 `CLAUDE.md` 均不存在：报告缺失并提出创建建议，不写入，也不要启动九轮创建提问。只有用户明确改为创建/初始化流程后，才进入九轮并在写入前再次等待批准。

## Step 2: Classify — 判断文件关系

| 现状 | 公共规则更新 | 默认行为 |
|------|--------------|----------|
| 仅 AGENTS.md | 只改现有 AGENTS.md | 提议但不自动创建 CLAUDE.md |
| 仅 CLAUDE.md | 只改现有 CLAUDE.md | 提议但不自动创建 AGENTS.md |
| 两份独立 | 对应公共章节是原子变更 | 提案和批准必须覆盖两份对应章节 |
| CLAUDE.md 首行是 `@AGENTS.md` | 共享规则只在 AGENTS.md | CLAUDE.md 只保留 Claude 专属段 |
| 引用异常或内容冲突 | 先列差异 | 不写入，等待决定 |

### 同步不变量

- 独立模式中，公共规则（包括项目类型规则和能力路由）必须以两份文件对应章节作为一个审批项。只批准一份时不得写入公共规则。
- 用户若只想改一份，必须明确将该规则标记为该文件的专属规则，之后才可单文件更新。
- 跨引用模式中，`CLAUDE.md` 保持首行 `@AGENTS.md`；公共规则和公共能力路由只写入 AGENTS.md。
- 跨引用模式中删除 CLAUDE.md 的重复公共内容是独立的删除审批项，不能由公共规则更新的批准隐含授权。
- 关系迁移、创建缺失文件、全量重生成和冲突解决均需单独批准。

## Step 3: Ask — 分轮提问

- 创建流程按 `{baseDir}/references/question-rounds.md` 的九轮执行。先展示扫描结果；每条消息最多三个实际问题。
- 更新流程先执行 `Update Preflight`。推荐建议始终作为更新提案的一部分，不另设建议型更新模式。
- 用户回答“跳过”时使用扫描到的合理默认值；不要让用户重复填写已发现的技术栈、命令或目录信息。

## Step 4: Propose — 先给方案再写入

提案默认给差异摘要，不展示冗长全文：

```text
=== Proposed Rule Update ===
Intent: [用户目标]
Detected relation: [AGENTS-only / CLAUDE-only / independent / @AGENTS cross-reference / ambiguous]
Scope: [文件和章节]
Recommendation: [建议及理由]
Changes: [新增 / 修改 / 删除的差异摘要]
Approval: [独立公共章节两份一起批准；删除重复内容、迁移和重生成单独批准]
```

用户未明确批准某个文件或章节时，不得修改它。提案被拒绝或关系仍不明确时，保持文件原样并报告未完成项。

## Step 5: Apply — 最小补丁

- 更新使用局部 `Edit`，保留用户自定义章节、注释、命令和专属规则；模板只能对照，不能覆盖全文。
- 独立模式：获批的公共章节同时更新 AGENTS.md 与 CLAUDE.md；Claude 模型、工作流和工具偏好仅改 CLAUDE.md。
- 跨引用模式：共享规则、项目类型规则和能力路由只改 AGENTS.md；CLAUDE.md 仅改获批的 Claude 专属段，且只在获批删除项中清除重复公共内容。
- 根文件是默认范围；用户明确点名的嵌套规则文件或 `CLAUDE.local.md` 可独立纳入补丁，但不自动同步。
- 不自动创建 Git 提交，不以验证为由执行构建、迁移或部署等有副作用命令。

## Step 6: Generate — 创建新文件

只有创建或用户明确批准重生成时才使用模板：

- AGENTS.md → `{baseDir}/assets/agents-template.md`
- CLAUDE.md → `{baseDir}/assets/claude-template.md`
- 项目类型章节 → `{baseDir}/assets/project-type-examples.md`
- 能力路由规则 → `{baseDir}/references/capability-routing.md`

新建时可选择独立模式或 `@AGENTS.md` 跨引用模式：独立模式把公共项目类型规则和完整能力路由写入两份文件；跨引用模式只写入 AGENTS.md，CLAUDE.md 不重复公共内容。

## Step 7: Validate — 交付前检查

使用只读检查验证生成结果，而不是模板资产本身：

```bash
rg -n '\[[^]]+\]|(^|[[:space:]])/[A-Za-z][A-Za-z0-9_-]*' AGENTS.md CLAUDE.md
rg -n '^@AGENTS\.md$' CLAUDE.md
```

- 所有 `[占位符]`、候选斜杠命令和未选框架/工具选项必须替换或删除后才能交付；检查输出中的真实路径可保留。
- 只修改了明确批准的文件和章节，且用户自定义内容未被静默删除或覆盖。
- 所有引用的目录和文档路径真实存在；命令包含实际包管理器和可执行参数。
- 边界完整使用 Always / Ask First / Never，Never 含 `❌`。
- 独立模式的受影响公共规则在两份文件中完整一致；跨引用模式的 CLAUDE.md 首行是 `@AGENTS.md` 且没有重复公共路由。
- 未批准的冲突、迁移、缺失文件、嵌套文件和重复内容删除均未改动。
- 普通项目规则文件不超过 200 行；Monorepo 根不超过 150 行，子包不超过 60 行。

## Step 8: Deliver — 交付摘要

报告实际修改的文件和章节、每个文件的新增/修改/删除、未采纳建议和剩余风险，以及验证清单结果。`CLAUDE.local.md` 仅用于个人本地配置并加入 `.gitignore`。

## Gotchas

1. 不要把解释文件内容、GEMINI.md、Cursor rules 或普通文档误判为本 Skill 的写入请求。
2. 不要因模板默认独立模式覆盖已有 `@AGENTS.md` 关系。
3. 不要在未确认时写入、删除、重排或创建文件。
4. 不要用全量模板覆盖带用户自定义规则的现有文件。
5. 不要只改一份独立文件的公共规则，或把未标记为专属的规则当作单文件规则。
6. 不要把 Claude 专属设置复制到 AGENTS.md，或把公共路由复制到跨引用的 CLAUDE.md。
7. 不要自动同步 `CLAUDE.local.md` 或嵌套规则。
8. 不要静默处理冲突或重复内容删除。
9. 不要交付模板占位符、候选命令或未选技术栈项。

## 三场景自检

- 正常：两份独立文件更新公共规则时，先提出两份对应补丁；只在两份章节一起获批后写入。
- 边缘：跨引用、关系异常、冲突或缺失文件时，先列出决定项；跨引用的重复内容仅在删除获批后移除。
- 不适用：用户只要求解释已有规则，或要求改 GEMINI.md/Cursor rules 时，不使用本 Skill，也不修改文件。

## 参考资源

| 资源 | 路径 | 何时读取 |
|------|------|----------|
| 提问脚本 | `{baseDir}/references/question-rounds.md` | 创建或更新提问时 |
| AGENTS 模板 | `{baseDir}/assets/agents-template.md` | 创建或用户批准重生成时 |
| CLAUDE 模板 | `{baseDir}/assets/claude-template.md` | 创建或关系迁移提案时 |
| 项目类型章节 | `{baseDir}/assets/project-type-examples.md` | 项目类型确定后 |
| 能力路由 | `{baseDir}/references/capability-routing.md` | 项目使用扩展能力时 |
