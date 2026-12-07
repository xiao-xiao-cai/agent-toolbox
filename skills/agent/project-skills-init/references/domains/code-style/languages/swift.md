# Swift

读入时机：编写或修改 Swift 应用、库、包或扩展，核对格式、API 命名、Optional、错误、并发、SwiftUI/UIKit 陷阱与测试时。

## 适用范围

覆盖 Swift 版本与 SPM/Xcode 工具链、格式与排版、API 命名、值类型与协议、Optional 与错误、并发与资源、依赖与配置、日志、测试与框架陷阱。目录、包与 Xcode 工程布局归 `../../structure/index.md`；界面、设计系统与可访问性归 `../../frontend/index.md`；测试分层归 `../../testing/index.md`；服务端部署与依赖治理归 `../../operations/index.md`。

> 来源基线：Swift API Design Guidelines（L2，页面抓取失败，标「未直验」）；`swift-format`（L2，工具默认）；SwiftLint（L4，社区规则）。Swift 没有官方全量排版标准。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| Swift 版本 | 按 Xcode/工具链锁定，新项目取当前稳定版（推荐） | 所有项目 | `Package.swift`、Xcode 设置 | 「Swift 版本锁定为 <版本>」 |
| 构建 | SPM 优先；Xcode 工程与 SPM 依赖版本固定（推荐） | 库与多端 | `Package.swift`、`Package.resolved` | 「依赖用 SPM 锁定」 |
| 格式化 | `swift-format`，配置提交（推荐） | 多人协作 | `.swift-format` | 「格式以 swift-format 输出为准」 |
| 缩进 | 全项目统一 2 或 4 空格，不混用（必须） | 所有项目 | 配置、现有代码 | 「缩进统一为 <2/4> 空格」 |
| 行宽 | 团队 100–120，写入配置（推荐） | 所有项目 | `.swift-format` | 「行宽 100」 |
| 静态分析 | SwiftLint 只开 opt-in 规则（推荐） | 中大型项目 | `.swiftlint.yml` | 「只启用团队确认的规则」 |
| 格式检查 | CI 跑 `swift-format lint`（推荐） | 有 CI | workflow | 「格式检查阻断合并」 |
| 并发检查 | Swift 6 严格并发按模块推进（推荐） | 新模块 | 编译设置 | 「新模块开启严格并发」 |

## 格式与排版

- 排版以 `swift-format` 输出为准；配置写入 `.swift-format` 并提交。
- 缩进全项目统一：`swift-format` 默认 2 空格，Xcode 模板常用 4；不得混用。
- 左大括号同行（K&R）；`guard` 的 `else` 与 `guard` 同行收尾。
- 不写分号；不写多余括号，如 `if (x)` 改为 `if x`。
- 行宽建议 100–120，写入配置；超长按参数或链式调用换行，不机械折行。
- 文件末尾一个换行，无尾随空白；生成代码与第三方代码按路径排除格式检查。

## 命名与可见性

| 对象 | 规则（档位） | 示例 |
|---|---|---|
| 类型/协议/枚举 | `UpperCamelCase`（必须） | `UserService`、`Codable` |
| 函数/方法/属性/变量 | `lowerCamelCase`（推荐） | `findUser()`、`retryCount` |
| 布尔 | 读作对接收者的断言（推荐） | `isEmpty`、`isEnabled` |
| 改变状态的方法 | 祈使动词（推荐） | `sort()`、`append(_:)` |
| 不改变状态的方法 | `-ed`/`-ing` 形式（推荐） | `sorted()`、`appending(_:)` |
| getter | 不加 `get` 前缀（推荐） | `name` 而非 `getName()` |
| 参数标签 | 首参常省略，其余用介词短语（推荐） | `move(from:to:)` |
| 枚举成员 | `lowerCamelCase`（推荐） | `case active` |
| 常量 | `lowerCamelCase`，无全大写惯例（推荐） | `defaultTimeout` |
| 文件名 | 与主类型同名 `UpperCamelCase.swift`（推荐） | `UserService.swift` |

- 必须：默认最小可见性；库的公开 API 用 `public` 明确声明，内部实现用 `internal`/`private`。
- 推荐：协议名表达能力或角色，不用 `I` 前缀；协议扩展提供默认实现时保持语义单一。
- 推荐：缩写统一大小写，按单词处理，如 `url`、`URLSession`；跨模块保持同一拼写。

## 函数与类型设计

- 值类型优先：`struct` 用于值语义，`class` 只用于身份、共享可变状态或 Objective-C 互操作。
- 协议用于解耦与能力组合；不为每个类型造协议，也不让协议膨胀成“万能接口”。
- 默认参数优先于重载；参数超过 4–5 个（经验值（非标准））用配置结构体。
- 用 `enum` 关联值表达封闭状态；`switch` 穷尽，不用 `default` 掩盖新增分支。
- 用 `guard` 提前返回，主路径留外层；避免深层嵌套。
- 不用 `!` 强制解包；用 `if let`、`guard let`、`??` 或显式 `fatalError` 仅在不可恢复时使用。
- 不用 `try!`；可恢复错误用 `throws`，不可恢复的编程错误才用 `precondition`/`fatalError`。
- 访问控制与 `final` 默认收紧；不被继承的类标 `final`，减少动态派发与意外覆盖。

