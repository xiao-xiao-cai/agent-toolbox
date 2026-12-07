# Rust

读入时机：核对 edition 与 MSRV、Cargo workspace、rustfmt 的缩进与行宽、`use` 分组、crate 可见性与公共 API、文档小节、函数与类型设计、`Result` 错误分类、异步运行时与取消、feature 组合或测试入口时；评审 `unwrap`、跨 `await` 持锁与阻塞调用时。

> 来源基线：Rust Style Guide（L2，默认风格）、Rust API Guidelines（L2，建议）；rustfmt、Clippy（工具默认）。未直验：rustfmt/Clippy 默认行为。

## 适用范围

覆盖 Rust edition 与最低支持版本、rustfmt/Clippy/cargo-deny、格式与排版、函数与类型设计、注释与文档、导入与文件组织、crate 与 workspace 可见性、命名与公共 API、`Option`/`Result` 与 serde、错误枚举与 `?`、tokio 异步与取消、RAII 资源释放、Cargo 依赖与 feature、`tracing`、测试、axum/actix-web/sqlx 常见陷阱。Cargo 目录树与 workspace 布局归 [stack-go-rust.md](../../structure/stack-go-rust.md)；分层职责归 [principles-and-layers.md](../../backend/principles-and-layers.md)；错误语义归 [errors-and-observability.md](../../backend/errors-and-observability.md)；测试分层归 [testing/index.md](../../testing/index.md)；依赖治理归 [operations/index.md](../../operations/index.md)；命名总则归 [code-style/index.md](../index.md)。语言索引见 [index.md](index.md)。

## 规范

### 1. 版本与工具链

基线取 Rust 2024 edition，最低支持版本写进 `rust-version`，工具链用 `rust-toolchain.toml` 固定频道与组件。Rust 2024 edition 随 1.85.0 发布，默认 resolver 3；成员 edition 不一致的 workspace 要显式声明 resolver，避免依赖解析行为漂移。MSRV 是承诺，不是构建机实际安装的版本：CI 至少有一个任务用 `rust-version` 构建，另一个任务用 stable 频道跑 lint。

| 项 | 基线 | 落点 |
|---|---|---|
| edition | 2024（核验日期 2026-12-06） | 各 crate 的 `Cargo.toml` |
| MSRV | `rust-version` 声明并与 CI 一致 | `Cargo.toml`、CI 矩阵 |
| 工具链 | `rust-toolchain.toml` 固定 stable 与组件，`rustc` 承担类型检查 | 仓库根 |
| 格式化 | rustfmt | `rustfmt.toml`、`cargo fmt --check` |
| 静态检查 | Clippy，覆盖全部 target 与 feature | `cargo clippy --all-targets --all-features -- -D warnings` |
| 供应链 | cargo-deny 或 cargo-audit | `deny.toml` 或 `.cargo/audit.toml`、CI |
| 测试 | `cargo test`，可选 nextest | `#[test]`、`#[tokio::test]` |

CI 入口按「格式 → Clippy → 测试 → 依赖检查」排序；Clippy 用 `--all-targets --all-features`，否则测试代码与可选 feature 分支会漏检。仓库可在 `[workspace.lints]` 统一 lint 级别，成员用 `workspace = true` 继承，避免各 crate 的警告策略不一致。

### 2. 格式与排版

| 维度 | 默认风格 | 工具与说明 |
|---|---|---|
| 缩进 | 每级 4 个空格，禁止 Tab | Rust Style Guide（L2） |
| 行宽 | 最大 100 列 | Rust Style Guide（L2） |
| 换行 | 块缩进，不用视觉缩进；多行列表保留尾随逗号 | rustfmt 默认 |
| 花括号 | 左花括号与声明同行 | rustfmt 默认 |
| 空行 | 项之间一个空行，模块内按语义分段 | 社区惯例 |
| 编码与行尾 | UTF-8、无 BOM、LF、末尾一个换行、无尾随空白 | 编辑器与 `.editorconfig` |
| 文件命名 | `snake_case.rs`，模块名与文件名一致 | Cargo 与模块机制 |
| 测试位置 | 单元测试同文件 `mod tests`；集成测试放 `tests/` | Cargo 约定 |
| 工具 | `cargo fmt --check` 与 Clippy 全 target、全 feature | rustfmt、Clippy（未直验） |

