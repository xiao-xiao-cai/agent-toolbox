# Go 与 Rust 生态布局（go 工具链 / Cargo）

读入时机：新建 Go 模块或 Rust crate、选择 Go 项目形态、划分 `internal`、配置 Cargo workspace、决定命令入口与库入口时。

## 适用范围

覆盖 Go 的 package、module、import path 三概念与模块边界，官方六种项目形态，`internal` 的编译器语义，`cmd/` 惯例与 `pkg/` 争议；Rust 的 Cargo package layout 与自动发现、target 命名、库与二进制共存、workspace 共享锁与产物。Go 服务端与 Rust 桌面应用的整体形态归 `single-app.md` 与 `stack-desktop-tauri.md`；通用命名归 `principles-and-naming.md`。

## 规范

### 1. Go 的三个概念与模块边界

**package** 是同一目录下一起编译的源文件集合，一个目录一个包；**module** 是由 `go.mod` 声明、一起发布的相关包集合；**import path** 是模块路径加包在模块内的子目录，如 `example.com/mod/auth` 对应 `auth/`。

模块包含 `go.mod` 所在目录及其所有子目录，直到遇到另一个 `go.mod`。子目录一旦放入 `go.mod` 就成为独立模块，父模块不再包含它；多模块仓库要靠 `go.work` 或分别 `go get` 协调。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 模块边界 | 一个仓库一个 `go.mod`，例外须显式（推荐） | 单模块仓库 | `go.mod` 数量、`go.work` | 「新增子模块前先确认发布单元」 |
| 包边界 | 一个目录一个包，文件同名包声明（必须） | 所有 Go 项目 | 目录内 `package` 行 | 「目录内不混两个 `package`」 |
| 内部实现 | 不对外暴露的包放 `internal/`（推荐） | 库、服务、混合仓库 | 导入路径、对外 API | 「实现进 `internal/`，公开 API 留根或语义目录」 |
| 命令入口 | 混合仓库的命令集中 `cmd/<name>/`（推荐） | 库与命令共存、服务端 | `main.go` 分布、构建脚本 | 「每个命令一个 `cmd/<name>/main.go`」 |
| `pkg/` | 新项目不引入；存量保持现状（可选） | 已有 `pkg/` 的仓库 | 目录与导入路径 | 「不为标准化搬动 `pkg/`」 |

### 2. Go 的官方项目形态

Go 官方《Organizing a Go module》给出七棵树，常归纳为六种形态；服务端是混合形态的落地变体。以下树均为官方结构，占位符化。

**纯库与单命令**：包名取模块名最后一段，所有文件同一包；命令项目用 `package main` 与 `func main`，`main.go` 只是惯例，文件名可任意。

```text
<module>/
├── go.mod
├── <name>.go          # package <name>；命令项目为 main.go + package main
└── <name>_test.go
```

**带支撑包**：官方建议尽量把包放进 `internal/`，外部模块无法 import，可自由重构 API 而不破坏使用者。

```text
<module>/
├── go.mod
├── <name>.go
└── internal/{auth/,hash/}
```

**多包模块**：根包可被 import 为模块路径，子包为 `module/auth`、`module/auth/token`、`module/hash`；`internal/trace` 模块外不可 import。

```text
<module>/
├── go.mod
├── <name>.go
├── auth/{auth.go,token/token.go}
├── hash/hash.go
└── internal/trace/trace.go
```

**多个命令**：每个命令目录声明 `package main`，共享包放顶层 `internal/`，形态为 `{<prog1>,<prog2>}/main.go`；只有命令的仓库不强制 `cmd/`。

**库 + 命令**：官方称把所有命令放进 `cmd/` 是常见惯例；只有命令的仓库不强制，既有可导入包又有可安装命令时很有用。

```text
<module>/
├── go.mod
├── <name>.go  auth/  internal/
└── cmd/{<prog1>,<prog2>}/main.go
```

**服务端变体**：服务通常是自包含二进制，不对外提供包，逻辑全放 `internal/`；仓库还有前端、部署、脚本等非 Go 目录时，所有命令收进 `cmd/` 便于区分。若某些包后来对外有用，拆成独立模块，不留在服务仓库。

```text
<server>/
├── go.mod  internal/{auth/,metrics/,model/}
├── cmd/{api-server/,metrics-analyzer/}
└── ...非 Go 目录（前端、部署、脚本）
```

