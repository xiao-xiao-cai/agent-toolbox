# Kotlin

读入时机：编写或修改 Kotlin 服务、Android 应用、库或 Gradle 构建，核对格式、命名、空安全、协程、序列化、测试或框架写法时。

## 适用范围

覆盖 Kotlin 版本与 Gradle 工具链、格式与命名、函数与类型设计、空安全与序列化、注释、导入与文件组织、异常与协程、依赖与配置、日志、测试与框架陷阱。目录与 Gradle 模块布局归 `../../structure/index.md`；JVM 后端契约、事务与错误码归 `../../backend/index.md`；Android 界面与设计系统归 `../../frontend/index.md`；测试分层归 `../../testing/index.md`。

> 来源基线：Kotlin Coding Conventions（L2，JetBrains）；ktlint、detekt（L4，工具默认）。未直验：ktlint、detekt、kotlinx.serialization、JUnit5/kotest 的具体版本与默认规则。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| Kotlin 版本 | 按构建锁定，新项目取当前稳定版（推荐） | 所有项目 | `build.gradle.kts`、版本目录 | 「Kotlin 版本锁定为 <版本>」 |
| JDK 目标 | 与运行时分离开声明，至少覆盖部署 JDK（推荐） | JVM 项目 | toolchain、CI | 「JVM target 与运行时一致」 |
| 构建 | Gradle Kotlin DSL + 版本目录（推荐） | 新项目 | `libs.versions.toml` | 「依赖版本集中在版本目录」 |
| 格式化 | ktlint（推荐） | 多人协作 | 插件配置、CI | 「格式以 ktlint 输出为准」 |
| 静态分析 | detekt，规则集显式选择（推荐） | 中大型项目 | `detekt.yml` | 「规则按集启用」 |
| 测试 | JUnit5；协程用 `runTest`（推荐） | 所有项目 | 测试依赖、CI | 「测试用 JUnit5 + runTest」 |
| 显式 API | 库模块开启 explicit API mode（推荐） | 发布库 | Gradle 配置 | 「公共 API 显式声明可见性」 |
| 行宽 | 官方无硬限；团队 100 或 120（推荐） | 所有项目 | `.editorconfig`、ktlint | 「行宽 100，写进配置」 |

## 格式与排版

- 4 空格缩进，禁止 Tab；左大括号跟在结构起始行末尾，右大括号独占一行。
- 官方没有行宽硬性条款；团队统一 100 或 120，写入 `.editorconfig` 与 ktlint 配置。
- 不写分号；冒号前不留空格、后留一个空格，如 `name: String`。
- 多行参数与集合保留尾随逗号，便于 diff 与增删。
- 能推断的类型不重复声明；冗余空括号与冗余构造器可见性省略。
- 文件末尾一个换行，无尾随空白；生成代码按路径排除格式检查。

## 命名与可见性

| 对象 | 规则（档位） | 示例 |
|---|---|---|
| 包名 | 全小写，不用下划线，多词直接拼接（推荐） | `com.example.user` |
| 类/接口/对象 | `UpperCamelCase`（必须） | `UserRepository` |
| 函数/属性/局部变量 | `lowerCamelCase`，不用下划线（推荐） | `findUser()`、`retryCount` |
| `const val` | `SCREAMING_SNAKE_CASE`（推荐） | `MAX_RETRY` |
| 普通顶层/对象属性 | `lowerCamelCase`；有行为时按对象风格（推荐） | `defaultTimeout` |
| 备份属性 | 私有 `_` 前缀，公开属性同名（推荐） | `private val _items` / `val items` |
| 枚举常量 | `UPPER_SNAKE` 或 `UpperCamelCase`，全库择一（可选） | `ACTIVE` |
| 测试方法 | 反引号自然语句，仅测试（可选） | ``fun `rejects zero quantity`()`` |
| 缩写 | 两个字母以上仅首字母大写（推荐） | `XmlFormatter`、`HttpClient` |

- 必须：默认最小可见性，库模块用 `internal`/`private` 收敛公开面；公开 API 变更走弃用周期。
- 推荐：扩展函数克制使用，只被单处调用的扩展不抽。
- 推荐：`I` 接口前缀不使用；Kotlin 类型本身已表达接口语义。

## 函数与类型设计

- `val` 优先，只在必须重新赋值时用 `var`；不可变集合优先，对外暴露 `List` 而不是 `MutableList`。
- 单表达式函数用 `=` 写法，不加大括号与 `return`；逻辑复杂时改回块体。
- 禁止 `!!`；用 `?.`、`?:`、`requireNotNull`、`checkNotNull` 显式处理空值。
- 默认参数优先于重载；参数超过 4–5 个（经验值（非标准））用参数对象。
- 用 `data class` 表达值对象，用 `sealed class`/`sealed interface` 表达封闭状态集；状态用 `when` 穷尽。
- 不用平台类型 `String!` 泄露到公共 API；Java 互操作边界显式标注可空性。
- 扩展函数不访问私有状态；需要访问时改成成员函数或依赖注入。
- 泛型约束写在声明处，不用星投影掩盖类型问题；协变/逆变按使用方需要声明。