- Rust Style Guide 定义默认风格，不禁止项目定制；定制写入 `rustfmt.toml` 并提交，只改必要项（`edition`、`max_width`），不手工对齐，也不靠编辑器补空格。
- API Guidelines 管公共 API 设计，是建议而非强制，不构成排版规则；格式冲突以 rustfmt 输出为准。
- 空行、尾随逗号与换行由 rustfmt 决定，评审不逐行纠正；超宽行优先拆调用或提取变量，不靠 `#[rustfmt::skip]` 跳过格式检查。
- 通用格式基线与跨语言取舍归 [formatting-and-layout.md](../formatting-and-layout.md)；rustfmt 与 Clippy 的配置细节未直验，按锁定工具链复核。

### 3. 项目与模块

- crate 是编译与发布单元，模块树用 `mod` 声明；默认私有，`pub` 才对外，`pub(crate)`、`pub(super)`、`pub(in path)` 逐级收窄。
- `pub use` 是公共面的门面：内部模块可以 `pub`，但只有被 `lib.rs` 重导出的路径才算稳定 API；`#[doc(hidden)]` 只影响文档，不构成访问控制。
- feature 必须可叠加，默认集合最小；可选依赖用 `optional = true` 与 `#[cfg(feature = "...")]` 控制。互斥的后端选择不要塞进 feature 组合，改用独立 crate 或运行时配置。

workspace 成员、共享锁文件与 `lib.rs`/`main.rs` 入口布局归 [stack-go-rust.md](../../structure/stack-go-rust.md)，本册只写模块可见性与 feature 组合。

### 4. 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 类型、trait、枚举变体 | UpperCamelCase | `OrderService`、`PaymentStatus::Captured` |
| 函数、方法、模块、字段、变量 | snake_case | `place_order`、`order_id` |
| 常量与静态 | SCREAMING_SNAKE_CASE | `MAX_PAGE_SIZE` |
| 生命周期 | 短小写 | `'a`、`'ctx` |
| 泛型参数 | 单字母或 `T` 加语义 | `T`、`TError` |
| 转换方法 | `as_*` 借用、`to_*` 复制或分配、`into_*` 消费 | `as_str`、`to_vec`、`into_inner` |
| 错误类型 | `Error` 后缀 | `LoadError`、`OrderError` |

getter 不加 `get_` 前缀，直接以字段语义命名；构造函数用 `new`，需要参数校验时用 `try_new` 返回 `Result`。`Manager`、`Helper`、`Util` 不构成职责说明，按领域命名。公共项写文档，错误返回标 `# Errors`，可能 panic 标 `# Panics`，`unsafe` 标 `# Safety`。

`pub` 即 semver 契约：改签名、收紧泛型约束、增加枚举变体都可能破坏调用方。需要预留扩展点的公共枚举与结构体加 `#[non_exhaustive]`；trait 需要封闭时用 sealed trait 模式。可见性由编译器执行，但 `pub` 不是安全边界，敏感逻辑仍需运行时授权。

### 5. 函数与类型设计

| 决策点 | 硬规则 | 依据 |
|---|---|---|
| 参数 | 借用优先：`&str` 而非 `&String`，`&[T]` 而非 `&Vec<T>`；需要转换时用 `impl AsRef<Path>`、`impl Into<String>` | API Guidelines（L2，建议）、Clippy |
| 不变量 | 用 newtype、枚举与 `Option` 表达，不用布尔参数与字符串状态机 | API Guidelines（建议） |
| 字段 | 公共结构体字段默认私有，通过方法暴露行为 | API Guidelines（建议） |
| 公共 trait | 公共类型实现 `Debug`，按需实现 `Clone`、`PartialEq`、`Default` | API Guidelines（建议） |
| 返回 | 可失败返回 `Result` 并用 `?` 传播，缺失返回 `Option`，迭代器返回 `impl Iterator<Item = T>` | API Guidelines（建议） |
| 不可变 | 绑定默认不可变，`&mut` 只在实际改写处；共享可变先重构所有权 | 语言机制、工程约定 |
| 失败 | 库代码不用 `unwrap`/`expect` 处理可恢复失败，`panic!` 只标编程缺陷 | API Guidelines、Clippy（未直验） |

