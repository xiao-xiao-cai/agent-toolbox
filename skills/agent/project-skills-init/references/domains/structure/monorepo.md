# 多包仓库（monorepo）结构

读入时机：判定单仓与多仓、选工作区工具、划包边界与公共 API、定发布单元目录、处置伪 monorepo、包爆炸或嵌套包时。

## 适用范围

覆盖一个仓库内多个可构建或可部署单元的组织：单仓与多仓的取舍、按产物角色与按领域的两种组织法、JS/TS、Python、JVM、Angular 的工作区机制、包边界与公共 API、产物与缓存、发布单元与目录的对应、常见反模式。不覆盖：限界上下文识别与模块化单体的三档物理形态归 `architecture-ddd-and-modularity.md`；版本策略与 tag 命名归 Git 模块 `release-and-tags.md`；前后端形态与契约层归 [fullstack.md](fullstack.md)；库的发布内容归 `library-and-cli.md`。

## 规范

### 1. 单仓与多仓

| 维度 | 单仓多包 | 多仓 | 结构侧含义 |
|---|---|---|---|
| 跨包改动 | 一个 PR 原子完成 | 多个 PR，按发布顺序协调 | 共享包与调用方能否同 PR 改 |
| 依赖版本 | 每个生态一个锁文件，版本天然一致 | 各自锁文件，易漂移 | 锁文件数量与升级窗口 |
| 代码复用 | 直接引用源码，无需发版 | 必须发布中间版本或 git 依赖 | 内部依赖协议 |
| 权限与可见性 | 仓库级，需 CODEOWNERS 按路径细化 | 仓库级天然隔离 | 敏感包是否必须拆仓 |
| CI | 需受影响分析，否则全量构建 | 各仓天然增量 | 任务编排与缓存 |
| 仓库体积 | 随时间膨胀，clone 与索引变慢 | 各自可控 | 成员数量上限 |
| 工具复杂度 | 高：编排、缓存、hoisting 规则 | 低 | 维护人门槛 |
| 适合场景 | 强耦合产品线、共享包多、同团队 | 组织边界清晰、合规隔离、单包开源 | — |

判定线：跨包改动每周都有，且每次都要发版、升级、再改另一个仓，单仓收益为正，经验值（非标准）：每周 1 次以上且涉及 2 个以上包；各包独立演进或需按承包方、合规域隔离时选多仓。仓库形态判定归 `forms-and-selection.md`，本册只写选定之后的结构。

### 2. 两种组织法

| 组织法 | 树 | 优点 | 缺点 |
|---|---|---|---|
| 按产物角色（推荐） | `apps/` 放可部署单元，`packages/` 放被依赖的库 | 一眼区分「跑起来的」与「被引用的」，主流工具默认 | 领域边界不体现在顶层 |
| 按领域 | `packages/orders/`、`packages/billing/`，应用也作为包 | 领域边界清晰，适合大型组织 | 需要额外元数据区分应用与库 |
| 组合 | `apps/` 加 `packages/<group>/*` | 兼顾角色与领域 | 分组目录本身不能是包 |

命名约定：

| 对象 | 约定 | 示例 |
|---|---|---|
| 应用目录 | `<产品>-<端>` 或角色名 | `apps/web`、`apps/admin`、`apps/api` |
| 库目录 | 能力名，不带 `lib-` 前缀 | `packages/ui`、`packages/auth` |
| JS 包名 | `@<org>/<能力>`，与目录名一致 | `@acme/ui` |
| Python member | 分发名 kebab-case，包内模块 snake_case | `packages/bird-feeder/src/bird_feeder/` |
| 配置包 | `config-<工具>` | `packages/config-eslint`、`packages/config-tsconfig` |
| 目录分隔符 | 全仓统一一种，不在同一层混用 `-` 与 `_` | — |

### 3. 工作区机制

工作区只解决三件事：成员发现、依赖解析、产物与缓存共享；包边界仍要单独表达。

