# AGENTS.md 完整模板

> 复制此文件到项目根目录，删掉不适用的小节，替换 `[...]` 占位符和候选命令/技术栈项。
> 长度：普通项目 ≤200 行；Monorepo 根 ≤150 行。
> 更新已有文件时只使用获批的最小补丁；本模板不能覆盖用户自定义内容。

## 使用边界

- 创建或用户明确批准重生成时才按本模板组织全文。
- 更新时先读取现有 AGENTS.md 和 CLAUDE.md，识别公共规则、AGENTS 专属规则和文件关系。
- 独立模式的公共章节是原子变更：AGENTS.md 与 CLAUDE.md 的对应章节必须一起获批；单文件仅限用户明确标记为文件专属的规则。
- 跨引用模式只在 AGENTS.md 维护公共规则；删除 CLAUDE.md 中重复内容须单独获批。
- 不自动修改嵌套规则、`CLAUDE.local.md`、生成目录或未获批章节。
- 不确定的冲突、关系迁移、删除和缺失文件创建必须先提案再确认。

---

## 项目概览

[一句话：做什么 + 给谁用 + 当前阶段。例："库存管理 REST API（Python 3.12 + FastAPI），内部工具，日请求 ~15K。"]

---

## 技术栈

- **运行时**：[Node.js 22 LTS / Python 3.12 / Go 1.23 / Java 21]
- **框架**：[Next.js 15 (App Router) / FastAPI 0.111 / Gin / Spring Boot 3.x]
- **语言**：[TypeScript 5.4 strict / Python 3.12 / Go / Java]
- **数据库**：[PostgreSQL 16 + Redis 7 / MySQL 8 / MongoDB 7]
- **ORM**：[Prisma / SQLAlchemy 2.0 async / Drizzle / GORM]
- **包管理器**：[pnpm / uv / go mod / maven]（注意：只能用这个，不要用别的）
- **认证**：[Auth.js v5 / JWT / Spring Security]（如有）
- **关键库**：[Zustand + React Query + Zod / Pydantic v2 + Celery]

---

## 命令

```bash
# 安装依赖
[pnpm install / uv sync --all-extras / go mod tidy]

# 开发服务器
[pnpm dev --port 3002 / uvicorn app.main:app --reload / go run ./cmd/server]

# 构建
[pnpm build / go build -o ./bin/server ./cmd/server / mvn package -DskipTests]

# 类型检查（单文件，秒级反馈——优先用这个）
[pnpm exec tsc --noEmit src/components/Button.tsx / mypy app/services/user.py]

# 测试（单文件优先）
[pnpm vitest run src/components/Button.test.tsx / pytest tests/test_user.py -x --tb=short]

# 全量测试
[pnpm test / pytest -x --tb=short / go test ./... / mvn test]

# Lint + 格式化（auto-fix 模式）
[pnpm lint --fix / ruff check . --fix && ruff format . / golangci-lint run --fix]

# 数据库迁移（如有）
[pnpm db:migrate / alembic upgrade head / go run ./cmd/migrate]
```

---

## 项目结构

```
[目录树 + 每行一句注释说明职责]

src/
├── app/
│   ├── api/          → 路由处理（无业务逻辑，只做参数校验和调用 Service）
│   ├── (routes)/     → 页面路由 + Server Components
│   └── layout.tsx    → 根布局
├── services/         → 业务逻辑层（数据库查询、外部 API 调用）
├── schemas/          → 校验模型（Zod / Pydantic）
├── lib/              → 工具函数与配置（db client、auth 配置）
└── components/       → 可复用 UI 组件
```

---

## 代码约定

### 命名

- 组件文件：PascalCase（`UserProfile.tsx` / `UserProfile.vue`）
- 工具函数：camelCase（`formatDate.ts`）/ snake_case（`format_date.py`）
- Hook 命名：`use` 前缀（`useAuth.ts`）
- 常量：UPPER_SNAKE_CASE
- 测试文件：与源文件同目录，`*.test.ts` / `test_*.py`

### 类型

- TypeScript strict mode，严禁 `any`（特殊情况用 `// @ts-expect-error 原因`）
- 所有函数签名必须有返回类型注解
- Props 用 `interface`，联合类型/交叉类型用 `type`

### 模式示例

```typescript
// ✅ 正确：函数式组件 + named export
export function UserCard({ name, email }: UserCardProps) {
  return <div>{name}</div>;
}

// ❌ 错误：class 组件 + default export
export default class UserCard extends Component { ... }
```

### 项目类型规则

[按项目类型插入选中的公共规则。独立模式必须与 CLAUDE.md 的对应章节同步；`@AGENTS.md` 跨引用模式只在本文件保留。]

---

## 测试

- 框架：[Vitest / pytest + pytest-asyncio / Go testing + testify]
- E2E：[Playwright / Cypress / 无]
- 覆盖率目标：语句 ≥80%，分支 ≥75%
- 每个新功能至少一个测试
- 测试文件位置：[与源文件同目录 / tests/ 目录镜像 src/ 结构]
- 改代码必须跑相关测试，不能只依赖 CI

---

## Git 工作流

- 提交信息：Conventional Commits（`feat:` / `fix:` / `chore:` / `docs:` / `refactor:`）
- 分支命名：`feat/描述`、`fix/描述`、`chore/描述`
- 永远通过 PR 合并，禁止直接 push 到 main/master
- PR 标题格式：`[scope] 简短描述`
- 提交前必须通过 lint + test（本地跑，不依赖 CI 报错）

---

## 边界

### Always Do（必须执行）

- 修改代码后运行相关测试
- 为新导出的函数/类型添加类型声明
- 遵循已有文件的代码模式
- 提交前跑 lint + test

### Ask First（先问再做）

- 添加新的依赖
- 修改数据库 schema 或迁移文件
- 修改认证/授权逻辑
- 修改 CI/CD / 部署配置
- 重构涉及 3+ 文件的改动

### Never Do（绝对禁止）

- ❌ 提交 .env、API Key 或任何密钥
- ❌ 删除或跳过失败测试（除非明确授权）
- ❌ 直接 push 到 main/master
- ❌ 修改 vendor/、generated/、dist/、node_modules/ 等生成目录
- ❌ 使用 `any` 类型 / 裸 `except:` / 吞掉错误不处理

---

## 已知陷阱

1. [例：本地需要 .env.local 才能启动，模板见 .env.example]
2. [例：开发服务器端口是 3002 不是默认 3000]
3. [例：必须用 pnpm，npm/yarn 会导致 workspace 协议解析失败]
4. [例：Prettier 和 ESLint 规则冲突时，用 `pnpm lint --fix` 解决]
5. [例：改 schema 后必须生成迁移文件，不能用 db:push]

---

## 能力路由

[仅当项目有 Skills、MCP、Subagent 或 Hook 时填写，否则删除此节。独立模式将完整章节同步到 CLAUDE.md；`@AGENTS.md` 跨引用模式只保留在本文件。]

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

---

## 参考文档

- 完整架构设计 → `docs/ARCHITECTURE.md`
- API 设计规范 → `docs/api-guidelines.md`
- 部署流程 → `docs/deployment.md`
- 安全策略 → `docs/SECURITY.md`

---

> **维护提醒**：AI 同一个错误犯两次 → 立刻加一条规则。技术栈变更 → 同一个 PR 更新此文件。每季度通读一次，删掉过时内容。
