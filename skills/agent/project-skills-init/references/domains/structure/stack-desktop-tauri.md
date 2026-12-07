# 桌面应用布局（Tauri v2）

读入时机：新建 Tauri 应用、调整 `src-tauri/`、把前端产物接入 Rust 构建、配置权限能力、选择纯 Rust 或 monorepo 形态时。

## 适用范围

覆盖 Tauri v2 的双项目结构、`src-tauri/` 各文件职责、`main.rs` 与 `lib.rs` 的分工、`capabilities/` 权限模型、前端产物进入 Rust 构建的配置、三种仓库变体与常见错误。桌面应用的整体形态与入口选择归 `single-app.md`；Cargo 的通用布局与 workspace 归 `stack-go-rust.md`；前端框架自身的目录树归 `stack-js-ts.md`。

## 规范

### 1. 一个仓库，两个项目

Tauri 应用通常由一个 Rust 项目与一个可选的前端项目组成。官方默认布局是前端在仓库根、Rust 在 `src-tauri/`：

```text
<app>/
├── package.json / index.html / src/ / vite.config.ts
└── src-tauri/
    ├── Cargo.toml / Cargo.lock / tauri.conf.json / build.rs
    └── src/{main.rs,lib.rs} / icons/ / capabilities/
```

前端可以是 Vite、Vue、Svelte、React 或 Next.js，条件只有一个：能编译为静态文件。打包后的应用没有 Node 服务端运行时，SSR 框架必须使用静态导出（推导），否则构建出的页面无法离线加载。

### 2. `src-tauri/` 逐项职责

| 路径 | 职责 | 约束 |
|---|---|---|
| `Cargo.toml`、`Cargo.lock` | 标准 Cargo 包清单与锁文件 | `src-tauri/` 就是普通 Cargo 项目 |
| `tauri.conf.json` | 应用标识、窗口、开发地址、打包目标、前端产物目录 | 同时是 Tauri CLI 定位 Rust 项目的标记文件 |
| `build.rs` | 构建脚本，内容为 `tauri_build::build()` | 生成构建期代码，不写业务 |
| `src/main.rs` | 桌面入口，只调用 `app_lib::run()` | 官方建议不修改 |
| `src/lib.rs` | Rust 逻辑与移动端入口 | 命令注册、插件初始化都放这里 |
| `icons/` | 应用图标，`tauri icon` 的默认输出目录 | 在 `bundle.icon` 引用 |
| `capabilities/` | 权限与能力声明，默认读取目录 | 未声明的命令，前端无法调用 |

`tauri.conf.json` 的缺失或放错位置会让 CLI 找不到 Rust 项目；`src-tauri/` 本身不要求额外的 Tauri 专属目录，其余文件按 Cargo 规则组织。

### 3. 逻辑在 `lib.rs`，权限在前端之外

桌面端与移动端共用同一套 Rust 逻辑：移动端构建把应用编译为库，由平台框架加载；桌面端 `main.rs` 只是调用同一个库入口。因此逻辑写在 `lib.rs`，`main.rs` 保持薄壳，只写 `fn main() { app_lib::run(); }`；`app_lib` 对应 `Cargo.toml` 里的 `[lib] name`。把逻辑写进 `main.rs` 会缺移动端入口，桌面与移动行为分叉，集成测试也无法复用。

`capabilities/default.json` 是默认能力文件，只有在此声明的命令与插件权限，前端 `invoke()` 才能调用。Tauri 的默认安全模型是前端不可信：WebView 里的代码可能被注入或篡改，权限必须在 Rust 侧声明，并按最小权限拆分文件，而不是给前端一个全量白名单。

### 4. 前端产物进入 Rust 构建

Tauri 的构建方式类似静态网站托管：前端先构建出静态文件，Rust 构建再把它们打包进二进制。两份配置必须对齐：

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 前端产物目录 | `build.frontendDist` 指向实际构建输出（必须） | 所有带前端的应用 | `tauri.conf.json`、前端 `build.outDir` | 「`frontendDist` 与前端产物目录一致」 |
| 开发地址 | `build.devUrl` 与 dev server 端口一致（推荐） | 使用 `tauri dev` | 端口配置、`devUrl` | 「dev server 固定端口，`devUrl` 同值」 |
| 构建前命令 | 配置 `beforeBuildCommand`（推荐） | CI 或本地打包 | `tauri.conf.json`、CI 脚本 | 「打包前自动执行前端构建」 |
| 开发前命令 | 配置 `beforeDevCommand`（推荐） | 使用 `tauri dev` | `tauri.conf.json` | 「开发前自动启动前端 dev server」 |

Vite 组合的典型树与关键值：

```text
<app>/
├── index.html / public/ / src/
├── vite.config.ts        # server.strictPort = true，clearScreen = false
├── package.json
└── src-tauri/{Cargo.toml,tauri.conf.json,src/}
```