### 3. `internal` 的编译器语义

导入路径中含 `internal` 的包，只能被以该 `internal` 目录的父目录为根的树内代码导入。这是编译期错误，不是 lint 警告；`internal` 可出现在任意层级，作用域是其父目录，也是 Go 项目里唯一「目录名具有语义」的情况。

```text
<module>/
├── internal/auth/          # 只能被 <module>/ 下代码导入
├── pkg1/internal/helper/   # 只能被 pkg1/ 下代码导入
└── cmd/api/                # 可以导入 <module>/internal/auth
```

`internal` 的作用是隐藏实现而非表达业务分层。把本应公开的库塞进 `internal/`，外部消费者无法复用；把实现留在模块根，则任何重构都可能破坏下游。

### 4. `pkg/` 争议

官方《Organizing a Go module》全文没有出现 `pkg/`。`pkg/` 是社区模板（`golang-standards/project-layout`）的产物，不是官方标准。新库用根包加语义化子包，需要隐藏的进 `internal/`；新服务全进 `internal/` 加 `cmd/`；接手已有 `pkg/` 的项目保持现状，不为「标准化」大改，迁移成本高于收益。

### 5. Rust：Cargo package layout

Cargo 官方 package layout（核验日期 2026-12-05）：`src/lib.rs`、`src/main.rs`、`src/bin/`、`tests/`、`benches/`、`examples/` 与 `build.rs` 都由 Cargo 在 crate 根自动发现。

| 路径 | 职责 | 自动发现 |
|---|---|---|
| `Cargo.toml`、`Cargo.lock` | 包清单与锁文件 | — |
| `src/lib.rs` | 默认库入口 | 是 |
| `src/main.rs` | 默认可执行入口 | 是 |
| `src/bin/{*.rs,<name>/main.rs}` | 其他可执行；目录名即 target 名 | 是 |
| `tests/*.rs` | 集成测试，只能调公共 API | 是 |
| `benches/*.rs`、`examples/*.rs` | 基准测试与示例 | 是 |
| `build.rs` | 构建脚本 | 是 |

命名是官方明确的：bin、example、bench、test 的 target 名用 kebab-case，其中的模块名用 snake_case。`tests/` 的集成测试是独立 crate，只能访问 `pub` API；单元测试内联在源码的 `#[cfg(test)]` 模块里，可测私有函数。

### 6. 库与二进制共存

逻辑写在 `src/lib.rs`（`pub` API），`src/main.rs` 只写 `fn main() { <crate>::run() }`。这是官方推荐的组合：`tests/` 的集成测试能 `use <crate>::...`，CLI 只是薄壳；把逻辑写进 `main.rs` 会让集成测试无法复用，库与命令耦合。

### 7. Rust workspace

Cargo workspace 让多个包共享一个 `Cargo.lock` 与一个 `target/`（结构示意，推导）：

```text
<workspace>/
├── Cargo.toml          # [workspace] members = ["crates/*"]
├── Cargo.lock  target/ # 唯一锁文件与唯一产物目录
└── crates/{core/,cli/,api/}  # 各自 Cargo.toml + src/{lib,main}.rs
```

```toml
[workspace]
resolver = "3"
members = ["crates/core", "crates/cli", "crates/api"]
```

根可以是虚拟清单，只有 `[workspace]` 没有 `[package]`；`[workspace.dependencies]` 统一版本，成员用 `workspace = true` 引用；`target/` 与 `Cargo.lock` 只在根出现，成员内不重复；成员之间用 `path` 依赖，发布时 Cargo 处理版本。Rust 2024 edition 默认 resolver 3，混用 edition 的 workspace 要显式设置 `resolver`，否则 Cargo 警告或报错。

### 8. Go 与 Rust 结构对照

| 维度 | Go | Rust |
|---|---|---|
| 构建清单 | `go.mod`（加 `go.sum`） | `Cargo.toml`（加 `Cargo.lock`） |
| 包与模块边界 | 目录即包，`go.mod` 即模块 | 文件与目录即模块，crate 是编译单元 |
| 隐藏实现 | `internal/`，编译器强制 | `pub(crate)` 与私有 `mod`，编译器强制 |
| 公共 API | 包的导出标识符 | `src/lib.rs` 的 `pub use` |
| 可执行入口 | `cmd/<name>/main.go` 或根 `main.go` | `src/main.rs`、`src/bin/*.rs` |
| 测试位置 | 同目录 `*_test.go` | 单元测试内联，集成测试 `tests/` |
| 多包仓库 | 多模块加 `go.work`，或单模块多目录 | workspace 共享锁与产物 |
| 产物目录 | 无默认，`go build -o` 指定 | `target/` |

