# 库、SDK 与 CLI 项目结构

读入时机：判定库、SDK 或 CLI 形态，定源码根与公共入口，配置发布白名单，拆分库与命令行，写发布前核对时。

## 适用范围

覆盖对外被消费的项目：库、SDK、CLI 及其组合的目录与发布内容边界、CLI 分层与输出契约、版本与产物、库的测试矩阵。应用与框架目录归 `single-app.md`；完整官方树归 `stack-python.md`、`stack-js-ts.md`、`stack-go-rust.md`；通用测试与产物位置归 `cross-cutting-assets.md`；版本语义、tag 与 CHANGELOG 细节归 Git `release-and-tags.md`；发布证明归 Git `supply-chain.md`；依赖声明与流水线归 `../operations/index.md`。

## 规范

### 1. 三种子类型

| 子类型 | 消费方式 | 结构重点 | 典型产物 |
|---|---|---|---|
| Library | `import`、`require`、`use` | 公共 API 入口、类型声明、最小依赖 | wheel、npm tarball、crate |
| SDK | 多语言绑定或多包组合，封装外部服务 | core 与绑定分层、版本对齐 | 多个包同步发布 |
| CLI | 安装后执行命令 | 薄入口、命令层、用例层、输出层 | 单二进制、`bin` 脚本 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 形态判定 | 按消费方式定，不按仓库名或宣传语定（必须） | 所有对外项目 | 包清单的 `main`、`exports`、`bin`、安装文档、registry 记录 | 「`<project>` 是对外库，公共入口只有 `<path>`」 |
| 库 + CLI 同项目 | 库为主体、CLI 为薄壳，业务逻辑不写在入口（必须） | 同时提供库与命令 | 入口文件的 import 关系与长度、`cmd/` 或 `cli` 目录 | 「`<cli>` 只解析参数并调用库用例」 |
| SDK 多包 | 先定版本对齐与发布单元，再定目录（推荐） | 跨语言或多包 | workspace 清单、各绑定目录、发布记录 | 「`<core>` 与 `<binding>` 按同一版本发布」 |

判断库与 CLI 谁为主体，看库能否脱离 CLI 独立使用：能独立使用，逻辑应留在库；不能，通常说明逻辑写进了入口，先重构再谈目录。ruff、prettier 一类工具都是这种关系：库是主体，命令是薄壳。插件与扩展包以宿主约定为准，套用本册通用树前先核对宿主文档。

### 2. 语言无关通用树

```text
<package>/
├── README.md            # 三段式：问题与定位、安装与最小示例、概念与指针
├── LICENSE
├── CHANGELOG.md         # 按版本记录用户可见变化
├── <依赖清单> + <锁文件>
├── src/                 # 源码；Python 用 src/<import_package>/
├── tests/               # 单元与集成测试，位于包外
├── docs/                # 使用指南、API 参考、ADR
├── examples/            # 可运行示例，纳入 CI
├── benchmarks/          # 性能基准（可选）
├── scripts/             # 发布、生成、校验脚本
└── .github/workflows/   # 多平台、多版本测试与发布
```

四个必须有：

| 文件或目录 | 缺失后果 | 档位 | 核对 |
|---|---|---|---|
| `README.md` 三段式 | 读者在首屏判断不了价值与用法，直接离开 | 必须 | 首屏含问题、安装命令、可复制的最小示例 |
| `LICENSE` | 法律上默认保留所有权利，企业无法合规采用 | 必须 | 许可证类型、与依赖许可证兼容 |
| `CHANGELOG.md` | 升级者无法判断破坏性变更 | 必须 | 每个版本有日期与分类条目 |
| `examples/` | 示例与真实 API 漂移，CI 发现不了 | 必须 | 每个示例在 CI 中构建或运行 |

`examples/` 的「必须」以 README 或 docs 引用示例为前提：没有示例入口的内部库可以省略，但不得用文档伪代码代替可运行示例。README 三段式指：第一段说明解决什么问题，不写「用某语言写的某物」；第二段给安装命令与十行内可复制示例；第三段列三到五个核心概念，并链接 `docs/`、`examples/` 与 `CHANGELOG.md`。

### 3. 发布内容边界