- 参数超过 4 至 5 个时改配置结构体或构建器（经验值，非标准）；函数超过约 40 至 60 行按职责拆分，Rust 无官方规模上限。
- `#[must_use]` 标注结果不应忽略的函数与类型；`unsafe` 函数写 `# Safety` 文档小节，`unsafe` 块写 `// SAFETY:` 说明前置条件。
- 共享可变不是默认选择：优先所有权与不可变借用，`Rc<RefCell<T>>` 只在确有共享需求时使用，并写清借用失败与循环引用风险。
- 类型与空值：Rust 无 `null`，缺失用 `Option<T>`；公共枚举与结构体加 `#[non_exhaustive]` 保留扩展，序列化形状见下节；通用判断归 [types-and-design.md](../types-and-design.md)。

### 6. 类型、空值与序列化

`Option<T>` 表示缺失，`Result<T, E>` 表示失败，不用哨兵值或空集合冒充。领域标识用 newtype 包裹原始类型，状态用枚举表达，避免布尔参数与字符串状态机；`#[non_exhaustive]` 让公共枚举可扩展而不破坏匹配方。

- `Option` 与空集合语义不同：`None` 是「没有值」，`Some(vec![])` 是「有值但为空」，接口文档要写清；不要用 `Option<Option<T>>` 表达两种缺失。
- 外部输入先反序列化到 DTO，再转换为领域类型；`TryFrom` 承担校验，失败返回可判定的错误，不用 `unwrap`。
- serde 属性按契约显式声明：`rename_all` 固定命名风格，输入 DTO 用 `deny_unknown_fields` 拒绝未知字段，可选字段用 `skip_serializing_if` 与 `default` 对齐缺省语义；`Option<T>` 默认序列化为 `null`，与「字段缺失」不同，契约要求省略时显式跳过。
- `serde_json::Value` 只留在最外层适配；领域与 DTO 用具体类型。枚举用内部标签或相邻标签统一表示，避免同一契约出现多种形状。
- JSON 数字精度有限：超过 2^53 的 `u64`/`i64` 标识传给 JavaScript 消费端会丢精度，按契约改用字符串；时间用 RFC 3339 字符串，借助 `chrono` 或 `time` 的 serde 支持统一格式。
- `deny_unknown_fields` 不能与 `flatten` 组合使用，serde 会忽略该限制；需要严格校验时拆开结构，不依赖组合属性。
- 契约字段命名归 [principles-and-layers.md](../../backend/principles-and-layers.md) 的契约字段一节，本册只保证序列化不改变已定形状。

### 7. 注释与文档

- 公共项用外层文档注释 `///`，模块级说明用 `//!`，内部实现用 `//`；不用 `/** ... */` 块注释。
- 文档写用途、`# Errors`、`# Panics`、`# Safety` 与 `# Examples`；示例放在代码块中，由 `cargo test` 编译执行，写错会导致 CI 失败。
- 公共 API 应有完整文档，`missing_docs` lint 可强制；文档与实现不一致时以代码为准并修正文档。
- 废弃用 `#[deprecated(note = "替代方案")]` 标注，由编译器提示调用方；待办标记写负责人与原因，不留无归属条目。
- 注释解释为什么，尤其在不明显的借用、性能取舍与 `unsafe` 前置条件处；不复述签名，不保留注释掉的代码。
- 通用注释、废弃与待办规则归 [comments-and-markers.md](../comments-and-markers.md)；`missing_docs` 与 rustdoc 行为按工具链版本复核。

### 8. 导入与文件组织

| 维度 | 规则 | 说明 |
|---|---|---|
| 导入分组 | `std` → 外部 crate → `crate`/`super`/`self`，组间空行 | rustfmt `group_imports` 需显式开启（惯例） |
| 通配符 | 禁止 `use foo::*`，`prelude` 与测试模块例外 | 社区共识 |
| 路径 | crate 内用 `crate::`，父模块用 `super::`，本模块用 `self::` | 2018 起 edition 惯例 |
| 别名 | 只在重名或深层路径时使用，别名要有意义 | 惯例 |
| 循环依赖 | 常规依赖图不得成环；模块级循环用 trait 或拆分模块解耦 | Cargo 与语言机制 |
| 文件命名 | `snake_case.rs`；`foo.rs` 配 `foo/` 目录，或 `foo/mod.rs` 配 `foo/`，同一 crate 统一 | 模块机制、社区惯例 |
| 生成代码 | 放 `OUT_DIR` 或独立模块，标注来源，不手改 | Cargo 构建约定 |

