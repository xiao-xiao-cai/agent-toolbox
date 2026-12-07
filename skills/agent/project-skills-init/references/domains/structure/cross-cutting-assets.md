# 横切资产与生成物位置

读入时机：放测试、写配置模板、判定构建产物或生成代码是否入库、整理 fixtures 与生成目录时。

## 适用范围

覆盖不归属单个业务模块、位置却决定构建与 CI 的五类内容：文档、测试、配置、构建产物、生成代码。本册回答「放在哪、谁产生、谁消费、是否入库、怎么核对」，不回答「忽略规则怎么写」「测试跑到什么程度」。

- 忽略规则写法、已跟踪文件解绑、行尾与属性归 Git 模块 `repository-hygiene.md`。
- 测试覆盖范围、断言分层与运行命令归 `../testing/index.md`。
- 配置四层模型、取值、密钥、流水线与部署目录归 `../operations/index.md`；本册只定模板位置与暴露规则。
- 文档内容、导航与读者入口归 `../docs/index.md`。

## 规范

### 1. 五类资产的生命周期

| 资产 | 谁产生 | 谁消费 | 是否入库 | 典型位置 |
|---|---|---|---|---|
| 文档 | 人 | 人、文档站构建器 | 源入库，站点产物不入库 | `docs/`、根 `README.md`、`CHANGELOG.md` |
| 测试 | 人 | 测试运行器、CI | 入库 | 由运行器默认扫描决定（第 2 节） |
| 配置 | 人写模板，环境给值 | 应用运行时 | 模板入库，真实值不入库 | 根 `.env.example`、按环境文件、平台配置中心 |
| 构建产物 | 构建器 | 部署、包管理器 | 不入库 | `dist/`、`build/`、`target/`、`.next/` |
| 生成代码 | 代码生成器 | 编译器、IDE | 二选一（第 5 节） | `generated/`、`gen/`、`src/api/generated/` |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 位置来源 | 先取运行器或构建工具的默认位置，再谈目录偏好（必须） | 所有项目 | 测试与构建配置、工具默认约定 | 「测试放 `<runner 默认路径>`」 |
| 资产归属 | 按谁产生、谁消费分目录，不按扩展名混放（必须） | 出现同类文件散落 | 目录树与引用关系 | 「生成物与手写源码分目录」 |
| 入库判定 | 可重建的一律不入库；确需入库的写明来源与再生成命令（必须） | 有构建链 | `.gitignore`（只读）、CI 产物清单 | 「`dist/` 不入库」 |
| 测试可见性 | CI 打印实际执行的用例数，0 个用例不算通过（推荐） | 有 CI | 测试报告与日志 | 「CI 输出用例数」 |
| 例外登记 | 任何入库的产物或生成物在仓库内留一处说明（推荐） | 存在例外 | 目录说明、构建脚本 | 「例外写在 `<目录>/README.md`」 |

### 2. 测试位置由运行器默认扫描决定

位置不是偏好问题：运行器扫不到的位置等于没有测试，CI 可能仍显示通过。