源码目录与发布内容是两套集合，事故多发生在后者：测试、fixture、`.env` 或大体积示例数据被打进包，或者反过来漏掉 `py.typed`、`LICENSE`。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 发布白名单 | 用白名单声明发布内容，不用排除法（必须） | 有 registry 发布 | `package.json#files`、包发现配置、`Cargo.toml` | 「发布内容由 <字段> 白名单决定」 |
| 归档核对 | 发布前实际列出归档内容并逐项确认（必须） | 所有发布 | `npm pack --dry-run`、`cargo package --list`、产物解包 | 「发布 PR 附归档清单核对结果」 |
| npm `exports` | 条件导出与子路径白名单；未列出的子路径不可 import（推荐） | npm 包 | `package.json#exports` | 「公共入口只从 `exports` 暴露」 |
| npm `files` | 与 `exports` 同时配置：前者管归档，后者管解析（必须） | npm 包 | 两个字段、`npm pack` 输出 | 「`files` 与 `exports` 一起审」 |
| Python 类型 | 包内放 `py.typed`，公开符号写进 `__all__`（推荐） | 带类型注解的 Python 包 | 包目录、`__init__.py` | 「消费者可获得类型提示，公开符号显式声明」 |
| Cargo targets | 逻辑放 `src/lib.rs`，命令放 `src/main.rs` 或 `src/bin/`（必须） | Rust 库 + 命令 | 文件清单、`Cargo.toml` 的 target 声明 | 「集成测试只测库，命令薄壳另测」 |
| Go 内部实现 | 不承诺给外部的实现放 `internal/`（必须） | Go 库或命令 | 目录、import 路径 | 「`internal/` 外的包才是公共 API」 |

产物策略二选一，写进 README 或贡献指南，不在同一仓库混用：

| 策略 | 做法 | 优点 | 缺点 | 适用 |
|---|---|---|---|---|
| 发布编译产物 | 只发 `dist/`，白名单只列产物 | 消费者无需构建链 | 需 sourcemap 才能调试 | TypeScript 库、前端包 |
| 源码直发 | 发 `src/` 与类型声明，由消费者编译 | 调试体验好、归档小 | 要求消费者工具链兼容，内部文件易暴露 | 内部包、同构工具链 |

### 4. 生态最小骨架

只保留判定目录与入口所需的骨架；完整官方树、框架布局与配置项归 `stack-python.md`、`stack-js-ts.md`、`stack-go-rust.md`，本册不重复画全树。

```text
Python（PyPA）                          TypeScript / npm
<project>/                              <package>/
├── pyproject.toml                      ├── package.json      # exports、files、bin
├── src/<import_package>/               ├── src/index.ts
│   ├── __init__.py + py.typed          ├── src/internal/
│   └── core.py                         ├── tests/
└── tests/                              └── dist/             # 构建产物

Cargo                                   Go
<crate>/                                <module>/
├── Cargo.toml                          ├── go.mod
├── src/lib.rs                          ├── <package>.go      # 纯库：包文件在模块根
├── src/main.rs                         ├── internal/
├── src/bin/<name>.rs                   └── cmd/<name>/main.go
└── tests/
```

npm `exports` 的典型写法：

```json
{
  "type": "module",
  "exports": {
    ".": { "types": "./dist/index.d.ts", "import": "./dist/index.js", "require": "./dist/index.cjs" },
    "./styles.css": "./dist/styles.css"
  },
  "files": ["dist"],
  "bin": { "acme": "./dist/cli.js" }
}
```

命名与入口规则：Python 分发包 `<my-package>` 对应导入包 `<my_package>`（连字符转下划线）；npm 包名即导入名；Rust target 用 `kebab-case`、模块用 `snake_case`；Go 包名用全小写单词。Go 的 `pkg/` 是社区模板而非官方约定，`cmd/` 是惯例而非编译器强制，库 + 命令的仓库仍应保留 `cmd/` 以区分入口。

### 5. CLI 结构

CLI 的失败点多在参数、退出码、输出流与配置位置，不在业务代码。

| 层 | 职责 | 允许依赖 | 禁止 |
|---|---|---|---|
| 入口 | 解析参数、读取环境、调用用例、映射退出码 | 命令层、用例层 | 业务规则、直接拼接输出 |
| 命令 | 每个子命令的参数、校验与帮助 | 用例层 | 复制业务逻辑 |
| 用例 | 可被库与 CLI 复用的业务动作 | 领域与基础设施 | 写 stdout、调用进程退出 |
| 输出 | 人类可读格式、JSON、颜色与进度 | 用例结果 | 决定业务分支 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 输出流 | stdout 只放数据，stderr 放日志、进度与诊断（必须） | 所有 CLI | 命令实现、管道测试 | 「`<cmd> > out.json` 只得到数据」 |
| 退出码 | 0 成功、1 一般失败、2 用法错误，扩展码写进 `--help`（推荐） | 被脚本或 CI 调用 | 入口映射、命令文档 | 「退出码语义与帮助一致」 |
| 机器输出 | 提供 `--json` 或 `--format <fmt>`，与人类输出同源（推荐） | 会被脚本消费 | 参数定义、输出层 | 「两种输出来自同一结果对象」 |
| 配置目录 | 按平台用户配置目录存放，不写 CWD 或仓库（必须） | 有持久配置 | 配置读取入口、文档 | 「路径按平台解析，可由 `--config` 覆盖」 |
| 帮助 | `--help` 由参数定义生成，与解析同源（推荐） | 有子命令 | 参数库、快照测试 | 「帮助文案不手写第二份」 |
| 非交互 | 非 TTY 时关闭颜色与交互提示（推荐） | 支持管道与 CI | 输出层、CI 用法 | 「非 TTY 与 `NO_COLOR` 自动降级」 |