- `lib.rs` 只做模块声明与 `pub use` 门面，不写业务逻辑；`main.rs` 只做装配，逻辑放库。
- 不要求一文件一类型：Rust 按模块聚合，同模块的相关类型可同文件；公共面通过 `pub use` 收敛，不整体重导出内部模块。
- 生成代码由构建脚本产出后引入，评审与 lint 按配置跳过；`build.rs` 的职责写在模块文档。
- 通用导入分组、文件组织与生成代码规则归 [modules-and-files.md](../modules-and-files.md)。

### 9. 错误与异常

库侧用 `thiserror` 定义可匹配的错误枚举，应用侧用 `anyhow` 聚合上下文；`?` 通过 `From` 转换错误，`#[source]` 或 `#[from]` 保留原因链。禁止用 `map_err` 把原始错误替换成字符串，那会丢掉调用方需要的分类。

```rust
#[derive(Debug, thiserror::Error)]
pub enum LoadError {
    #[error("config file missing: {path}")]
    Missing { path: String },
    #[error("config parse failed")]
    Parse(#[source] serde_json::Error),
}
```

- 生产代码禁用 `unwrap()` 与 `expect()`；仅在测试、原型或已证明不可达的分支使用，并在注释里写出不变量。`expect` 的消息描述前提，不写空泛的免责句。
- `panic!` 只表达编程缺陷，不处理可恢复失败；`debug_assert!` 只在调试构建生效，不能替代输入校验；`unreachable!` 要给出为什么不可达。
- 公共错误类型实现 `std::error::Error`，并满足 `Send + Sync + 'static`，否则难以跨线程与 `Box<dyn Error>` 边界；库的公开 API 不暴露 `anyhow::Error`。
- 在 HTTP 边界把错误映射为 problem 响应，内部错误文本、SQL 与路径不对外；取消产生的错误单独映射，不记成业务失败。
- 对外错误码、状态码与原因链归 [errors-and-observability.md](../../backend/errors-and-observability.md)，本册只写错误类型与传播方式。

### 10. 并发、异步与资源

异步运行时以 tokio 为主，`spawn` 的任务必须 `Send + 'static`；`Rc`、`RefCell` 与未加锁的共享可变状态不能跨线程。`Send`/`Sync` 由编译器推导，禁止用 `unsafe impl` 绕过；确有手写 unsafe 时单独写安全论证与测试。

| 陷阱 | 后果 | 修正 |
|---|---|---|
| 在 async 任务里做阻塞 IO 或 CPU 计算 | 阻塞工作线程，运行时吞吐下降 | `spawn_blocking`、`rayon` 或独立服务 |
| 跨 `.await` 持有 `std::sync::MutexGuard` | 任务让出后锁不释放，可能死锁 | 缩小作用域，或改 `tokio::sync::Mutex` |
| 丢弃 `JoinHandle` | 任务转后台，错误与完成状态无人接收 | 保存并 `await`，或显式 `abort()` 后等待 |
| 长任务不可取消 | 关闭与超时无法收敛 | `tokio::select!` 加 `CancellationToken` |
| 阻塞函数放进 `spawn_blocking` 后期待取消 | 已开始的任务无法中断 | 缩短阻塞段，取消只在边界检查 |

- 取消是协作式的：`select!` 选中取消分支后要释放资源、回滚未完成状态；`timeout` 只包住可安全放弃的段。
- 关闭时先停止接收新任务，再通知 `CancellationToken`，等待在途任务到超时，最后关闭连接池；信号处理与探针归 [operations/index.md](../../operations/index.md)。
- 资源用 RAII 释放：文件、锁、连接与临时目录由 `Drop` 收尾；`mem::forget`、`ManuallyDrop` 只在有明确所有权理由时使用。
- `Arc<T>` 共享只读数据，`Arc<Mutex<T>>` 或 channel 共享可变状态；锁顺序写进模块文档，避免交叉加锁。

### 11. 依赖与配置

`Cargo.toml` 声明直接依赖，`Cargo.lock` 记录解析结果；版本用 `^1.4` 兼容范围或 `=1.4.2` 精确版本。依赖治理、私有源、审计与升级节奏归 [dependencies-and-supply-chain.md](../../operations/dependencies-and-supply-chain.md)，本册只写清单字段与版本语法。

配置结构体用 `serde` 反序列化并在启动时校验，缺失或非法即失败；`dotenvy` 只用于本地开发，生产环境变量由部署平台注入。配置与密钥治理归 [operations/index.md](../../operations/index.md)。

### 12. 日志