| 生态 | 运行器 | 默认扫描位置 | 命名要求 | 不匹配的后果 |
|---|---|---|---|---|
| Python | pytest | `testpaths` 配置优先，未配置则从当前目录递归 | `test_*.py`、`*_test.py`；函数 `test_*`，类 `Test*`（带 `__init__` 的类不收集） | 收集为 0，CI 仍绿 |
| Python | unittest | `python -m unittest discover` 从起始目录递归 | `test*.py`（`-p` 默认模式） | 文件不可导入或收集为 0 |
| Java | Maven Surefire | `src/test/java` | `Test*`、`*Test`、`*Tests`、`*TestCase` | 构建成功但测试数为 0 |
| Java/Kotlin | Gradle Test | `src/test/java` 等 test source set | 由测试框架发现，命名不强制 | 源集未登记则整目录不执行 |
| Go | `go test` | 与被测源码同目录 | `*_test.go` | 扫描不到独立 `tests/` 目录，外置即失效 |
| Rust | `cargo test` | 源码内 `#[cfg(test)]` 模块 + `tests/*.rs` | `tests/*.rs` 每文件一个集成测试目标 | 集成测试只能访问 `pub` API，内部细节测不到 |
| JS/TS | Vitest | `include`（默认 `*.test.*`、`*.spec.*` 及 `.ts`/`.tsx` 变体） | `.test.`、`.spec.` 中缀 | 改过 `include` 后旧路径不再收集 |
| JS/TS | Jest | `__tests__/` 与 `*.test.*`、`*.spec.*`；`testMatch`、`testPathIgnorePatterns` 可改 | 同上 | 自定义目录未写进配置即漏扫 |
| E2E | Playwright、Cypress | `e2e/`、`tests/e2e/`、`cypress/e2e/` 等约定目录，以 `testDir`、`specPattern` 一类的配置为准 | 工具各自约定 | 与单测混跑，时长与稳定性失控 |

三种关系只在运行器要求时才成立，其余按推荐选择：

| 关系 | 示例 | 适用条件 | 改用的代价 |
|---|---|---|---|
| 同目录并列 | `auth.go` + `auth_test.go`；Rust 内联 `#[cfg(test)]` | 语言工具链要求同包或同文件 | 外置后测不到未导出符号 |
| 镜像目录 | `src/main/java/<pkg>/OrderService.java` ↔ `src/test/java/<pkg>/OrderServiceTest.java` | 构建工具已定义 test source set | 外置要改构建配置并维护两套路径 |
| 集中目录 | `tests/test_order.py`、`tests/unit/`、`tests/e2e/` | 运行器允许且推荐外置 | 改 `testpaths` 或 `include` 后可能漏扫 |

测试目录内部按执行层划分，层级名与 CI 阶段对应：

```text
tests/
├── conftest.py 或 setup.ts     共享 fixture 与全局钩子
├── unit/                       纯逻辑，无 IO
├── integration/                真实数据库、HTTP、文件系统
├── e2e/                        端到端，可独立成目录或包
├── fixtures/
│   ├── input/
│   └── expected/
└── helpers/                    仅测试引用的工具
```

- `unit/`、`integration/`、`e2e/` 是执行层，不按功能域划分；没有真实 IO 的用例不放 `integration/`。
- `fixtures/` 里的大样本用生成脚本加小型样本，只提交脚本与样本（推荐）；体积判据归 Git 模块。
- `helpers/` 不被生产代码 import，否则会被打进产物；移动或合并前先确认无跨层引用。

### 3. 配置：只定位置与模板

| 位置 | 放什么 | 是否入库 | 备注 |
|---|---|---|---|
| 根 `.env.example` | 键清单、占位值、必填标记 | 入库 | 键名与读取入口一一对应 |
| 按环境文件 | `application-{profile}.yml`、`.env.development` | 推荐入库 | 只放非敏感差异，激活方式写进 README |
| 平台配置中心、Secret | 生产密钥与会话凭据 | 不入库 | 注入方式归 `../operations/index.md` |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 模板完整性 | 新增配置项同步 `.env.example`，必填项有标记（必须） | 有环境变量 | 示例文件与读取入口 | 「新增变量同步示例」 |
| 环境区分 | 环境差异走配置文件与代码默认值，不写死在代码里（推荐） | 多环境部署 | 配置文件、激活变量 | 「环境差异走配置文件」 |
| 前端公开前缀 | `VITE_`、`NEXT_PUBLIC_` 下只放可公开值，密钥改服务端注入（必须） | 有前端构建 | `.env` 与产物中的字符串 | 「公开前缀无密钥」 |
| 暴露规则 | 前缀变量在构建期内联进产物，按已公开对待，改名或加前缀需重建（必须） | Vite、Next.js | 构建产物检索结果 | 「新增公开变量先假定会被读到」 |

四层模型、优先级顺序、密钥轮换与生产注入归 `../operations/index.md`；`.env*` 的忽略写法与 `!.env.example` 例外归 Git 模块。

