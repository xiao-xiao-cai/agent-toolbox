# CLAUDE.md 模板

> **定位**：Claude Code 专属配置文件。支持两种生成方式：
> - **独立模式**（默认）：完整包含所有公共规则和 Claude 专属规则，不依赖 AGENTS.md
> - **跨引用模式**：首行 `@AGENTS.md`，仅补充 Claude 专属配置（需用户明确选择）
>
> 更新已有文件时优先尊重现有关系，默认应用最小补丁；模板不得覆盖用户自定义章节。交付前替换或删除全部占位符、候选命令和未选技术栈项。

## 更新同步矩阵

| 现有关系 | 公共规则 | Claude 专属规则 | 关系迁移 |
|----------|----------|-----------------|----------|
| 两份独立 | 对应公共章节作为原子项同时提案并获批 | 只改 CLAUDE.md | 单文件规则须明确标记为专属 |
| `@AGENTS.md` 跨引用 | 只改 AGENTS.md | 只改 CLAUDE.md 专属段 | 保持首行引用；删除重复内容单独批准 |
| 仅 CLAUDE.md | 只改现有 CLAUDE.md | 保留现状 | 创建 AGENTS.md 需单独批准 |
| 仅 AGENTS.md | 只改现有 AGENTS.md | 无 | 创建 CLAUDE.md 需单独批准 |

关系异常、公共规则冲突、删除、去重或重生成时，先列差异和建议，等用户按文件/章节明确批准。

---

## 独立模式（默认，不依赖 AGENTS.md）

```markdown
# [项目名] — CLAUDE.md

## 项目概览
[一句话：做什么 + 给谁用 + 当前阶段]

## 技术栈
- **运行时**：[Node.js 22 LTS / Python 3.12 / Go 1.23 / Java 21]
- **框架**：[Next.js 15 / FastAPI 0.111 / Gin / Spring Boot 3.x]
- **语言**：[TypeScript 5.4 strict / Python 3.12 / Go / Java]
- **数据库**：[PostgreSQL 16 + Redis 7]（若有）
- **ORM**：[Prisma / SQLAlchemy 2.0 async / GORM]
- **包管理器**：[pnpm / uv / go mod]（注意：只能用这个）
- **认证**：[Auth.js v5 / JWT / Spring Security]（若有）
- **关键库**：[Zustand + React Query + Zod / Pydantic v2 + Celery]

## 命令

```bash
# 安装依赖
[pnpm install / uv sync --all-extras / go mod tidy]

# 开发服务器
[pnpm dev --port 3002 / uvicorn app.main:app --reload]

# 类型检查（单文件，秒级反馈——优先用这个）
[pnpm exec tsc --noEmit src/components/Button.tsx / mypy app/services/user.py]

# 测试（单文件优先）
[pnpm vitest run src/components/Button.test.tsx / pytest tests/test_user.py -x --tb=short]

# 全量测试
[pnpm test / pytest -x --tb=short / go test ./... / mvn test]

# Lint + 格式化
[pnpm lint --fix / ruff check . --fix && ruff format .]

# 数据库迁移（如有）
[pnpm db:migrate / alembic upgrade head]
```

## 项目结构

```
[目录树 + 每行一句注释]
```

## 代码约定

### 命名
- 组件文件：PascalCase（`UserProfile.tsx`）
- 工具函数：camelCase（`formatDate.ts`）/ snake_case（`format_date.py`）
- 常量：UPPER_SNAKE_CASE
- 测试文件：`*.test.ts` / `test_*.py`

### 类型
- TypeScript strict mode，严禁 `any`
- 所有函数签名必须有返回类型注解

### 模式示例
```[语言]
// ✅ 正确做法
[代码]