- 用 `tracing` 的 span 与结构化字段，生产环境接 JSON subscriber；`#[instrument]` 用于入口与关键函数。
- 请求入口建 span，携带请求标识与追踪上下文；跨服务传播 W3C `traceparent`，不把上下文塞进业务结构体。
- 禁止 `println!`、`dbg!` 写运行日志，CLI 的用户输出例外。
- 字段、级别、采样、内容红线与单一记录点归 [errors-and-observability.md](../../backend/errors-and-observability.md)，日志采集与保留归 [operations/index.md](../../operations/index.md)。

### 13. 测试

| 项 | 规则 |
|---|---|
| 单元测试 | 源码内 `#[cfg(test)] mod tests`，可测私有函数 |
| 集成测试 | `tests/*.rs` 是独立 crate，只访问 `pub` API |
| 异步测试 | `#[tokio::test]`；需要多线程时显式 `flavor = "multi_thread"` |
| 属性测试 | `proptest` 覆盖不变量，可选 |
| 门禁 | `cargo test --workspace --all-features`，可选 nextest |

测试不依赖外网与共享可变全局状态；需要数据库时用 Testcontainers 或临时 schema，并在测试结束清理。`cargo test` 同时运行文档测试，公开示例要能编译。测试分层、契约测试、fixture 与 flaky 治理归 [testing/index.md](../../testing/index.md)；后端必须验证的行为归 [backend-verification.md](../../backend/backend-verification.md)。

### 14. 框架陷阱

| 场景 | 陷阱 | 修正 |
|---|---|---|
| axum | 消费 body 的 extractor 放在参数列表前面 | `Json`、`Form` 等放最后，其余 extractor 先解析 |
| axum | handler 的 future 不是 `Send` | 跨 `await` 不持有非 `Send` 类型，必要时缩小作用域 |
| axum | 错误类型未实现 `IntoResponse` | 为应用错误实现响应映射，不把内部错误直接返回 |
| actix-web | 在 handler 里执行阻塞操作 | 用 `web::block` 或独立线程池，不阻塞 worker |
| sqlx | 编译期查询宏缺少数据库或离线缓存 | 配 `DATABASE_URL` 或提交 `.sqlx` 离线数据 |
| tokio | 在异步上下文里 `block_on` 或丢弃运行时 | 从 `main` 进入异步，运行时只建一次 |
| 通用 | 生产路径调用 `unwrap()` 或 `expect()`，可恢复失败变成 panic | 返回 `Result`，在边界统一映射 |

release 构建默认关闭整数溢出检查，`as` 转换会截断；金额、长度与索引计算用受检运算或显式边界检查。panic 在 release 可配 `panic = "abort"`，跨 FFI 的 panic 必须先捕获，避免未定义行为穿过边界。

## 项目化示例

场景（示意）：`order_service.rs` 的 `place_order` 在 async 任务里调用阻塞客户端，并跨 `.await` 持有 `std::sync::MutexGuard`；错误用 `map_err` 转成字符串。

修正形状：
- 阻塞调用移出 async 任务，改用 `spawn_blocking` 或异步客户端；锁作用域收在 `.await` 之前，或换 `tokio::sync::Mutex`。
- 错误用 `thiserror` 枚举保留分类，`?` 经 `From` 转换，HTTP 边界映射为 problem 响应，不回传内部文本。
- `cargo test --workspace --all-features` 覆盖取消与超时路径，`tests/` 只依赖 `pub` API。