## Optional、错误与序列化

- Optional 表达缺失；空集合与 `nil` 分开，不用 `nil` 表示空数组。
- 可失败初始化器返回 `nil` 时，调用方必须处理；不要用 `!` 绕过。
- 错误用 `Error` 协议与 `throws`；`do-catch` 捕获具体错误，不用空 `catch`。
- 错误类型携带上下文与可重试信息；跨边界转换为对外错误码，不让底层错误直接冒泡。
- `Codable` 模型与领域模型分开；字段缺省、未知字段与日期策略显式配置。
- 金额用 `Decimal` 或整数分，不用 `Double`；时间用 `Date` 加明确时区与格式，展示层再本地化。
- 外部输入在边界校验；`Decodable` 成功不等于业务合法。

## 注释与文档

- 公共 API 用文档注释 `///`，写清参数、返回、抛出错误与副作用；支持 `- Parameter`、`- Returns`、`- Throws`。
- 实现注释解释“为什么”，不复述代码；并发隔离与 actor 边界必须注释。
- 待办标记带所有者或追踪号与移除条件；废弃 API 用 `@available(*, deprecated, message:)` 给替代方案。
- 生成代码文件头写生成器与“不要手改”；示例纳入文档构建或测试。
- 公共 API 的文档与类型标注冲突时，以类型为准并修正文档。

## 导入与文件组织

- 导入按模块分组、字母序；只导入实际使用的模块，不用 `@_exported` 随意重导出。
- 文件名与主类型同名；一个文件一个主类型，相关扩展可放同文件或按职责拆分。
- 测试文件 `XxxTests.swift`，放在 `Tests/` 或项目测试 target；测试目录归结构模块。
- 生成代码放独立目录或后缀，带生成标记，不手工修改。
- SPM 目标边界表达模块边界；不把所有代码放进一个 target。
- 扩展按协议或功能分文件，避免一个文件堆满所有扩展。

## 错误与资源

- 业务错误实现 `LocalizedError` 或项目错误枚举，携带错误码与可重试信息。
- 禁止空 `catch`；捕获后处理、转换或记录，不静默吞掉。
- 资源用 `defer` 释放；文件、流、数据库连接在作用域结束时关闭。
- 不在 `deinit` 里做关键异步清理；需要异步清理时显式生命周期方法。
- 任务取消是正常结果，不当作错误弹窗；`Task.checkCancellation()` 或 `try Task.cancel()` 处理。
- 错误消息不含密钥、令牌与个人数据；日志只记录一次。

## 并发、异步与资源

- 使用 `async`/`await` 与结构化并发；`TaskGroup` 管理并发子任务，不用无主 `Task {}` 逃避生命周期。
- `actor` 保护可变共享状态；跨 actor 调用 `await`，不在 actor 内做阻塞 IO。
- `@MainActor` 标注 UI 状态；后台工作不直接改 UI，回到主 actor 更新。
- `Task` 的取消向下传递；长任务检查取消，超时用 `withThrowingTaskGroup` 或显式超时。
- 不用 `DispatchSemaphore` 阻塞异步线程；不用 `Thread.sleep` 模拟等待。
- 共享可变状态优先改成值类型快照或 actor；锁只保护数据，不保护 IO。
- 资源释放顺序与获取顺序相反；`defer` 只做同步清理。

## 依赖与配置

- 依赖用 SPM 固定版本或分支策略，提交 `Package.resolved`；不在 Xcode 工程里散落未锁定依赖。
- 配置用类型安全的 `Codable` 结构或环境变量解析，启动时校验并 fail-fast。
- 密钥放 Keychain 或环境注入，不写入仓库与 `Info.plist` 明文。
- 功能开关与远程配置有默认值与回退；配置变更归运维模块。
- 发布库的公开 API 用 `public` 明确声明，语义化版本与弃用周期归 `../../operations/index.md`。

## 日志

- 用 `Logger`（OSLog）或项目统一封装；字段结构化，不把键值拼进消息。
- 库代码不配置日志后端；入口配置一次。
- 发布包不输出调试日志与敏感信息；错误日志带 trace 与上下文。
- 用户可见错误与内部日志分开，不把内部错误直接展示给用户。

## 测试