### 4. 构建产物目录

路径由工具决定，不自创目录名。本表只给位置与是否入库，忽略规则的写法归 Git 模块。

| 工具 | 产物目录 | 是否入库 | 备注 |
|---|---|---|---|
| Maven | `target/` | 不入库 | 官方定义为构建输出根 |
| Gradle | `<子项目>/build/` | 不入库 | 多项目按子项目分别生成 |
| Cargo | `target/` | 不入库 | workspace 共享一个目录 |
| Go | 无默认目录 | 不入库 | `go build -o bin/app` 自行指定，`bin/` 按项目约定 |
| Python（build） | `dist/`、`build/`、`*.egg-info/` | 不入库 | `python -m build` 产物 |
| Vite | `dist/` | 不入库 | `build.outDir` 默认值 |
| Next.js | `.next/`；静态导出 `out/` | 不入库 | 导出产物按发布通道另放 |
| Angular | `dist/`、`.angular/` | 不入库 | 输出路径在 `angular.json` |
| Vue（create-vue） | `dist/` | 不入库 | Vite 默认 |
| Tauri | `src-tauri/target/` + 前端 `dist/` | 不入库 | 两处都要核，只忽略一处仍会入库 |
| Docusaurus | `build/` | 不入库 | 站点产物 |
| MkDocs | `site/` | 不入库 | 站点构建的默认输出目录 |
| Sphinx | `_build/` | 不入库 | 与 `make html` 输出一致 |
| Turborepo | `.turbo/` | 不入库 | 任务缓存 |
| Nx | `.nx/cache/`、`.nx/workspace-data/` | 不入库 | 缓存与工作区数据 |

需要随仓库分发的二进制与站点产物走发布通道（Releases、`gh-pages` 一类），不占用主分支。核对方式：新 clone 后构建一次，`git status --short` 应为空（推荐）。

### 5. 生成代码

| 策略 | 做法 | 优点 | 代价 | 适用条件 |
|---|---|---|---|---|
| 入库 + CI 校验 | 产物提交，CI 重新生成后比对无 diff | 新 clone 可直接编译，IDE 索引完整 | diff 有噪音，需防手改 | 生成器安装成本高、评审依赖产物 |
| 构建时生成 | 产物忽略，构建前执行同一命令 | 仓库干净，永不漂移 | 构建依赖生成器，IDE 需先跑一次 | 生成器可装、构建链可编排 |

生成产物入库却不做 CI 校验的做法不可保留（必须）：它等于允许手改，产物与源长期不一致。遇到这种状态先补校验，补不上就改为构建时生成。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 文件头标注 | 生成文件首行写 `Code generated by <tool>; DO NOT EDIT.`（推荐） | 有代码生成 | 生成物首行、工具约定 | 「生成文件不手改」 |
| 目录可识别 | `generated/`、`gen/`、`__generated__/` 或 `*.pb.go` 一类后缀（推荐） | 生成物与手写代码同层 | 目录名与文件后缀 | 「生成物进 `generated/`」 |
| 命令可复现 | 生成命令写进 `Makefile`、`package.json` scripts 或 `justfile`，CI 与本地同一条（必须） | 所有生成链 | 脚本入口与 CI 步骤 | 「生成只跑脚本，不手工拼命令」 |
| 迁移路径 | 改生成物位置先改生成配置再重生成，不手改产物（必须） | 生成物迁目录 | 生成配置与产物 | 「改配置后重新生成」 |

| 生成物 | 典型文件 | 常见位置 |
|---|---|---|
| protobuf（Go） | `*.pb.go` | 与 `*.proto` 同目录，或 `internal/gen/` |
| protobuf（Python） | `*_pb2.py`、`*_pb2_grpc.py` | 包内 `generated/` |
| protobuf（TS） | `*.pb.ts` | `src/gen/` |
| OpenAPI 客户端 | `types.ts`、`api-client/` | `packages/contracts/src/generated/` |
| GraphQL | `__generated__/`、`graphql.ts` | 就近或集中 |