// ❌ 错误做法
[代码]
```

### 项目类型规则
[按项目类型插入选中的公共规则。独立模式必须与 AGENTS.md 的对应章节同步；`@AGENTS.md` 跨引用模式只在 AGENTS.md 保留。]

## 测试
- 框架：[Vitest / pytest / Go testing]
- 覆盖率目标：语句 ≥80%，分支 ≥75%
- 测试文件位置：[与源文件同目录 / tests/ 目录]
- 改代码必须跑相关测试，不依赖 CI 报错

## Git 工作流
- 提交信息：Conventional Commits（`feat:` / `fix:` / `chore:`）
- 分支命名：`feat/描述`、`fix/描述`
- 禁止直接 push 到 main/master

## 边界

### Always Do
- 修改代码后运行相关测试
- 为新导出的函数/类型添加类型声明
- 遵循已有文件的代码模式

### Ask First
- 添加新的依赖
- 修改数据库 schema 或迁移文件
- 修改认证/授权逻辑
- 重构涉及 3+ 文件的改动

### Never Do
- ❌ 提交 .env、API Key 或任何密钥
- ❌ 删除或跳过失败测试
- ❌ 直接 push 到 main/master
- ❌ 修改 vendor/、generated/、dist/ 等生成目录

## 已知陷阱
1. [例：本地需要 .env.local 才能启动]
2. [例：开发服务器端口是 3002 不是默认 3000]

## 能力路由
[仅当项目有 Skills、MCP、Subagent 或 Hook 时填写，否则删除此节。独立模式必须与 AGENTS.md 同步；`@AGENTS.md` 跨引用模式删除此节。]

处理请求时按意图选择：

1. 有匹配的 Skill -> 读取并遵循该 Skill。
2. 需要外部服务或数据 -> 调用对应 MCP。
3. 需要隔离上下文或并行工作 -> 分派 Subagent。
4. 简单本地任务 -> 使用原生文件、搜索或 shell 工具。

Hook 用于必须强制执行的检查，不是路由替代项。

| 场景 / 意图 | 能力 | Best for | Fails for | 调用方式 |
|------------|------|----------|-----------|----------|
| [已登记的 SOP] | Skill | 多步骤、项目约定流程 | 简单本地操作 | [实际 Skill 名称] |
| [外部服务或数据] | MCP | 专用 API、浏览器或数据服务 | 纯本地文件任务 | [实际 MCP 调用] |
| [隔离或并行分析] | Subagent | 大搜索、独立审查 | 单个简单查询 | [实际分派方式] |

## 模型与模式
[仅 Claude 专属：多模型策略。若无需求则删除此节]

- 复杂架构决策 / 安全审查 → `claude-opus-4-8`
- 日常功能开发 / Bug 修复 → `claude-sonnet-5`

## 工作流
[仅 Claude 专属配置]

- 涉及 3+ 文件的大任务：先 `/plan` 出计划，审查后再执行
- 安全审查用子 Agent 隔离上下文
- 切换任务用 `/clear`，任务结束用 `/compact`
- 遇到不确定的架构改动先问，不自己决定

## 工具偏好
- Shell：[PowerShell（Windows）/ Bash（macOS/Linux）]
- 代码搜索：优先 `rg`（ripgrep），不用 `grep`
- 提交前用 `git diff --staged` 检查，确认无密钥再提交
```

---

## 跨引用模式（用户明确选择 D 时使用）

> 前提：项目同时维护 AGENTS.md 和 CLAUDE.md，且重度使用 Claude Code。
> `@AGENTS.md` 是 Claude Code 专有语法，其他 AI 工具不识别。

```markdown
@AGENTS.md

## 模型与模式
[仅 Claude 专属：多模型策略，若无则删除]

- 复杂架构决策 / 安全审查 → `claude-opus-4-8`
- 日常功能开发 / Bug 修复 → `claude-sonnet-5`

## 工作流
[仅 Claude 专属配置]

- 涉及 3+ 文件的大任务：先 `/plan`，审查后再执行
- 安全审查用子 Agent 隔离上下文
- 切换任务用 `/clear`，任务结束用 `/compact`

## 工具偏好
- Shell：[PowerShell / Bash]
- 代码搜索：优先 `rg`，不用 `grep`
- 提交前 `git diff --staged` 确认无密钥
```

> 说明：能力路由已在 AGENTS.md 中，此处不重复。个人本地配置放 `CLAUDE.local.md`（加入 .gitignore）。

---

> **维护提醒**：AI 同一个错误犯两次 → 立刻加一条规则。技术栈变更 → 同一个 PR 更新此文件。