**JS/TS**：Turborepo 的最小要求是每个包有 `package.json`、根有 `package.json` 与 `turbo.json`、全仓单一锁文件（必须）。pnpm 用 `pnpm-workspace.yaml` 声明成员，根唯一 `pnpm-lock.yaml`，依赖装在根 `node_modules/.pnpm`，内部依赖写 `workspace:*` 并在发布时替换为实际版本（推荐）。Nx 从 `package.json`、`project.json` 与插件发现项目，`nx.json` 的 `targetDefaults` 定义任务依赖，项目图可跨语言，受影响分析用 `nx affected`（可选）。

```text
my-monorepo/
├── apps/
│   ├── web/package.json
│   └── admin/package.json
├── packages/
│   └── ui/package.json
├── package.json
├── pnpm-workspace.yaml
├── turbo.json
└── pnpm-lock.yaml
```

两条硬约束：Turborepo 不支持嵌套包，分组目录本身不放 `package.json`（必须）；内部包名加组织前缀，避免与 registry 上的包冲突（必须）。

**Python**：uv workspace 的根也是 member，`members` 列出的每个目录必须各有 `pyproject.toml`（必须）；全工作区单一 `uv.lock`，`uv run --package <name>` 指定 member，member 之间默认 editable 安装（推荐）。根与其他 member 用 `[tool.uv.sources]` 的 `{ workspace = true }` 建立引用（推荐）；`requires-python` 取所有 member 的交集，全工作区一致（必须）。各 member 依赖冲突或需要独立 venv 时改用纯 path dependency（`{ path = "packages/<name>" }`），代价是失去统一锁与 `uv run --package`（可选）。

**JVM**：Maven 的聚合（`<modules>`）与继承（子模块 `<parent>`）是两件事，可同时存在但不互为前提（必须区分）。reactor 排序依据依次为模块间项目依赖、插件与插件依赖、build extension、父项目、`<modules>` 声明顺序，`dependencyManagement` 与 `pluginManagement` 不参与排序（必须知道）。根 POM 用 `packaging=pom`，版本统一放 `dependencyManagement` 或 BOM（推荐）；局部构建用 `-pl <module> -am` 连带依赖、`-amd` 连带依赖它的模块（推荐）。Gradle 的项目路径即目录路径，`services:api` 对应 `./services/api`；嵌套子项目必须设 `project(":services:api").projectDir`，否则产生空项目（必须）；Gradle 9.0.0 起项目目录缺失或只读会让构建直接失败（必须核对）；显式设置 `rootProject.name`，子项目名保留默认、全小写连字符（推荐）。

**Angular**：单应用 workspace 的源码在根 `src/`，多项目 workspace 在 `projects/<name>/src/`，两者结构一致（推荐沿用）。库有 `src/lib/`、`src/public-api.ts` 与自己独立的 `package.json`，`public-api.ts` 是唯一公共入口（必须）；`angular.json` 是所有项目的构建配置，目录必须与它一致（必须）。官方把多项目 workspace 定位为 monorepo 模型，适合共享库与全局配置；单应用不提前拆（可选）。

跨生态对照：

| 生态 | 工作区文件 | 成员清单 | 锁文件 | 内部依赖 |
|---|---|---|---|---|
| pnpm 与 Turborepo | `pnpm-workspace.yaml`、`turbo.json` | `packages/*` 等 glob | 根 `pnpm-lock.yaml` | `workspace:*` |
| uv | 根 `pyproject.toml` 的 `[tool.uv.workspace]` | `members` 与 `exclude` | 根 `uv.lock` | `{ workspace = true }` |
| Maven | 根 `pom.xml` | `<modules>` | 不适用 | `<dependency>` 加 reactor |
| Gradle | `settings.gradle.kts` | `include(...)` | 不适用 | `project(":name")` |
| Cargo | 根 `Cargo.toml` 的 `[workspace]` | `members` | 根 `Cargo.lock` | `path = "../x"` |