vendor 只在校验和固定、离线或合规可审计时入库（可选）；入库后记录来源、版本与校验和，许可证随目录，更新走还原或生成命令且单独提交，不手改第三方代码（必须）。

## 项目化示例

**新项目**：按运行器默认位置建 `tests/unit/`、`tests/integration/`、`tests/fixtures/`；根放 `.env.example`；`.gitignore` 只覆盖第 4 节里实际用到的产物（写法归 Git）；生成代码默认构建时生成，命令写进脚本。

**存量项目**：只读盘点运行器配置与 `git ls-files` 中的产物，再对照第 2、4 节列偏差；测试散落按运行器默认路径归位，一次迁一类；已入库的生成物先补 CI 校验，再决定是否改为构建时生成；`VITE_`、`NEXT_PUBLIC_` 前缀下的真实密钥先撤前缀再轮换。

**迁移中**：产物与生成物同时改位置时，先改构建输出与生成配置，再改引用，最后清缓存；每步后用新 clone 构建核对 `git status`。

## 核对

```bash
git status --short --untracked-files=all
git ls-files | grep -E '(^|/)(dist|build|target|out|site|_build|\.next|\.turbo)(/|$)'
pytest --collect-only -q
mvn -q test
go test ./... -list '.*'
cargo test --no-run
npx vitest run
npx jest --listTests
```

只读核对，不修改配置；用例数为 0 与命令失败要分开报告。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 测试放进包内但运行器不扫描（如 `src/orders/tests/` 未被 `include` 指向） | 收集为 0，CI 仍绿 | 归位到运行器默认路径，或显式写配置并核对用例数 |
| `src/src/`、`pkg/pkg/` 双重源码目录 | 入口与导入双重点击才到达，打包配置易错 | 删除多余层，同步入口、别名与 import |
| 测试散落（根部 `test_foo.py`、`src/` 内 `foo.test.ts`、`src/main/java` 内 `FooTest.java`） | 运行器漏扫，测试辅助代码被打进产物 | 每个生态只留一种位置，统一命名 |
| 源码与产物混放（`dist/` 与 `src/` 同级且入库） | 无意义 diff、仓库膨胀、构建期密钥泄露 | 产物移出索引，按第 4 节归位，写法归 Git |
| 生成物入库但无校验 | 手改与漂移无法发现 | 补 CI 重生成比对，或改为构建时生成 |

## 边界与指针

- `.gitignore` 写法、已跟踪文件解绑、行尾属性归 Git 模块 `repository-hygiene.md`；本册只给位置与是否入库。
- 测试覆盖范围、断言分层与运行命令归 `../testing/index.md`；E2E 在流水线中的触发归 `../operations/index.md`。
- 配置分层、取值与密钥管理归 `../operations/index.md`；本册只定模板位置与前端暴露规则。
- 文档内容、导航与读者入口归 `../docs/index.md`；源码根与产物目录的相对关系归 `single-app.md` 与命中生态分册。
- 反模式识别与归位步骤归 [anti-patterns-and-migration.md](anti-patterns-and-migration.md)。

## 落地参考（核验日期 2026-12-05）

- pytest 的收集范围以 `testpaths`、`python_files` 为准，用 `--collect-only` 核对实际收集。
- Maven Surefire 默认包含 `*Test`、`Test*`、`*Tests`、`*TestCase`；不匹配时构建成功而测试数为 0。
- Go 不在独立 `tests/` 目录发现测试；Rust 的 `tests/*.rs` 只访问 `pub` API。
- Vite 与 Next.js 的公开前缀在构建期内联进产物，改名或加前缀需重建；以当前框架文档为准。
- MkDocs 的 `site/` 与 Sphinx 的 `_build/` 通常不入库，以项目构建脚本与官方文档为准；Docusaurus 产出在 `build/`；Turborepo 与 Nx 的缓存目录随版本演进，生成前复核当前文档。