三种分发形态按运行时依赖取舍，不是先进程度的比较：

| 形态 | 产物 | 分发渠道 | 适用 |
|---|---|---|---|
| 单二进制 | 可执行文件 | Releases、校验和、包管理器 | Go、Rust；无运行时依赖 |
| wheel + entry point | wheel，命令由 `[project.scripts]` 生成 | PyPI；需要单文件时用打包器 | 已有 Python 生态 |
| `bin` 脚本 | `dist/` 与 `bin` 映射 | npm、`npx` | 前端工具链、一次性执行 |

同时维护两种分发时，版本号、`--version` 与关键行为必须一致；差异写进发布说明，不让用户按渠道得到不同结果。

### 6. 版本、发布与产物

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 版本语义 | SemVer 2.0.0；0.x 视为 API 未稳定并在 README 写明（必须） | 对外发布 | 版本文件、README、tag 记录 | 「0.x 不承诺兼容，1.0 起按 SemVer」 |
| 版本来源 | 版本号由发布工具或发布 PR 单点写入（必须） | 多处声明版本 | 清单文件、发布脚本 | 「版本只在 <发布入口> 修改」 |
| CHANGELOG | 六类：Added、Changed、Deprecated、Removed、Fixed、Security（推荐） | 有发布 | `CHANGELOG.md` | 「发布前归档 Unreleased」 |
| 触发方式 | 打 tag（`v<major>.<minor>.<patch>`）触发 CI 构建与发布（推荐） | 有 CI 发布 | workflow、tag 记录 | 「tag 指向已验证提交」 |
| 产物证明 | 生成校验和；按生态能力加签名或 SLSA provenance（推荐） | 分发二进制或包 | 发布资产、registry 证明 | 「发布资产附校验和，验证方式写入安装文档」 |
| 弃用周期 | 先在次版本警告，再在下一个主版本移除（推荐） | 有公共 API | 弃用注解、CHANGELOG | 「弃用项写明替代与移除版本」 |
| 发布前核对 | 归档清单、版本文件、tag、CHANGELOG 四项一致（必须） | 所有发布 | 发布 PR、CI 产物 | 「四项不一致不发」 |

弃用周期长度没有统一标准，常见为一个次版本或六个月（经验值（非标准））；影响面大的 API 取更长周期并写进支持矩阵。版本号、tag 规则与 CHANGELOG 格式的细节归 Git `release-and-tags.md`，签名、provenance 与发布权限归 Git `supply-chain.md`，本册只留发布内容与产物侧的结构判断。

### 7. 库的测试矩阵

| 层次 | 位置 | 测什么 | 工具示例 | 档位 |
|---|---|---|---|---|
| 单元 | 源码同包或同目录 | 纯函数、边界、错误分支 | pytest、`go test`、`cargo test`、vitest | 必须 |
| 集成 | `tests/integration/` | 真实 IO、序列化、文件系统 | pytest + `tmp_path`、`cargo test --test` | 推荐 |
| 契约与兼容 | `tests/compat/` | 最低支持版本、多运行时、旧客户端 | tox、nox、Node 版本矩阵、`cargo hack` | 推荐 |
| 示例 | `examples/` | 每个示例可构建或运行 | CI 中 `cargo run --example`、`go run ./examples/...` | 必须 |
| CLI E2E | `tests/e2e/` | 真实进程、退出码、stdout 与 stderr | bats、trycmd、snapbox | 推荐 |

库的测试重点在消费者视角：测已安装的包而不是工作区副本，契约测试覆盖声明支持的最低版本。示例一行的「必须」以 README 或 docs 引用示例为前提。通用测试目录、fixture 组织与产物位置归 `cross-cutting-assets.md`，运行命令、覆盖率与断言分层归 `../testing/index.md`。

## 项目化示例

**S 单人 Python 小库**：`pyproject.toml`、`src/tiny_pkg/{__init__.py,py.typed,core.py}`、根 `tests/test_core.py`、`examples/basic.py`、`README.md`、`LICENSE`、`CHANGELOG.md`；规则 4–6 条：`src/` 布局、`py.typed` 与 `__all__`、测试在包外、示例进 CI、发布前构建并解包核对；不做兼容矩阵与 provenance。