### 4. 包边界与公共 API

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 包入口 | 每个包声明唯一公共入口（必须） | 有多包 | `package.json#exports`、`public-api.ts`、`src/lib.rs`、`__init__.py` | 「只从包名或入口文件导入」 |
| 内部依赖 | 用工作区协议或项目依赖，不写固定版本（推荐） | 包之间相互引用 | 包清单、`[tool.uv.sources]`、`include(...)` | 「内部依赖走工作区解析」 |
| 跨包导入 | 禁止深路径引用其他包的源码（必须） | 任何多包仓库 | 现有 import 语句、lint 规则 | 「跨包引用只写包名，深路径由 lint 拦截」 |
| 私有实现 | 不打算公开的实现放 `internal/` 或私有模块（推荐） | Go、Rust、JVM、Python | `internal/` 目录、`pub(crate)`、`__all__` | 「实现留在包内，公共 API 显式导出」 |
| 依赖图 | 无环且有校验（必须） | 包数量增长后 | Nx 图、Gradle 依赖、ArchUnit、import-linter | 「新增依赖前核对依赖图，不引入反向边」 |
| 应用与库 | 应用不被其他包引用，可复用能力下沉到库（必须） | 有 `apps/` 与 `packages/` | 跨包 import 指向 `apps/*` | 「应用只做装配，公共能力进 `packages/`」 |

边界手段按生态取用：`exports`（Node）、`public-api.ts`（Angular 库）、`pub use`（Rust）、`__all__`（Python）、`internal/`（Go，编译器强制）、`no-restricted-imports` 等 lint 规则（TS）。反模式是包与包之间直接引用 `../../other-package/src/internal/foo`：包会退化为目录，独立构建与缓存都失去意义。

### 5. 产物、缓存与发布单元

| 工具 | 产物或缓存 | 入库 |
|---|---|---|
| Turborepo | `.turbo/`、各包 `dist/` | 否 |
| Nx | `.nx/cache/`、`.nx/workspace-data/`、各包 `dist/` | 否 |
| uv | 根 `.venv/`、`uv.lock` | `.venv` 否，`uv.lock` 是 |
| Cargo | 根 `target/` | 否 |
| Maven | 各模块 `target/` | 否 |
| Gradle | 各项目 `build/`、根 `.gradle/` | 否 |
| Angular | `dist/`、`.angular/` | 否 |

发布单元与目录一一对应：`apps/<name>` 不按包发布，可产出镜像；`packages/<name>` 取 internal-only、fixed 或 independent。fixed 为全仓同版本，independent 为各自 SemVer；tag 命名、CHANGELOG 与发布流程归 Git 模块 `release-and-tags.md`，本册不写策略。

### 6. 反模式

| 反例 | 表现 | 判断 | 改法 |
|---|---|---|---|
| 伪 monorepo | 多个项目塞进一个仓库，各自锁文件、无统一构建 | 无收益，只多一层目录 | 合并工作区与锁文件，或拆回多仓 |
| 包爆炸 | 每个组件一个包 | 维护成本大于复用收益 | 按内聚性合并，能力边界而不是文件边界 |
| 循环依赖 | `ui` 依赖 `utils`，`utils` 又依赖 `ui` | 构建顺序无解 | 抽第三个包，或用依赖图工具拦截 |
| 嵌套包 | `apps/a` 与 `apps/a/b` 都是包 | Turborepo 明确不支持 | 改 `packages/group/*`，分组目录不放清单 |
| 应用当库用 | `apps/web` 被其他包 import | 应用不应有公共 API | 能力下沉到 `packages/` |
| 跨包深引用 | `import '../../pkg/src/internal/x'` | 包退化为目录 | 只经包名导入，深路径加 lint 禁止 |

## 项目化示例

**S · 单产品双端**：`apps/` 加 `packages/` 两角色，pnpm 加 Turborepo，规则量 6–8 条（工作区声明、单锁文件、内部依赖协议、`exports`、受影响构建、缓存目录、无嵌套包、组织前缀）。

```text
web-platform/
├── apps/
│   ├── web/
│   └── admin/
├── packages/
│   └── ui/
├── package.json
├── pnpm-workspace.yaml
├── turbo.json
└── pnpm-lock.yaml
```

**M · 前后端 monorepo**：每个生态一个锁文件，契约包单列，规则量 9–12 条（在 S 之上加跨语言锁文件、契约包入口、包边界 lint、发布单元）。

```text
product/
├── apps/
│   ├── web/
│   └── api/
├── packages/
│   ├── contracts/
│   ├── ui/
│   └── config-eslint/
├── package.json
├── pnpm-workspace.yaml
├── turbo.json
├── pyproject.toml          # uv workspace 根
└── uv.lock
```