## 类型、空值与序列化

- 公共函数与属性显式标注返回类型；库模块开启 explicit API mode。
- 可空性用 `T?` 表达；可空集合与空集合分开，不用 `null` 表示空列表。
- 金额用 `BigDecimal` 或整数分，禁止 `Double`；时间用 `java.time` 的带时区类型，不用裸 `Date`。
- kotlinx.serialization 的 `@Serializable` 模型与领域模型分开；字段缺省与未知字段策略显式配置。
- 枚举序列化用 `@SerialName` 固定传输值；改枚举名不改变传输值。
- 外部输入在边界校验，内部信任具体类型；不在领域层重复校验。

## 注释与文档

- 公共类、函数、属性用 KDoc；写清参数、返回、抛出异常、副作用与线程安全。
- 实现注释解释“为什么”，不复述代码；复杂协程取消与锁范围必须注释。
- 待办标记带所有者或追踪号与移除条件；废弃 API 用 `@Deprecated` 并给替代方案。
- 生成代码文件头写生成器与“不要手改”；KDoc 示例纳入文档构建或测试。
- 公共 API 的 KDoc 与类型标注冲突时，以类型为准并修正文档。

## 导入与文件组织

- 导入按字母序排列，不分组空行；禁止 `import *`，IDE 默认折叠不改变规则。
- 同包导入省略；别名只在命名冲突时使用，别名要有意义。
- 文件名 `UpperCamelCase.kt`，与主类型同名；一个文件可放相关声明，但只保留一个主类型。
- 测试文件 `XxxTest.kt`，与被测代码同包或按项目测试源集放置；测试目录归结构模块。
- 生成代码放独立目录或后缀，带生成标记，不手工修改。
- 包名与目录一致；模块边界由 Gradle 模块表达，目录布局归结构模块。

## 错误与异常

- 业务异常继承统一基类，携带错误码与可重试信息；领域层抛领域错误，边界翻译为对外错误。
- 捕获具体异常，禁止空 `catch`；`CancellationException` 必须重抛或完成清理后重抛。
- 资源用 `use` 或 `Closeable`；协程作用域用 `coroutineScope`/`supervisorScope` 管理失败传播。
- 不用异常做正常分支；可预期失败用 `Result` 或密封结果类型。
- 不在库代码里 `System.exit` 或打印日志；入口返回退出码。
- 错误消息不含密钥、令牌与个人数据；日志只记录一次。

## 并发、异步与资源

- 协程必须在结构化作用域内启动；禁止 `GlobalScope`，禁止无主 `launch`。
- 请求路径上的挂起函数接收取消；`withTimeout` 或客户端超时显式配置。
- 阻塞 IO 放 `Dispatchers.IO` 或专用调度器；CPU 密集任务放 `Dispatchers.Default`，不阻塞主线程。
- `Flow` 用 `flowOn` 指定上游调度器；收集方生命周期用 `repeatOnLifecycle` 或 `stateIn` 管理。
- 共享可变状态用 `Mutex`、`Atomic` 或不可变快照；锁不保护挂起点与 IO。
- 连接、流、订阅在 `use` 或作用域结束时释放；关闭顺序与获取顺序相反。
- Android 生命周期回调中不启动无主协程；ViewModel 用 `viewModelScope`，界面用 `repeatOnLifecycle`。

## 依赖与配置

- 依赖版本集中在 `libs.versions.toml`；模块只声明实际使用的依赖，不用通配配置。
- 版本冲突用平台 BOM 或约束解决；不靠 `exclude` 到处打补丁。
- 配置用类型安全的配置类或环境变量解析，启动时校验并 fail-fast。
- 密钥不写入仓库；Android 签名与后端密钥归运维模块的密钥管理。
- 发布库的公开 API 用显式可见性与二进制兼容检查；版本策略归 `../../operations/index.md`。

## 日志

- 服务端用结构化日志，字段用参数传入，不把键值拼进消息；字段口径归后端可观测性分册。
- 库代码不配置日志实现，只依赖日志门面；入口配置一次。
- Android 用统一日志封装，发布包不输出调试日志与敏感信息。
- 异常日志带堆栈与 trace，重复记录只保留一层。

## 测试