**M TypeScript 库 + CLI**：`package.json`（`exports`、`files`、`bin`）、`src/{index.ts,cli.ts,internal/}`、`tests/{unit,compat,e2e}/`、`examples/`、`docs/`；规则 7–9 条：`exports` 与 `files` 白名单、ESM 与 CJS 双入口、输出流分离与 0/1/2 退出码、`--json`、示例与 E2E 进 CI、tag 触发发布、归档清单核对；`internal/` 不经 `exports` 暴露。

**L 基金会托管的 SDK 与多语言绑定**：`packages/core/`、`packages/python/`、`packages/js/` 与 `cmd/sdkctl/` 分离，`examples/`、`docs/` 与 `.github/workflows/` 在根；规则 10–12 条：core 与绑定同版本发布、每包独立的公共入口与内部边界（`exports`、`__all__`、`internal`）、公共 API 走弃用周期、兼容矩阵按最低支持版本、发布资产附校验和与 provenance、每个发布单元一段 CHANGELOG。多包与版本策略归 `monorepo.md` 与 Git `release-and-tags.md`。

## 核对

```bash
npm pack --dry-run
npm pkg get files exports main types bin
python -m build && unzip -l dist/*.whl
cargo package --list
go list ./...
go build ./cmd/...
git ls-files
```

- 归档清单逐项对照：该进的进了，不该进的没进，类型标记与许可证没漏
- `examples/` 在 CI 中真实构建或运行，不是只存在于目录里
- `--help` 与参数定义一致，`--json` 输出可被管道单独消费
- 版本文件、tag、CHANGELOG 与归档内容四者一致

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| Python 用 flat 布局发布 | 消费者可能导入到工作区副本，打包漏文件 | 改 `src/<import_package>/` |
| `tests/` 放在包内 | 测试进入 wheel，安装后 `import tests` 冲突 | 测试放根 `tests/`，包发现排除测试目录 |
| npm 未配 `files` | `src/`、测试、CI 配置全部进 tarball | 白名单加 `npm pack --dry-run` |
| npm 未配 `exports` | 深路径 import 内部实现，重构即破坏 | `exports` 子路径白名单 |
| Go 内部实现放模块根 | 外部可 import，无法重构 | 移入 `internal/` |
| Rust 逻辑写在 `main.rs` | 集成测试无法复用，CLI 与库分叉 | 逻辑进 `lib.rs`，`main.rs` 只调用 |
| CLI 往 stdout 打日志 | 管道与 `> out.json` 被污染 | 日志与进度走 stderr |
| 无 `CHANGELOG` 或只贴 commit 列表 | 使用方无法判断破坏性变更 | 按六类写用户可见变化 |
| 示例不在 CI 跑 | 文档与 API 漂移 | CI 构建或运行全部示例 |
| 发布前不看归档内容 | 漏 `py.typed`、`LICENSE`，或带进 `.env` | 发布前列出归档并逐项确认 |

## 边界与指针

- 版本语义、tag 规则、CHANGELOG 与发布流程归 Git `release-and-tags.md`。
- 校验和、签名、provenance、Actions 固定与发布权限归 Git `supply-chain.md`。
- 依赖声明与锁文件、构建缓存、发布环境与流水线步骤归 `../operations/index.md`。
- 完整官方树、框架布局与生态配置归 `stack-python.md`、`stack-js-ts.md`、`stack-go-rust.md`。
- 通用测试目录、fixture 与产物目录归 `cross-cutting-assets.md`；测试范围与运行命令归 `../testing/index.md`；根目录与协作文件归 `root-and-metadata.md`。
- 单应用入口与框架目录归 `single-app.md`；多包发布单元与 workspace 归 `monorepo.md`。

## 落地参考（核验日期 2026-12-05）

- PyPA Packaging Python Projects：`src/` 布局、`pyproject.toml` 与包外 `tests/`；PEP 561 的 `py.typed`；PEP 621 的元数据。
- npm：`exports` 定义后未列出的子路径不可解析；`files` 为发布白名单；`npm pack --dry-run` 列出实际归档内容。
- Cargo：`src/lib.rs`、`src/main.rs`、`src/bin/`、`tests/`、`benches/`、`examples/` 为官方布局；`cargo package --list` 列出打包文件。
- Go：`internal/` 由编译器限制导入范围；`cmd/` 是惯例而非强制；官方布局页未定义 `pkg/`。
- SemVer 2.0.0 与 Keep a Changelog 1.1.0 的六类条目为公开规范。
- 校验和、签名与 provenance 的可用性依 registry 和平台而异，生成前按 `supply-chain.md` 与平台文档复核。