可观察结果（示意）：工作线程不被阻塞调用占满，取消后任务及时收敛；调用方按错误类型匹配，响应不泄露内部细节。错误语义见 [errors-and-observability.md](../../backend/errors-and-observability.md)，测试分层见 [testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 生产路径调用 `unwrap()` | 可恢复失败变成进程 panic | 返回 `Result`，边界统一处理 |
| 用 `panic!` 处理用户输入 | 请求级错误升级为进程级故障 | 校验后返回错误枚举 |
| 跨 `.await` 持有标准库锁 | 死锁或长时间阻塞 | 缩小锁作用域或换异步锁 |
| 在 async 中执行阻塞 IO | 工作线程被占满 | `spawn_blocking` 或独立任务池 |
| 在库的公开 API 暴露 `anyhow::Error` | 调用方无法匹配错误 | 定义 `thiserror` 错误枚举 |
| 把内部模块整体 `pub use` | 公共面失控，无法演进 | 只重导出稳定类型与函数 |
| Tab 缩进或超过 100 列 | rustfmt 全文件重排，评审噪声大 | 4 空格缩进，交给 rustfmt |
| `use foo::*` 通配导入 | 命名冲突，依赖来源不可追溯 | 显式列出导入项 |

## 核对清单

- [ ] edition、`rust-version` 与 CI 工具链一致，2024 edition 的 resolver 已确认
- [ ] `cargo fmt --check`、Clippy 全 target 全 feature 在 CI 阻断
- [ ] 生产代码无未说明的 `unwrap()`/`expect()`，panic 只用于编程缺陷
- [ ] 库错误可匹配，应用错误有上下文，原因链未丢失
- [ ] `Send`/`Sync` 未被 `unsafe impl` 绕过，跨 `await` 不持标准库锁
- [ ] 阻塞操作不占用异步工作线程，长任务可取消且句柄被等待
- [ ] 公共面经 `pub use` 收敛，破坏性变更按 semver 处理
- [ ] feature 可叠加、默认最小
- [ ] 单元与集成测试分层正确，`tests/` 只依赖公共 API
- [ ] 源码 4 空格缩进、100 列内，无 Tab、手工对齐与尾随空白
- [ ] `use` 按 `std`、外部 crate、`crate` 分组，无通配导入与未使用导入
- [ ] 公共项有 `///` 文档与 `# Errors`/`# Panics`/`# Safety` 小节，废弃用 `#[deprecated]` 标注

## 边界与指针

- 语言索引与语言对照表归 [index.md](index.md)；跨语言命名、注释与公共接口总则归 [code-style/index.md](../index.md)。
- 通用格式基线归 [formatting-and-layout.md](../formatting-and-layout.md)；命名与可见性总则归 [naming-and-visibility.md](../naming-and-visibility.md)。
- 类型、不可变与空值的通用判断归 [types-and-design.md](../types-and-design.md)；注释、废弃与待办标记归 [comments-and-markers.md](../comments-and-markers.md)。
- 导入分组、文件组织与生成代码归 [modules-and-files.md](../modules-and-files.md)。
- Cargo 目录树、workspace 成员与产物布局归 [stack-go-rust.md](../../structure/stack-go-rust.md)；多 crate 发布与版本边界归 [monorepo.md](../../structure/monorepo.md)。
- 分层职责、调用矩阵与数据形状归 [principles-and-layers.md](../../backend/principles-and-layers.md)；错误分类、日志与追踪归 [errors-and-observability.md](../../backend/errors-and-observability.md)；契约、事务与幂等归 [backend/index.md](../../backend/index.md)。
- 测试分层、覆盖率口径与 flaky 治理归 [testing/index.md](../../testing/index.md)；依赖治理、密钥与发布归 [operations/index.md](../../operations/index.md)。
- 本册不重复目录树、API 契约、事务边界、测试策略与依赖治理，只写语言与框架写法。

## 落地参考（核验日期 2026-12-06）

- Rust《Edition Guide 2024》：edition 迁移、resolver 3 与语言变化。https://doc.rust-lang.org/edition-guide/rust-2024/index.html
- Cargo《Manifest》与《Workspaces》：`rust-version`、workspace 清单与 lint 继承。https://doc.rust-lang.org/cargo/reference/workspaces.html
- Rust API Guidelines：命名、转换方法、`#[must_use]`、文档小节与公共 API 惯例。https://rust-lang.github.io/api-guidelines/
- Clippy《Configuration》与 Cargo `[lints]`：lint 级别与 workspace 继承。https://doc.rust-lang.org/clippy/configuration.html
- Tokio《Shared state》《Select》《spawn_blocking》：异步锁、取消与阻塞任务边界。https://tokio.rs/tokio/tutorial/select
- serde《Attributes》：`rename_all`、`deny_unknown_fields`、`flatten`、`skip_serializing_if` 的组合限制。https://serde.rs/attributes.html
- `thiserror` 与 `anyhow` 文档：库错误枚举、应用上下文与 `#[source]`/`#[from]`。https://docs.rs/thiserror/latest/thiserror/
- `tracing` 文档：span、字段与 subscriber 组合。https://docs.rs/tracing/latest/tracing/
- 未直验与基线说明：rustfmt、Clippy 的默认行为未直验，按 `rust-toolchain.toml` 锁定的工具链复核；参考稿的 `rustfmt.toml` 示例写 2021 edition，本册按 2024 edition 落地。

版本以各 crate 的 `rust-version`、`rust-toolchain.toml` 与 `Cargo.lock` 为准；edition 与工具链行为随 stable 变化，生成前按锁定工具链复核。
