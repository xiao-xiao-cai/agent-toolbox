# 各项目类型专属章节示例

根据 Round 1（项目定位）识别项目类型，将选中的公共章节插入规则文件的“代码约定”部分：独立模式同时写入 AGENTS.md 与 CLAUDE.md；`@AGENTS.md` 跨引用模式只写入 AGENTS.md。

## 更新使用规则

- 以下内容是候选规则，不是覆盖现有文件的固定文本。
- 更新时只把与用户目标和项目扫描结果匹配的条目列入提案；保留现有自定义规则和项目特例。
- 独立模式的公共项目类型规则是原子变更：两份对应章节必须一起提案并获批；单文件仅限用户明确标记为文件专属的规则。
- `@AGENTS.md` 跨引用模式只在 AGENTS.md 放公共规则；删除 CLAUDE.md 的重复内容须单独获批。
- 示例中的占位符必须替换或删除，不能原样交付。
- 发现示例与现有规则冲突时列出冲突并等待用户选择，不静默覆盖。

---

## 前端项目（React / Vue / Next.js）

### 组件规范

- 一个文件一个组件，超过 200 行必须拆分
- Next.js：Server Components 默认，需要交互时才加 `"use client"`
- Props 用 `interface` 定义，紧贴在组件上方
- 事件处理函数用 `handle` 前缀（`handleSubmit`、`handleClick`）

### 状态管理

- 全局状态：[Zustand / Redux Toolkit / Pinia]（stores 放 `src/stores/`）
- 服务端状态：[React Query / SWR / TanStack Query]
- `useState` 仅用于 UI 局部状态
- **禁止** 用 `useEffect` 做数据获取

### 样式约定

- 仅使用 [Tailwind CSS] 工具类，禁止 CSS Modules 和 styled-components
- 条件类名用 `cn()` 工具函数（`src/lib/utils.ts`）
- 响应式：移动端优先（`sm:` → `md:` → `lg:`）

### 路由约定（Next.js App Router）

- 页面组件放 `src/app/(routes)/`
- 布局组件放 `src/app/(routes)/layout.tsx`
- API 路由放 `src/app/api/`（RESTful 风格，路径为 `/api/v1/...`）

---

## 后端项目（Python FastAPI / Go / Java Spring）

### API 设计

- 所有路由使用 `/api/v1` 前缀
- 请求/响应体全部用 [Pydantic v2 / Zod / Bean Validation] 模型（不用裸 dict/map）
- 响应统一使用 `status_code` + `response_model`
- 分页接口统一返回 `{ items, total, page, page_size }`

### 数据库约定

- Service 层做数据访问，路由层不写 raw query
- 迁移文件必须包含 up 和 down 函数（可完整回滚）
- **禁止**原地修改列类型——新建列 → 回填 → 删除旧列

### 错误处理

- 路由层：抛出统一 HTTP 异常（FastAPI `HTTPException` / Go `errors.New` + 中间件 / Spring `@ExceptionHandler`）
- Service 层：抛出自定义业务异常（定义在 `app/core/exceptions.py` / `internal/errors/`）
- 所有 4xx/5xx 统一使用 `ErrorResponse` schema
- **禁止**裸 `except:` / `catch (Exception e)` / `recover()` 吞掉所有错误

### 认证与授权

- JWT Token [24] 小时过期，middleware 统一校验
- 认证逻辑放 middleware/interceptor，不放路由处理函数
- **禁止**在代码中硬编码密钥——必须用环境变量

---

## 全栈 / Monorepo 项目

### Monorepo 结构

```
monorepo/
├── packages/api/       → [Fastify / FastAPI] API 服务
├── packages/web/       → [Next.js / Vue] 前端
├── packages/mobile/    → [React Native / Flutter] 移动端（如有）
└── packages/shared/    → 共享类型和工具函数
```

### 跨包规则（独立模式写在两份根规则文件；跨引用模式只写根 AGENTS.md）

- 所有包使用 TypeScript strict mode
- 共享类型放在 `packages/shared/src/types/`
- 跨包引用使用 workspace 协议：`"shared": "workspace:*"`
- **硬约束**：前端/移动端禁止引用 API 包内部模块（只能引用 shared）
- **硬约束**：修改 `packages/shared/src/types/api-contract.ts` 需要跨团队 Review

### 层间约束（写在对应子包规则文件；独立模式同步公共规则）

- API 层：不做 UI 渲染逻辑
- Web 层：不做直接数据库操作
- Shared 层：不含任何运行时副作用

---

## 纯文档 / 学习笔记仓库

### 文档规范

- 这是纯文档仓库，**无** build/test/lint 命令
- `参考-*.md` 文件是经典参考材料——**禁止修改**
- `.孤立图片/` / `_archive/` 是归档目录——**禁止删除**
- 重组文件后运行完整性检查：`python scripts/check_integrity.py`（如有）
- Shell：优先使用 [PowerShell（Windows）/ Bash（macOS/Linux）]
- 文件命名：`YYYY-MM-DD-描述.md` / `主题-子主题.md`

---

## Monorepo 子包规则文件结构（最小化版本，≤60 行）

```markdown
# packages/[name] — AGENTS.md

> 继承根 AGENTS.md 规则。本文件只写此包的差异规则。

## 包职责
[一句话说明这个包做什么]

## 包级命令
```bash
# 仅在此包目录下运行
pnpm dev
pnpm test
```

## 此包专属约定
[仅此包的特殊规则，根文件已覆盖的不重复]

## 此包专属边界
- Never: [此包特有的禁止操作]
```
