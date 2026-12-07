# 项目类型扩展片段

## 0. 用法

- 这些片段是 `AGENTS.template.md` 的可选扩展，只在项目确实偏离工具默认值时加入。
- 放在 `Code Style`、`Testing` 或 `Boundaries` 下面，不要另起一级标题。
- 每个片段先写“何时加入”，再给示例条目；没有对应技术栈就整段删除。
- 条目里的路径、命令、字段名要换成项目真实值；不要保留 `api/v1` 这类示例值。

## 1. 后端 API

何时加入：项目对外提供 HTTP/RPC API，且团队有统一的路径、分页、错误或状态码约定。

```markdown
### API Design

- 路由统一挂在 `/api/v1` 下；新增版本时复制路由组，不要原地改旧版本。
- 请求体用 schema 校验；不要直接把原始请求体传给业务层。
- 分页响应统一为 `{ items, total, page, page_size }`。
- 每个端点声明 response model 和 status code；不要只返回裸字典。
- 破坏性变更先加新字段/新端点，再弃用旧字段；不要直接改字段含义。
```

## 2. 数据库

何时加入：项目有迁移、ORM、多租户或共享 schema，且改错会造成数据损失。

```markdown
### Database

- 业务代码只通过 Service 层访问数据库；不要在路由或组件里直接拼 SQL。
- 迁移必须包含 up 和 down；down 要能在本地回滚。
- 不要原地修改已有列的类型或含义；新建列、回填、再删旧列。
- 多租户查询必须带租户条件；跨租户查询走管理员专用接口。
- 改 schema 后运行 `{{MIGRATION_CHECK_COMMAND}}`，确认迁移可重放。
```

## 3. 后端错误处理

何时加入：项目有统一错误响应、业务异常或日志规范。

```markdown
### Error Handling

- 对外错误统一返回 `{ code, message, details? }`；不要暴露堆栈。
- 业务错误抛自定义异常，由全局处理器映射为状态码；不要在每个 handler 里手写响应。
- 不要裸 `except`；捕获具体异常并保留原始上下文。
- 日志里不要写密钥、令牌、完整请求体。
```

## 4. 前端组件

何时加入：项目有组件目录规范、服务端/客户端组件区分或组件体积限制。

```markdown
### Components

- 一个文件一个组件；超过 200 行拆分，不要用注释分段硬撑。
- 默认使用 Server Components；需要状态或浏览器 API 时才加 `"use client"`。
- Props 用 `interface` 声明；不要用 `any` 或隐式解构。
- 组件只做展示和交互；数据获取放到页面、loader 或查询层。
```

## 5. 前端状态

何时加入：项目有明确的全局状态、服务端状态或表单状态方案。

```markdown
### State

- 服务端状态用 TanStack Query；不要用 `useEffect` 手动取数。
- 全局客户端状态用 Zustand；`useState` 只放组件局部状态。
- 表单状态用 React Hook Form；校验 schema 与后端共用。
- 不要在两个 store 之间双向同步；需要派生值就计算，不要复制。
```

## 6. 前端样式

何时加入：项目有设计系统、Tailwind 约定或响应式规范。

```markdown
### Styling

- 使用 Tailwind；不要新增全局 CSS 文件，除非是设计令牌。
- 条件类名用 `cn()` 合并；不要手拼字符串。
- 移动优先；断点用项目已有 token，不要临时写像素值。
- 颜色、间距、圆角从设计令牌取；不要硬编码十六进制。
```

## 7. Monorepo

何时加入：仓库有多个 package/app，且根规则与子包规则需要分工。

```markdown
### Monorepo

- 根 `AGENTS.md` 只写跨包规则；子包只写与根不同的部分。
- TypeScript 统一继承根 `tsconfig`；不要在每个包复制一份。
- 共享类型放 `packages/shared`；不要从 app 反向引用另一个 app 的内部模块。
- 包间依赖用 workspace 协议；不要用相对路径跨包引用。
- 改公共包后运行 `{{AFFECTED_PACKAGES_CHECK}}`，确认受影响包通过。
```

## 8. 文档仓库

何时加入：仓库只放文档，没有 build/test/lint，规则重点是链接和目录完整性。

```markdown
### Docs

- 本仓库没有 build/test/lint；不要凭空编造这些命令。
- `参考-*.md` 是上游原文，禁止修改；要补充观点就新建文件并链接过去。
- 重组目录后运行 `{{LINK_CHECK_COMMAND}}`，确认没有死链。
- 新增文档必须从入口 README 链接到，不要留孤岛页面。
```