- JUnit5 为默认；协程用 `runTest` 与 `TestDispatcher`，不使用真实延迟。
- 测试命名描述行为与条件；参数化测试覆盖边界与非法输入。
- 外部依赖用接口替身或 fake；Android UI 用 Compose 测试或 Espresso，不依赖真实网络。
- 数据库用 Testcontainers 或内存实现；事务回滚与清理显式。
- 覆盖率口径、flaky 与 CI 门禁归 `../../testing/index.md`。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| 在 `GlobalScope` 启动任务 | 生命周期无人管理，测试与退出时泄漏 | 用结构化作用域或注入的 scope |
| `!!` 处理可空值 | 空值直接崩溃 | `?.`、`?:`、显式校验 |
| 在挂起函数里调用阻塞 IO | 线程被占用，吞吐下降 | `withContext(Dispatchers.IO)` |
| `Flow` 在错误后继续收集 | 异常传播与重试语义不清 | `catch`、`retry` 显式处理 |
| Android 在 Fragment 直接启动协程 | 视图销毁后回调崩溃 | `viewLifecycleOwner.lifecycleScope` |
| Java 平台类型直接当非空 | 运行期空指针 | 边界显式可空性与校验 |
| Ktor/Spring 阻塞调用混入协程 | 事件循环或线程池耗尽 | 异步客户端或专用调度器 |
| 序列化模型直接暴露领域对象 | 字段过度暴露，兼容困难 | DTO 与领域模型分开 |

## 项目化示例

订单服务用 Kotlin + Spring Boot：

- Gradle 版本目录锁定 Kotlin、Spring 与测试依赖；JDK toolchain 与运行时一致。
- 公共 API 显式返回类型与可见性；请求 DTO、领域对象与响应 DTO 分开，金额用整数分。
- 协程路由调用异步客户端，`withTimeout` 设置超时；阻塞 JDBC 调用移出请求协程或改异步驱动。
- 业务异常继承统一基类，边界翻译为 HTTP 错误；`CancellationException` 重抛，取消不写半条订单。
- ktlint 与 detekt 在 CI 运行；测试用 JUnit5 + `runTest`，外部支付用 fake，数据库用 Testcontainers。
- 生成代码目录按路径排除格式检查，KDoc 只写公共契约。

可观察结果：取消请求后无残留写入；超时可控；公共 API 变更可见；测试不依赖真实网络与系统时间。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 到处 `!!` | 空值崩溃进入生产 | 显式可空处理 |
| `GlobalScope.launch` | 任务泄漏，测试不稳定 | 结构化作用域 |
| 协程里调用阻塞 JDBC | 线程池耗尽，延迟抖动 | `Dispatchers.IO` 或异步驱动 |
| `MutableList` 暴露给调用方 | 外部修改内部状态 | 暴露 `List` 或不可变副本 |
| 用 `Double` 存金额 | 精度丢失 | `BigDecimal` 或整数分 |
| `catch (e: Exception)` 吞掉取消 | 协程无法终止 | 先重抛 `CancellationException` |
| 所有代码堆在一个 `Utils.kt` | 职责不清，循环依赖 | 按能力拆分 |

## 核对清单

- [ ] Kotlin、JDK、Gradle 版本锁定，依赖集中在版本目录
- [ ] 4 空格、K&R、行宽写入配置，ktlint 通过
- [ ] `val` 优先，无 `!!`，可空性与平台类型在边界处理
- [ ] 数据类、密封类与枚举使用得当，状态可穷尽
- [ ] 公共 API 有 KDoc 与显式返回类型
- [ ] 导入字母序、无通配符，文件与主类型同名
- [ ] 业务异常有基类与错误码，取消被重抛，资源用 `use`
- [ ] 协程在结构化作用域内，阻塞 IO 移出请求路径
- [ ] 测试用 `runTest` 与替身，不依赖真实网络与延迟
- [ ] Android 生命周期与 Compose 协程有明确作用域

## 边界与指针

- 目录、Gradle 模块、源码根与产物位置归 `../../structure/index.md`。
- JVM 后端契约、事务、错误码与幂等归 `../../backend/index.md`；日志字段归 `../../backend/errors-and-observability.md`。
- Android 界面、Compose、设计系统与可访问性归 `../../frontend/index.md`。
- 测试分层、覆盖率与 CI 归 `../../testing/index.md`；依赖治理与发布归 `../../operations/index.md`。
- 通用格式、命名、类型、注释、导入、错误与工具规则归 `../index.md` 与对应分册。

## 落地参考（核验日期 2026-12-06）

- Kotlin Coding Conventions，https://kotlinlang.org/docs/coding-conventions.html 。
- Kotlin 空安全与平台类型，https://kotlinlang.org/docs/null-safety.html ；协程基础与取消，https://kotlinlang.org/docs/coroutines-basics.html 。
- kotlinx.serialization，https://kotlinlang.org/docs/serialization.html ；Kotlin 显式 API 模式，https://kotlinlang.org/docs/api-guidelines-simplicity.html 。
- ktlint，https://ktlint.github.io/ ；detekt，https://detekt.dev/ ；JUnit5，https://junit.org/junit5/docs/current/user-guide/ 。
- Android 协程与生命周期，https://developer.android.com/kotlin/coroutines ；`runTest`，https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-test/ 。
- 行宽 100/120、扩展函数克制、参数数量阈值为团队约定或经验值（非标准）；工具版本以 Releases 为准。