## 项目化示例

- **S 单人 Go CLI**：根 `go.mod`、`main.go`、`*_test.go`，辅助包放 `internal/`；只有命令时不强建 `cmd/`。规则 4–6 条，重点在一目录一包、`internal` 隐藏实现、测试同目录。
- **M Go 服务端**：`cmd/api-server/main.go`、`internal/{auth,metrics,model}/`，非 Go 目录（前端、部署、脚本）与 Go 目录分离；每个包同目录 `_test.go`。规则 6–8 条，重点在命令集中、逻辑不暴露、测试发现路径。
- **L Rust workspace**：根虚拟清单、`crates/core` 库、`crates/cli` 二进制、`crates/api` 库；单一 `Cargo.lock` 与 `target/`，公共依赖走 `[workspace.dependencies]`。规则 8–12 条，重点在 `lib.rs` 承载逻辑、`tests/` 只测公共 API、成员不各自加锁。

## 核对

```bash
go list ./...
go vet ./...
go test ./...
cargo metadata --no-deps
cargo test --workspace
cargo run --example <name>
```

`go list ./...` 能暴露包声明冲突与意外的子模块；`cargo metadata` 核对 workspace 成员与 target 自动发现结果；`tests/` 改动后用 `cargo test --workspace` 确认集成测试仍只依赖公共 API。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| Go 一个目录放两个 `package` | 编译错误 | 拆目录或统一包声明 |
| 把内部实现放模块根 | 外部可 import，无法重构 | 移入 `internal/` |
| 子目录误加 `go.mod` | 变成独立模块，父模块找不到包 | 删除或改用 `go.work` 显式管理 |
| Go 测试放 `tests/` | `go test ./...` 不发现 | 与源码同目录，后缀 `_test.go` |
| 误以为 `pkg/` 是官方标准 | 引入无意义层级，与 `internal` 冲突 | 新项目不用，存量不动 |
| Rust 逻辑写在 `main.rs` | 集成测试无法复用，库与命令耦合 | 逻辑进 `lib.rs`，`main.rs` 只调用 |
| 把 `tests/` 当单元测试 | 只能访问 `pub` API，测不到私有函数 | 单元测试内联 `#[cfg(test)]` |
| workspace 成员各自有 `Cargo.lock` | 版本不一致 | 只在根保留一份 |
| 把 `target/` 入库 | 仓库膨胀，平台产物混杂 | 忽略 `target/` |

## 边界与指针

- Go 服务端、Rust 桌面应用的整体形态与入口选择归 `single-app.md`；Tauri 的 `src-tauri/` 细节归 `stack-desktop-tauri.md`。
- 包名、crate 名、文件名与 target 名的通用规则归 `principles-and-naming.md`；本页只写 kebab-case 与 snake_case 的生态分工。
- 测试目录、fixtures 与产物的跨语言规则归 `cross-cutting-assets.md`；本页只写同目录 `_test.go` 与 `tests/` 的发现差异。
- 多 crate 或多模块的发布、版本与仓库边界归 `monorepo.md`。

## 落地参考（核验日期 2026-12-05）

- Go《Organizing a Go module》：七种官方树、`internal` 建议、`cmd/` 惯例与服务端理由。https://go.dev/doc/modules/layout
- Go 命令文档《Internal Directories》：`internal` 的导入约束与编译期错误。https://pkg.go.dev/cmd/go#hdr-Internal_Directories
- Cargo《Package Layout》：自动发现路径、target 命名、库与二进制共存。https://doc.rust-lang.org/cargo/guide/project-layout.html
- Cargo《Workspaces》：虚拟清单、成员、共享锁与产物、`[workspace.dependencies]`、resolver。https://doc.rust-lang.org/cargo/reference/workspaces.html
- 版本变化：Rust 2024 edition 默认 resolver 3，旧 edition 混用时需显式 `resolver`；Go 1.18 起 `go.work` 用于多模块本地协调，生成前按工具链版本复核。