`frontendDist` 相对于 `src-tauri/` 解析，Vite 默认产物是 `dist`，所以写 `../dist`；指向 `src/` 会把未编译源码打包进去，运行即白屏。`devUrl` 常见为 `http://localhost:1420`，端口不固定会让 `tauri dev` 加载错地址。v1 使用 `distDir` 与 `devPath`，v2 改为 `frontendDist` 与 `devUrl`；迁移项目沿用旧字段会静默失效，打包出的应用是空白页。

### 5. 三种合法变体

| 变体 | 结构 | 适用 | 代价与不适用 |
|---|---|---|---|
| 前端 + Rust（默认） | 根为前端，`src-tauri/` 为 Rust | 绝大多数桌面应用 | 双语言、双构建链；纯 CLI 不需要 |
| 纯 Rust | 只保留 `src-tauri/` 作为顶层项目或 workspace 成员 | 无 Web UI，或 UI 由 Rust 侧生成 | 放弃前端生态；复杂界面成本高 |
| monorepo 成员 | `apps/desktop/` 含前端与 `src-tauri/`，共享 `packages/ui/` | 与其他前端、服务共享代码 | workspace 配置与发布复杂度上升 |

官方明确：只做 Rust 时，可以删除其余内容，把 `src-tauri/` 当作顶层项目或 Rust workspace 的成员。多包边界、共享依赖与发布单元归 `monorepo.md`，本页只确认桌面包内仍是「前端 + `src-tauri/`」的双项目结构。

## 项目化示例

- **S 单人单窗口工具**：Vite + Vue 前端在根，`src-tauri/` 放一个 `lib.rs`、两个命令与 SQLite 插件，`capabilities/default.json` 只开必要权限。规则 5–7 条，重点在 `frontendDist`、固定端口、逻辑在 `lib.rs`。
- **M 多窗口桌面应用**：React + TypeScript，多窗口在 `tauri.conf.json` 声明，更新器与文件系统权限拆成多个 capability 文件，CI 配 `beforeBuildCommand`。规则 8–10 条，重点在权限最小化、构建前命令、图标与打包目标。
- **L monorepo 桌面端**：`apps/desktop/` 放前端与 `src-tauri/`，`packages/ui/` 与 `packages/core/` 共享；移动端复用同一 `lib.rs` 入口。规则 10–12 条，重点在 workspace 成员、共享包依赖方向、桌面与移动入口一致。

## 核对

```bash
npx tauri info
npm run tauri build
cargo check --manifest-path src-tauri/Cargo.toml
```

`tauri info` 核对 CLI、Rust 与前端工具链；构建后启动产物确认不是白屏；`cargo check` 单独验证 `[lib] name` 与 `app_lib::run()` 的调用关系。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 逻辑写在 `main.rs` | 移动端入口缺失，桌面与移动分叉 | 逻辑进 `lib.rs`，`main.rs` 只调用 |
| `frontendDist` 指向 `src/` | 打包未编译源码，运行白屏 | 指向 `dist` 等实际产物目录 |
| 权限未在 `capabilities/` 声明 | 前端 `invoke` 运行时被拒 | 按最小权限补声明 |
| dev server 端口不固定 | `devUrl` 与实际端口不一致 | 固定端口并同步配置 |
| 沿用 v1 的 `distDir`、`devPath` | v2 不识别，打包空白 | 改为 `frontendDist`、`devUrl` |
| SSR 框架未静态导出 | 产物依赖服务端，离线打不开 | 改用静态导出或纯 SPA |

## 边界与指针

- 桌面应用的整体形态、入口与单应用通用模板归 `single-app.md`；本页只写 Tauri 的双项目与构建衔接。
- Cargo 的 `src/`、`tests/`、workspace、`target/` 通用规则归 `stack-go-rust.md`。
- 前端框架的 `app/`、`src/`、`public/` 与路由约定归 `stack-js-ts.md`。
- 图标、打包目标与平台签名的发布流程归 `../operations/index.md` 与发布相关分册。

## 落地参考（核验日期 2026-12-05）

- Tauri v2《Project Structure》（页面更新于 2026-11）：双项目树、`src-tauri/` 文件、`main.rs` 与 `lib.rs`、`capabilities/`。https://v2.tauri.app/start/project-structure/
- Tauri v2 配置参考：`build.frontendDist`、`build.devUrl`、`beforeBuildCommand`、`beforeDevCommand`；v1 的 `distDir`/`devPath` 已改名。https://v2.tauri.app/reference/config/
- Tauri v2 权限与 capability：能力文件、命令与插件权限、最小权限。https://v2.tauri.app/security/capabilities/
- 版本变化：Tauri v2 的移动端入口使用 `#[cfg_attr(mobile, tauri::mobile_entry_point)]`；CLI 与配置 schema 随小版本调整，生成前以项目安装版本为准。