**L · 多语言平台**：Nx 统一项目图，TS、Python、JVM 各自工具链独立可用，规则量 12–15 条（在 M 之上加跨语言项目图、CODEOWNERS 按包、fixed 版本、受影响 CI、成员数量上限）。

```text
platform/
├── apps/
│   ├── web/
│   ├── console/
│   └── gateway/
├── packages/
│   ├── contracts/
│   └── sdk/
├── services/
│   └── billing/            # uv member
├── libs/
│   └── pricing/            # Gradle 子项目
├── nx.json
└── CODEOWNERS
```

## 核对

- `git ls-files | rg '/package.json$'` 与工作区 glob 对照，确认没有嵌套包与漏登记成员。
- `pnpm -r list --depth -1`、`uv tree --package <member>`、`gradle projects`、`mvn -q -pl <module> -am validate` 核对成员与依赖边；`nx graph` 或 `turbo run build --dry=json` 核对任务图与受影响范围。
- 每个包检查唯一公共入口是否存在，`package.json#exports` 是否列出对外子路径。
- 检查锁文件数量：每个生态一个，多出即伪 monorepo 信号。
- 检查 `apps/*` 是否被其他包 import，命中即「应用当库用」。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 只把目录并进一个仓库，不统一锁文件与构建 | 伪 monorepo，协调成本上升而收益为零 | 统一工作区，或拆回多仓 |
| 每个文件一个包 | 安装、构建、发版成本成倍 | 按能力合并，保留公共 API |
| 包之间深路径引用源码 | 独立构建与缓存失效 | 只经入口导入，lint 拦截深路径 |
| `apps/a` 下再放一个包 | 工具吞掉子目录，构建异常 | 改分组目录结构，分组层不放清单 |
| 循环依赖靠人工记忆维持顺序 | 构建偶发失败、无法并行 | 依赖图工具拦截，抽公共包 |
| 应用被当库引用 | 应用承担两套职责，发布边界混乱 | 能力下沉到 `packages/` |

## 边界与指针

- 限界上下文识别、模块化单体与共享内核归 `architecture-ddd-and-modularity.md`。
- 工作区工具细节、成员发现与锁文件归本册。
- 版本策略、tag、CHANGELOG 与发布流程归 Git 模块 `release-and-tags.md`。
- 单应用何时升级为多包的信号、包内源码根与入口归 [single-app.md](single-app.md)；前后端形态、契约层与部署产物归 [fullstack.md](fullstack.md)。
- 库与 CLI 的发布内容、`files` 与 `exports` 取舍归 `library-and-cli.md`。
- 测试位置、构建产物与生成代码的入库策略归 `cross-cutting-assets.md`；忽略规则归 Git 模块。
- 存量拆分与迁移执行归 `anti-patterns-and-migration.md`。

## 落地参考（核验日期 2026-12-05）

- Turborepo 的最小要求为每个包有 `package.json`、根 `package.json` 与 `turbo.json`、单一锁文件；不支持嵌套包，内部包建议加组织前缀。
- pnpm 的 `workspace:*` 在发布时替换为实际版本，根锁文件唯一，依赖安装在根 `node_modules/.pnpm`。
- Nx 从包清单、`project.json` 与插件发现项目，`targetDefaults` 定义任务依赖，项目图支持 TS 与 JVM 混合。
- uv workspace 的根也是 member，全工作区单一 `uv.lock`，`uv run --package` 指定成员，成员间默认 editable，`requires-python` 取交集；依赖冲突场景改用 path dependency。
- Maven reactor 排序不参考 `dependencyManagement`；`-pl`、`-am`、`-amd` 分别选择模块、依赖与反向依赖。
- Gradle 9.0.0 起项目目录缺失或只读直接失败；项目路径即目录路径，嵌套需显式 `projectDir`。
- Angular 多项目 workspace 的源码在 `projects/<name>/src/`，库以 `public-api.ts` 为唯一入口并有独立 `package.json`；新建项目默认 standalone，通常没有 `AppModule`。
- pnpm、Turborepo、Nx、uv、Gradle 与 Angular 的行为随版本演进，生成规则前以项目锁文件与当前官方文档复核。
