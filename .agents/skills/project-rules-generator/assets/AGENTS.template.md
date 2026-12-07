<!--
AGENTS.md 模板（v4.1.0）

这是菜单，不是清单。只保留有证据、会被执行的小节；用不上就整节删除。
核心 3 节（Project Overview、Commands、Boundaries）是推荐默认，不是硬门槛；删除时在 Rules Plan 说明理由。
默认目标是委派型 8–40 行；承载型通常 130–250 行，绝对上限 300 行。
所有 `{{...}}` 都是占位符，交付前必须替换或删除；不要留下未填的占位符。
节名保持英文；正文用团队语言。不要加 YAML frontmatter。
-->

# {{PROJECT_NAME}} — Agent Instructions

<!-- 维护者：{{MAINTAINER}}；复核日期：{{REVIEW_DATE}}。交付前填写或整行删除。 -->

<!-- 委派型最小版（8–40 行）：有维护中的 CONTRIBUTING.md 时优先用这一版，删掉下面所有承载型小节。
## Project Overview

{{ONE_LINE_PURPOSE}}。唯一权威开发文档：CONTRIBUTING.md；本文件只记录 Agent 容易做错的地方。

## Commands

- 安装：`{{INSTALL_COMMAND}}`
- 单个测试：`{{SINGLE_TEST_COMMAND}}`

## Boundaries

- Never {{ONE_IRREVERSIBLE_RULE}}。
- Ask first before {{ONE_HIGH_RISK_ACTION}}。

## Human Review Gates

Agent 不得直接 push；先给摘要，等人工明确批准。
-->

## Project Overview

<!-- 核心默认；3 行以内：是什么、给谁用、另一份权威文档在哪。没有内容或用户不要时删除，并在 Rules Plan 说明理由。 -->

{{PROJECT_NAME}} 是 {{ONE_LINE_PURPOSE}}，主要给 {{TARGET_USERS}} 使用。
开发流程与架构背景以 {{AUTHORITATIVE_DOC}} 为准，本文件只写 Agent 需要遵守的规则。

## Commands

<!-- 核心默认。写可直接复制的完整命令，带非默认参数；单文件检查优先于全量检查。
     每条命令写清“何时跑”；有禁用替代时写“不要用 X”。 -->

### Setup

```bash
{{PACKAGE_MANAGER}} install
```

### Development

```bash
{{DEV_COMMAND}}
```

### Single-file checks

```bash
{{SINGLE_FILE_LINT_COMMAND}}
{{SINGLE_FILE_TEST_COMMAND}}
```

### Full checks

```bash
{{FULL_LINT_COMMAND}}
{{FULL_TEST_COMMAND}}
{{TYPECHECK_COMMAND}}
```

### Repo-Specific Tools

<!-- 这一节最值得写：仓库特有的容器、脚本、生成器、内部 CLI。
     写清“必须用这个，不要用那个替代”；没有就删除本节。 -->

- 必须使用 `{{REPO_TOOL}}` 运行 {{TASK}}；不要直接调用 `{{FORBIDDEN_ALTERNATIVE}}`。
- 缺少 `{{REPO_TOOL}}` 时停下并报告，不要自建替代环境。

## Boundaries

<!-- 核心默认。禁令贴着被禁止的对象写，不要把所有“不要”堆到最后。
     Never = 绝对不做；Ask First = 必须先得到人工批准；Always = 每次都必须做。
     Ask First 只写真闸门，不要为了凑三段式硬写。 -->

### Always

- 改完代码后运行 {{REQUIRED_CHECK}}。
- 新增依赖前先说明理由和替代方案。

### Ask First

- 修改 {{SENSITIVE_AREA}} 之前先给方案，等人工批准。
- 删除或重命名 {{PUBLIC_INTERFACE}} 之前先确认影响范围。
- 执行数据库迁移、部署、发布之前先停下。

### Never

- 不要修改 {{GENERATED_DIR}} 下的文件；它们由 {{GENERATOR_COMMAND}} 生成。
- 不要提交 `.env`、密钥、令牌或本地凭据。
- 不要用 `git push --force` 覆盖 {{PROTECTED_BRANCH}}。
- 不要绕过 {{QUALITY_GATE}} 直接合并。

## Code Style

<!-- 只写偏离工具默认值的约定。格式化、缩进、引号交给 linter/formatter，不要在这里重复。
     给真实示例，用 ✅/❌ 标出正反例；没有示例的规则容易被误读。 -->

### Naming

- {{NAMING_RULE}}
  - ✅ `{{GOOD_NAME}}`
  - ❌ `{{BAD_NAME}}`