- XCTest 或 swift-testing；异步测试用 `async` 测试方法，不阻塞等待。
- 测试命名描述行为与条件；参数化覆盖边界与非法输入。
- 外部依赖用协议替身；网络、数据库、时间与随机数注入。
- UI 测试只覆盖主链，单元测试覆盖状态与错误分支；不依赖真实网络。
- 覆盖率口径、flaky 与 CI 门禁归 `../../testing/index.md`。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| 用 `!` 解包网络返回 | 字段缺失直接崩溃 | `guard let` 或可失败初始化 |
| `try!` 解析 JSON | 服务端变更导致崩溃 | `do-catch` 并降级 |
| 无主 `Task {}` 修改 UI | 生命周期与竞态不可控 | `@MainActor` 与结构化任务 |
| actor 内做同步网络请求 | actor 被阻塞，吞吐下降 | 异步客户端，离开 actor 执行 IO |
| `@MainActor` 泛滥 | 主线程承担计算，界面卡顿 | 只标注 UI 状态，计算移后台 |
| `Codable` 直接映射领域模型 | 字段变更破坏业务 | DTO 与领域模型分开 |
| 在 `deinit` 里启动异步任务 | 对象已释放，任务无主 | 显式 `close()` 或生命周期方法 |
| SwiftUI `body` 里做副作用 | 多次求值导致重复请求 | `.task` 或状态层处理 |

## 项目化示例

订单应用用 Swift + SwiftUI：

- SPM 锁定依赖，`swift-format` 统一 2 空格与 100 行宽；SwiftLint 只开团队确认的规则。
- DTO 用 `Codable`，领域模型独立；金额用 `Decimal`，时间用带时区格式，展示层本地化。
- 网络层用 `async`/`await`，错误用 `throws` 与项目错误枚举；`try!` 与 `!` 解包禁止。
- 订单状态用 `enum` 关联值表达；`switch` 穷尽，新增状态编译期提示。
- ViewModel 标 `@MainActor`，网络与数据库在后台 actor；`.task` 随视图生命周期取消。
- 测试用 XCTest 的 async 方法，网络与时钟注入；UI 测试只覆盖主链。

可观察结果：服务端字段缺失不崩溃；取消视图后请求停止；金额精度正确；新增状态不会漏处理。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 到处 `!` 与 `try!` | 空值与解析错误直接崩溃 | `guard let` 与 `do-catch` |
| 所有类型用 `class` | 共享可变状态与竞态 | 值语义用 `struct` |
| 用 `Double` 存金额 | 精度丢失 | `Decimal` 或整数分 |
| 无主 `Task {}` 更新 UI | 生命周期与竞态问题 | 结构化任务与 `@MainActor` |
| 在 `body` 里发网络请求 | 多次求值导致重复请求 | `.task` 或状态层 |
| 空 `catch` | 错误被静默 | 处理、转换或记录 |
| 所有代码放一个 target | 模块边界消失，编译变慢 | 按职责拆 SPM target |

## 核对清单

- [ ] Swift 版本、SPM 依赖与 `Package.resolved` 锁定
- [ ] `swift-format` 配置提交，缩进与行宽统一
- [ ] 命名符合 API 指南，布尔读作断言，无 `get` 前缀
- [ ] 值类型优先，协议按能力拆分，不用 `!`/`try!`
- [ ] Optional 与空集合分开，错误用 `throws` 并携带上下文
- [ ] 公共 API 有文档注释，废弃有替代方案
- [ ] 导入按模块分组，文件与主类型同名，生成代码隔离
- [ ] 并发使用结构化任务与 actor，UI 状态在主 actor
- [ ] 资源用 `defer` 释放，取消被正确处理
- [ ] 测试异步且可注入，不依赖真实网络与时钟

## 边界与指针

- 目录、SPM target、Xcode 工程与产物位置归 `../../structure/index.md`。
- 界面、设计系统、可访问性与交互归 `../../frontend/index.md`；服务端契约与错误码归 `../../backend/index.md`。
- 测试分层、覆盖率与 CI 归 `../../testing/index.md`；依赖治理与发布归 `../../operations/index.md`。
- 通用格式、命名、类型、注释、导入、错误与工具规则归 `../index.md` 与对应分册。
- Swift API Design Guidelines 未直验，引用具体条款前需重新核对官方页面。

## 落地参考（核验日期 2026-12-06）

- Swift API Design Guidelines，https://www.swift.org/documentation/api-design-guidelines/ ，页面抓取失败，标「未直验」。
- `swift-format`，https://github.com/swiftlang/swift-format ；SwiftLint，https://github.com/realm/SwiftLint 。
- Swift 并发与 actor，https://docs.swift.org/swift-book/documentation/the-swift-programming-language/concurrency/ ；`Task` 与取消，https://developer.apple.com/documentation/swift/task 。
- Swift Package Manager，https://www.swift.org/documentation/package-manager/ ；XCTest，https://developer.apple.com/documentation/xctest ；swift-testing，https://github.com/swiftlang/swift-testing 。
- SwiftUI 生命周期与 `.task`，https://developer.apple.com/documentation/swiftui/view/task(name:priority:file:line:_:) ；OSLog，https://developer.apple.com/documentation/os/logging 。
- 2/4 空格、100–120 行宽、SwiftLint 规则选择属团队约定；Swift 没有官方全量排版标准。
