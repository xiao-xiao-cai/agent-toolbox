# 目录结构与架构映射（模块入口）

读入时机：新增或移动文件、划分模块或包、选架构风格、接前后端/多包/文档仓库、处理构建产物或迁移存量结构时。

本模块是规范全集，不是项目规则。先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条。

## 先选分册（基础三册 = `principles-and-naming`、`root-and-metadata`、`cross-cutting-assets`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有有代码的项目 | 基础三册 | `forms-and-selection`、`architecture-selection-and-migration` | — |
| 单部署单元应用 | 基础三册 + `single-app` + 命中生态 | 命中架构风格分册 | 多包、前后端、库、文档仓库 |
| 多部署单元、多包共享 | 基础三册 + `monorepo` + 命中生态 | `architecture-ddd-and-modularity`、`fullstack` | `document-repo` |
| 前后端独立构建或部署 | 基础三册 + `fullstack` + `single-app`（两侧）+ 命中生态 | `architecture-presentation`、`monorepo` | `document-repo` |
| 库、SDK、CLI、插件 | 基础三册 + `library-and-cli` + 命中生态 | `architecture-selection-and-migration` | 前后端、多包 |
| 纯文档、知识库、规范手册 | `principles-and-naming` + `document-repo` | `root-and-metadata` | 其余分册 |
| 桌面应用 | 基础三册 + `single-app` + `stack-desktop-tauri` + `stack-go-rust` | `architecture-presentation` | `fullstack` |
| 已有分层/整洁/DDD/VSA/CQRS/MVVM 约定 | 基础三册 + 命中风格分册 | `architecture-selection-and-migration` | 其他风格分册 |
| 要选架构风格或改造分层 | 基础三册 + `architecture-selection-and-migration` | 命中风格分册 | — |
| 存量重构或迁移 | 基础三册 + `anti-patterns-and-migration` | 命中形态与风格分册 | — |
| 单文件脚本、一次性工具 | `principles-and-naming` + `root-and-metadata` | 横切资产（最小集） | 多数分册 |
| 只有技术选型、尚无代码 | `forms-and-selection` | `architecture-selection-and-migration` | 生态细节 |

## 管什么、不管什么

管：文件与目录放哪、叫什么、层级与边界；源码根、入口、公共 API、测试、文档、配置、产物、生成物、归档、根目录与协作文件位置；项目形态（文档仓库、单应用、多包、前后端、库/CLI、桌面）；架构风格到目录与依赖规则的映射；单仓/多仓与包边界；构建输入输出目录；技术栈官方布局与规定强度；存量迁移与反模式。