### Types

- {{TYPE_RULE}}
  - ✅ `{{GOOD_TYPE_EXAMPLE}}`
  - ❌ `{{BAD_TYPE_EXAMPLE}}`

### Patterns

- {{PATTERN_RULE}}
  - ✅ `{{GOOD_PATTERN_EXAMPLE}}`
  - ❌ `{{BAD_PATTERN_EXAMPLE}}`

## Testing

<!-- 推荐。写“怎么跑、写在哪、什么算通过”；没有测试就删除，不要写测试哲学。 -->

- 测试文件放在 {{TEST_DIR}}，命名遵循 {{TEST_NAMING}}。
- 单个测试：`{{SINGLE_TEST_COMMAND}}`
- 全量测试：`{{FULL_TEST_COMMAND}}`
- 新增行为必须带测试；修 bug 先写复现测试。

## Verification

<!-- 推荐。写改完之后必须同时满足的可复现命令和判据。
     不要写“确保没问题”“跑一下相关测试”这类无法执行的话。 -->

改完 {{CHANGE_SCOPE}} 后，以下命令必须全部通过：

```bash
{{VERIFY_COMMAND_1}}
{{VERIFY_COMMAND_2}}
```

通过条件：{{PASS_CRITERIA}}。

## Git & PR Workflow

<!-- 只写仓库特有的约定；通用 Git 操作不用教。 -->

- 提交信息使用 {{COMMIT_CONVENTION}}。
- 分支从 {{BASE_BRANCH}} 切出，命名 {{BRANCH_PATTERN}}。
- PR 描述必须包含 {{PR_REQUIRED_FIELDS}}。
- 合并前必须通过 {{REQUIRED_CI_CHECKS}}。

## AI Policy

<!-- 对外仓库、团队仓库建议保留；个人仓库可删。
     写清允许什么、什么要批准、能否署名、谁负责、违规后果。 -->

- Agent 可以：{{ALLOWED_AI_ACTIONS}}。
- Agent 必须先获得人工批准：{{AI_APPROVAL_REQUIRED}}。
- 提交信息与 PR 中 {{ATTRIBUTION_RULE}}。
- 合并后的代码由 {{RESPONSIBLE_PERSON}} 负责；Agent 不是责任主体。
- 违反本节的后果：{{VIOLATION_CONSEQUENCE}}。

## Human Review Gates

<!-- 写“在哪一步停、需要谁批准、什么措辞不算授权”。 -->

- 在 {{GATE_STEP}} 之前停下，向 {{APPROVER}} 提供变更摘要和验证结果。
- “帮我开 PR”“看起来可以”不等于推送许可；只有明确说“批准推送”才继续。
- 涉及 {{IRREVERSIBLE_CHANGE}} 时，必须由人工执行或人工在场。

## Common Pitfalls

<!-- 只收真实踩过的坑，最多 4 条。格式固定：**不要做 X** - 原因。
     不要写泛泛的“注意代码质量”。 -->

- **不要 {{MISTAKE_1}}** - {{REASON_1}}
- **不要 {{MISTAKE_2}}** - {{REASON_2}}

## Current Work

<!-- 可选，5–10 行。写当前正在迁移/重构/弃用的内容，避免 Agent 基于旧结构改代码。
     没有明确的时间敏感内容就删除本节。 -->

- 正在 {{CURRENT_WORK}}；完成前不要新增对 {{OLD_API}} 的依赖。
- 目标结构：{{TARGET_STRUCTURE}}。

## References

<!-- 只写“何时读哪份”，不要复制内容。 -->

- 开发流程与提交规范：{{CONTRIBUTING_DOC}}
- 架构与目录说明：{{ARCHITECTURE_DOC}}
- 设计系统与组件规范：{{DESIGN_DOC}}
- 部署与运维：{{DEPLOY_DOC}}

## Capabilities

<!-- 可选，≤10 行。只列项目内可用的 Skill / 命令 / 脚本，写清何时用。
     不要放一张大而全的能力路由表。 -->

- `{{SKILL_OR_COMMAND}}`：当 {{TRIGGER}} 时使用；不要用于 {{EXCLUSION}}。

## Code Review Rules

<!-- 可选，Codex 专用。放在最接近被管代码的 AGENTS.md。
     每条写要标记的行为和安全路径/例外；格式和 lint 交给 CI。 -->

- 标记 {{REVIEW_ISSUE}}；安全路径是 {{SAFE_ALTERNATIVE}}。
- 不标记 {{NON_ISSUE}}；它由 {{TOOL}} 负责。
