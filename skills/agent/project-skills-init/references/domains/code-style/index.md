# 代码编写（模块入口）

读入时机：命中多语言源码、格式或 lint 配置、语言版本约束、公共接口或代码风格争议时。

本模块是跨语言写法与工具链入口；具体语言默认值在 `languages/<语言>.md`。先按画像选分册与语言，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条。

## 先选分册（基础两册 = `naming-and-visibility` + `types-and-design`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有有源码的项目 | `naming-and-visibility` + `types-and-design` + 命中语言 | `formatting-and-layout` | — |
| 新建项目、没有成文规范 | `standards-and-sources` + `formatting-and-layout` + `tooling-and-gates` + 命中语言 | `types-and-design` | — |
| 已有 formatter、linter、类型检查 | `tooling-and-gates` + `formatting-and-layout` + 命中语言 | `naming-and-visibility` | — |
| 多语言、monorepo | `language-mapping-and-anti-patterns` + `formatting-and-layout` + 各命中语言 | `modules-and-files` | — |
| 库、SDK、公开 API | `naming-and-visibility` + `types-and-design` + `comments-and-markers` + `errors-and-concurrency` + 命中语言 | `modules-and-files` | `tooling-and-gates` |
| 存量代码风格混乱 | `standards-and-sources` + `tooling-and-gates` + `formatting-and-layout` + 命中语言 | `naming-and-visibility` | — |
| 生成代码、多包、导入争议 | `modules-and-files` + `tooling-and-gates` + 命中语言 | `comments-and-markers` | — |
| 空项目、只有技术选型 | `standards-and-sources` + `tooling-and-gates` + 命中语言 | — | `types-and-design` |

## 管什么、不管什么

管：规范来源与效力、格式与排版、命名与可见性、类型与函数设计、注释与标记、导入与文件组织、错误与并发、跨语言映射与反模式、工具基线与门禁。

不管：目录、包与模块布局归 `../structure/index.md`；调用方可见的错误语义、事务、幂等归 `../backend/index.md`；测试方法与覆盖率归 `../testing/index.md`；依赖治理与流水线归 `../operations/index.md`；评审流程归 `../review/index.md`；组件、样式 token 与前端可访问性归 `../frontend/index.md`；读者文档归 `../docs/index.md`。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 语言与版本 | 语言版本、编译目标、部署运行时 | 清单、toolchain、CI |
| 规范来源 | 采用官方、厂商、社区还是团队约定 | README、规范文档、评审记录 |
| 工具链 | formatter、linter、类型检查、配置继承 | 配置文件、脚本、CI 步骤 |
| 命名与可见性 | 包、类型、函数、常量、测试、导出面 | 现有公共接口与代码 |
| 类型与空值 | 可空性、边界、序列化 | 类型标注、DTO、接口 |
| 错误与并发 | 原因链、错误类型、取消、超时、资源 | 异常处理、任务创建点、池配置 |
| 文件与导入 | 导入分组、通配符、循环依赖、测试位置 | 导入语句、目录、依赖图 |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 2–4 轮推进，每轮 1–3 个。
1. 写画像：语言与版本、规范来源、工具链、项目形态、公开 API、存量状态。
2. 按上表选分册与命中语言；新建项目先定来源，已有工具链先读门禁，再补命名与类型。
3. 对选中条目找项目证据；工具能完全判定的写机制与例外，不逐条抄配置。
4. 压缩成 5–12 条；跨语言语义归本模块，语言默认值与命令归语言分册，目录与错误语义用指针。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [standards-and-sources.md](standards-and-sources.md) | 选来源、判效力、处理误引与废止时 |
| [formatting-and-layout.md](formatting-and-layout.md) | 定缩进、行宽、花括号、格式化提交时 |
| [naming-and-visibility.md](naming-and-visibility.md) | 定命名、布尔、常量、公开面时 |
| [types-and-design.md](types-and-design.md) | 定函数、类型、空值、序列化、复杂度时 |
| [comments-and-markers.md](comments-and-markers.md) | 定文档注释、待办、废弃与生成标记时 |
| [modules-and-files.md](modules-and-files.md) | 定导入、通配符、循环依赖、文件粒度时 |
| [errors-and-concurrency.md](errors-and-concurrency.md) | 定错误传播、取消、超时、资源释放时 |
| [language-mapping-and-anti-patterns.md](language-mapping-and-anti-patterns.md) | 多语言统一、边界命名、语言迁移时 |
| [tooling-and-gates.md](tooling-and-gates.md) | 定工具、配置、基线、门禁与迁移时 |

## 语言分册

具体语言默认值、硬规则、工具命令与来源核验在 `languages/index.md`。单语言只读命中一册；多语言按主要语言各读一册；跨语言边界先读本页与语言映射册。语言库是代码模块的语言书架，不是第二个领域入口。

## 建 Skill 判定

- 只有一两句“用 Prettier”“提交前跑 lint”：写进 AGENTS.md 或 CI，不建 Skill。
- 多语言、公开 API、错误/并发约定、工具链冲突，且误判代价高：建 Skill；把检查命令与例外写进完成条件。
- 只有技术选型、没有代码与工具配置：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把 L3 厂商规范当官方 | 与现有工具链冲突，争议无法裁决 | 标来源层级，按项目工具链择一 |
| 把语言默认值搬进跨语言册 | 两处维护，值漂移 | 跨语言只写原则，具体值归语言分册 |
| 把参考 MUST 当项目强制 | 规则失去项目依据 | 机制/工具/安全才升必须，项目 `[强制]` 要 E1/E2 |
| 把代码格式写进架构模块 | 与 structure 重复 | 格式归本模块，目录归 structure |
| 用单一语言习惯套多语言 | 冲突与误判 | 按语言读分册，共享约定单独写 |
| 把测试策略写进语言分册 | 与 testing 重复 | 测试方法归 testing，语言只写文件与框架 |
| 把生成代码纳入格式检查 | 噪声淹没真问题 | 按路径排除并保留生成标记 |

## 来源与核验

来源分层、易误引、废止与复核方法见 [standards-and-sources.md](standards-and-sources.md)；语言与工具版本以各语言分册「落地参考」的核验日期为准。风格偏好标「惯例」，阈值标「经验值（非标准）」，未读取原文的条目标「未直验」，不称官方强制；生成前按项目锁定版本复核。