不管：忽略规则、行尾属性、凭据、大文件/LFS、子模块/worktree、提交与发布归 Git 模块；审查归 `../review/index.md`；测试覆盖与运行命令归 `../testing/index.md`；配置取值、密钥、部署与流水线归 `../operations/index.md`；文档内容与读者入口归 `../docs/index.md`；组件状态、样式与无障碍归 `../frontend/index.md`；函数与类型命名、语言写法归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`；翻译资源文件的物理位置按本模块目录规则放置，命名空间、键与加载语义不归本模块，归 `../frontend/i18n-keys-and-resources.md`；后端接口契约、事务与迁移的应用侧兼容归 `../backend/index.md`；迁移执行归 `../operations/index.md`。本模块不设红线：目录决策可通过迁移与兼容层回退；凭据、历史改写与已发布 tag 等不可逆动作归 Git 模块。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 形态与产物 | 产出物、部署单元、发布方式 | 构建清单、部署描述、发布配置、README |
| 工作区 | 包清单、成员、锁文件 | `pnpm-workspace.yaml`、`package.json#workspaces`、`pyproject.toml` 的 workspace、`settings.gradle.kts`、`pom.xml` 的 modules、`Cargo.toml` 的 workspace |
| 源码根与入口 | 源码根、入口、公共 API | `main.ts`、`main.py`、`main.rs`、`cmd/`、`manage.py`、`package.json#main/exports`、`pyproject.toml#scripts`、`public-api.ts` |
| 分层与依赖 | 第一层切分、依赖方向、强制手段 | 目录树、`tsconfig` paths、`exports`、`internal/`、ArchUnit/import-linter/NsDepCop 配置 |
| 框架布局 | 官方约定与偏离点 | Next/Vite/Angular/Django/Spring/Tauri 配置 |
| 测试位置 | 运行器默认扫描、命名 | pytest `testpaths`、vitest `include`、Surefire、`_test.go`、`tests/` |
| 文档与站点 | 文档目录、站点源与产物 | `docs/`、`mkdocs.yml`、`docusaurus.config.*`、`conf.py` |
| 产物与生成 | 产物目录、生成代码、入库策略 | `dist/`、`build/`、`target/`、`.next/`、codegen 配置、`.gitignore`（只读） |
| 根目录与协作 | 根文件、协作文件位置 | 根目录清单、`CONTRIBUTING`、`.github/`、`CODEOWNERS`、 |
| 存量与迁移 | 旧目录、转发层、迁移计划 | 目录残留、提交历史、迁移文档、ADR |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 4 轮推进，每轮 1–3 个；答复写进选型表与决策记录。
1. 写画像：技术栈、交付形态、部署单元、公开度、协作、发布、仓库形态、架构风格、变更特征、存量状态、用户需求；未知项标待确认。
2. 按上表选分册；简单项目 2–3 个，团队/多包/前后端项目通常 6–9 个，分批读取，不一次读全模块。
3. 有架构风格时先读 `architecture-selection-and-migration`，再读命中风格分册；官方框架树只从 `stack-*` 取。
4. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`；依赖规则无强制手段时只写 `[建议]`；用户采纳记 E1。
5. 压缩成 5–12 条；把模块、分册、选中条目、未选理由写进 `ACCEPTANCE.md` 选型表。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [principles-and-naming.md](principles-and-naming.md) | 定命名、分层形态、边界表达、深度与扇出阈值时 |
| [forms-and-selection.md](forms-and-selection.md) | 判定项目形态、单仓与多仓、升级或降级信号时 |
| [architecture-mvc-and-layers.md](architecture-mvc-and-layers.md) | 项目按 controller/service/model 分层、用 MVC 框架或 N-tier 时 |
| [architecture-hexagonal-onion-clean.md](architecture-hexagonal-onion-clean.md) | 声明六边形/洋葱/整洁，或要加依赖倒置与架构测试时 |
| [architecture-vertical-slices-cqrs.md](architecture-vertical-slices-cqrs.md) | 按用例切片、局部 CQRS、评估 VSA 门槛时 |
| [architecture-ddd-and-modularity.md](architecture-ddd-and-modularity.md) | 划分限界上下文、模块化单体、共享内核时 |
| [architecture-presentation.md](architecture-presentation.md) | 前端/移动端 feature 布局、MVVM、状态放哪时 |
| [architecture-selection-and-migration.md](architecture-selection-and-migration.md) | 选风格、比较风格、规划风格间迁移时 |
| [single-app.md](single-app.md) | 单应用源码根、入口、通用模板时 |
| [monorepo.md](monorepo.md) | 多包、workspace、包边界、发布单元目录时 |
| [fullstack.md](fullstack.md) | 前后端分离、契约层、部署产物时 |
| [library-and-cli.md](library-and-cli.md) | 库、SDK、CLI、发布内容边界时 |
| [document-repo.md](document-repo.md) | 知识库、规范手册、文档站点时 |
| [stack-python.md](stack-python.md) | Python 项目官方布局与冲突取舍时 |
| [stack-js-ts.md](stack-js-ts.md) | Next/Vite/Vue/Angular 项目布局时 |
| [stack-jvm.md](stack-jvm.md) | Maven/Gradle/Spring Boot/Modulith 布局时 |
| [stack-go-rust.md](stack-go-rust.md) | Go 官方项目形态、Cargo/workspace 布局时 |
| [stack-desktop-tauri.md](stack-desktop-tauri.md) | Tauri 双项目结构、前端产物进入构建时 |
| [root-and-metadata.md](root-and-metadata.md) | 根目录清单、协作文件、归档、CI 配置位置时 |
| [cross-cutting-assets.md](cross-cutting-assets.md) | 测试位置、配置模板、产物、生成代码时 |
| [anti-patterns-and-migration.md](anti-patterns-and-migration.md) | 接手存量结构、做目录迁移、结构评审时 |

## 建 Skill 判定

- 只有一两句「源码放 `src/`、测试放 `tests/`」：写进 AGENTS.md，不建 Skill。
- 多包、发布单元、前后端、文档站、架构风格或迁移，且误放代价高：建 Skill；依赖图与目录检查写进完成条件。
- 架构风格只有名称、没有强制手段与项目证据：不建风格 Skill，列入待建立。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把模块全量搬进项目 Skill | 入口膨胀，触发后难执行 | 按画像选 5–12 条 |
| 把官方目录树当项目事实 | 规则与项目实际不符 | 只写实际路径与例外，官方树留模块 |
| 把架构风格名当目录合规 | 声明整洁/DDD 但依赖照旧 | 检查架构测试、独立项目或容器边界 |
| 把经验阈值写成门槛 | 规则无依据、无法裁决 | 标经验值，默认 `[建议]` |
| 只写目录名，不写依赖方向 | 无法判定是否越界 | 写条件、动作与核对方式 |

## 来源与核验

整理自 PyPA、FastAPI、Django、pytest、Next.js、Vite、Vue、Angular、Maven、Gradle、Spring Boot、Spring Modulith、Go、Cargo、Tauri、Rails、Laravel、ASP.NET Core、NestJS、Phoenix、Flutter、Diátaxis、12-Factor、GitHub Docs、Turborepo、pnpm、uv、Nx，以及 Martin Fowler、Alistair Cockburn、Jeffrey Palermo、Robert C. Martin、Jimmy Bogard 的公开文档，并参考 2026-12-05 版项目目录结构调研稿。平台能力、框架版本与目录约定以「落地参考」标注的核验日期为准；生成前复核当前文档。
