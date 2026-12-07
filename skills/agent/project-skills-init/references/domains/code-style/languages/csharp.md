# C#

读入时机：核对 .NET SDK 与目标框架、`Nullable` 与语言版本、缩进与 Allman 大括号、`using` 位置、XML 文档注释、项目与程序集可见性、公共 API 可空性、类型与参数设计、异步取消、DI 生命周期、NuGet 锁定或测试入口时；评审异常链、`async void` 与序列化形状时。

> 来源基线：Microsoft C# 编码约定与 .NET 命名准则（L3）；dotnet format、Roslyn 分析器（L4，工具默认）。未直验：.NET 命名准则、dotnet format、xUnit 细节。

## 适用范围

覆盖 .NET 10 LTS 与 C# 14 基线、`global.json`、`Directory.Build.props`、`dotnet format` 与 Roslyn 分析器、格式与排版、函数与类型设计、注释与文档、导入与文件组织、`.csproj` 与 `internal` 可见性、命名与公共 API、可空引用类型与 System.Text.Json、异常链与 `InnerException`、async/await 与 `CancellationToken`、`IDisposable`/`IAsyncDisposable`、NuGet 集中版本与锁文件、`ILogger<T>`、xUnit/FluentAssertions、ASP.NET Core 与 DI 陷阱。目录树与分层归 [structure/index.md](../../structure/index.md) 与 [architecture-hexagonal-onion-clean.md](../../structure/architecture-hexagonal-onion-clean.md)；错误语义归 [errors-and-observability.md](../../backend/errors-and-observability.md)；测试分层归 [testing/index.md](../../testing/index.md)；依赖治理归 [operations/index.md](../../operations/index.md)；命名总则归 [code-style/index.md](../index.md)。语言索引见 [index.md](index.md)。

## 规范

### 1. 版本与工具链

基线取 .NET 10 LTS 与 C# 14，SDK 版本用 `global.json` 固定，目标框架写在各项目或 `Directory.Build.props`。`LangVersion` 的默认值由目标框架决定，显式写版本号可避免升级 SDK 时语言特性悄然变化；多目标库用 `TargetFrameworks` 并列声明，并逐个核对可用 API。

| 项 | 基线 | 落点 |
|---|---|---|
| SDK | .NET 10（核验日期 2026-12-06） | `global.json` 的 `sdk.version` 与 `rollForward` |
| 语言 | C# 14 | `LangVersion`、`Directory.Build.props` |
| 可空 | `Nullable` 开启 | `Directory.Build.props`、项目文件 |
| 格式化 | `dotnet format` | `.editorconfig`、`format --verify-no-changes` |
| 编译与检查 | Roslyn 编译器、分析器、代码风格与警告提升 | `AnalysisLevel`、`EnforceCodeStyleInBuild`、`TreatWarningsAsErrors` |
| 测试 | xUnit 加 FluentAssertions | `tests/`、`dotnet test` |

CI 入口按「恢复 → 格式 → 构建 → 测试」排序：`dotnet restore`、`dotnet format --verify-no-changes`、`dotnet build -warnaserror`、`dotnet test`。分析器级别与警告提升策略写进 `Directory.Build.props`，各项目不再单独覆盖，否则同一仓库会出现两套标准。

### 2. 格式与排版

| 维度 | 规则 | 依据 |
|---|---|---|
| 缩进 | 每级 4 个空格，禁止 Tab | Microsoft 编码约定（L3） |
| 大括号 | Allman：左大括号独占一行，与所属语句的缩进对齐 | Microsoft 编码约定（L3） |
| 行宽 | 生产代码无官方上限；团队在 `.editorconfig` 定 100 或 120 | 经验值（非标准） |
| 语句与空行 | 每行一条语句、一个声明；成员之间至少一个空行 | Microsoft 编码约定（L3） |
| 续行 | 续行缩进 4 个空格，复杂表达式加括号标优先级 | 工程约定 |
| 文件命名 | 与主要类型同名，`PascalCase.cs` | 工程约定 |
| 测试位置 | 独立 `*.Tests.csproj`，目录镜像主项目 | 工程约定 |
| 编码与行尾 | UTF-8、无 BOM、LF、末尾一个换行、无尾随空白；由 `.editorconfig` 与 `.gitattributes` 统一 | 工程约定 |
| 工具 | `dotnet format --verify-no-changes`，规则写入 `.editorconfig` | dotnet format（L4，未直验） |

- 微软文档里的「限制 65 字符」只约束文档示例，不是生产代码行宽；按 65 列折行会损害可读性，也增加无意义 diff。
- 大括号风格是 C# 与 Java、JS、Go 最显眼的差异；K&R 会被 `dotnet format` 整文件重排，评审不靠人工对齐。
- 命名、可空性与异步规则由 Roslyn 分析器与 `.editorconfig` 落地，`AnalysisLevel`、`EnforceCodeStyleInBuild` 与 `TreatWarningsAsErrors` 在版本与工具链章固定。
- 通用格式基线与跨语言取舍归 [formatting-and-layout.md](../formatting-and-layout.md)；dotnet format 的规则细节未直验，按 SDK 版本复核。

### 3. 项目与模块

- `.csproj` 是程序集边界，`internal` 跨程序集不可见；仅测试需要时用 `InternalsVisibleTo`，不为业务项目开放内部实现。
- 命名空间是逻辑分组，不是访问控制；跨程序集可见性由 `public`/`internal` 与项目引用决定，不靠命名空间命名暗示边界。
- 文件作用域命名空间减少缩进，一个文件一个主要公共类型；公共类型放独立文件，便于按名检索与评审。
- 公共面用项目引用收敛，领域项目不引用 EF Core、ASP.NET Core 或具体基础设施包；目录树与 .NET 分层归 [architecture-hexagonal-onion-clean.md](../../structure/architecture-hexagonal-onion-clean.md) 与 [architecture-mvc-and-layers.md](../../structure/architecture-mvc-and-layers.md)，本册不重复。
- 公共 API 只暴露稳定类型与成员：DTO 用 `record` 或只读属性，集合返回 `IReadOnlyList<T>` 或 `IReadOnlyCollection<T>`，不用公开字段。`sealed` 作为默认，只有明确为继承设计时才开放。

### 4. 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 命名空间、类型、方法、属性、事件 | PascalCase | `OrderService`、`PlaceOrder` |
| 参数、局部变量 | camelCase | `orderId`、`command` |
| 私有字段 | `_` 加 camelCase | `_repository` |
| 常量 | PascalCase | `MaxPageSize` |
| 接口 | `I` 加 PascalCase | `IOrderRepository` |
| 异步方法 | `Async` 后缀 | `PlaceOrderAsync` |
| 布尔 | `Is`/`Has`/`Can` 前缀 | `IsActive`、`CanRefund` |

这些命名来自 .NET Framework Design Guidelines；Microsoft 的 coding-conventions 页面不覆盖这套规则，引用时指向前者。缩写按 .NET 惯例处理，两字母缩写全大写，更长缩写只首字母大写。`I` 前缀只给接口，`Async` 后缀只给返回 `Task`/`ValueTask` 的异步方法；同步方法不加。

可见性修饰符按最小可用面选择：默认 `private`，程序集内用 `internal`，只有跨程序集契约才 `public`；`protected internal` 与 `private protected` 只在继承层次确有需求时使用。C# 11 的 `file` 修饰符可把类型限制在单文件内，适合源生成辅助类型。`public` 成员要写 XML 文档，库项目开 `GenerateDocumentationFile`；破坏性变更按 semver 处理，废弃成员用 `[Obsolete]` 标注替代路径。

### 5. 函数与类型设计

| 决策点 | 硬规则 | 依据 |
|---|---|---|
| 类型封闭 | 不需要继承的类用 `sealed`，公共类型优先不可变 | 工程约定 |
| 依赖 | 构造函数注入，不用服务定位器与静态可变状态 | 工程约定 |
| 不可变 | `readonly` 字段、`init` 访问器与 `record` 表达值语义 | 工程约定 |
| 参数 | 参数超过 4 至 5 个时改参数对象或 `record` | 经验值（非标准） |
| 返回 | 集合返回 `IReadOnlyList<T>` 或 `IReadOnlyCollection<T>`，不暴露可变字段 | 工程约定 |
| 异步 | 异步方法返回 `Task` 或 `ValueTask`，`CancellationToken` 放末位并向下传 | Microsoft 异步编程文档 |
| 空值 | 开启可空引用类型，`!` 只在已证明非空处使用 | 工程约定 |
| 显式类型 | `var` 只在右侧类型显而易见时使用，`foreach` 写显式类型 | Microsoft 编码约定（L3） |

- `record` 表达值语义与 DTO，实体用类并保留身份；不用 `record` 的逐值相等替代持久化身份判断。
- 公共成员不暴露可写字段与可变集合；发出集合时复制或返回只读视图，`dynamic` 只在互操作边界使用。
- 函数长度与参数个数无官方上限；超过约 40 至 60 行或 4 至 5 个参数按职责拆分（经验值，非标准），通用判断归 [types-and-design.md](../types-and-design.md)。
- 类型与空值：`string` 表示非空契约，`string?` 表示可能为空；`required` 与 `init` 保证构造完整，范围与格式校验仍要显式写（细节见下节）。

### 6. 类型、空值与序列化

开启可空引用类型后，`string` 表示非空契约，`string?` 表示可能为空；编译器警告是契约的一部分，不用 `!` 压掉。`!` 只用于已由构造、DI 或测试证明非空的点，并在必要处写理由。值类型用 `int?` 表达缺失，`Nullable<T>` 与引用可空性分开理解。

- 公共方法入口用 `ArgumentNullException.ThrowIfNull` 与 `ArgumentException.ThrowIfNullOrWhiteSpace` 守卫参数；`required` 与 `init` 让对象在构造后保持完整，但都不替代范围与格式校验。
- `record` 适合不可变 DTO 与值语义对象；可变实体不用 `record` 的逐值相等，避免把持久化身份与值相等混为一谈。`default` 对值类型是零值，不是「未设置」，需要区分时用 `Nullable<T>` 或显式状态，不靠 `0`/`false` 兼作哨兵。
- System.Text.Json 在 ASP.NET Core 中默认采用 Web 选项（camelCase、大小写不敏感）；独立使用 `JsonSerializer` 时默认是 PascalCase 且大小写敏感，两端不一致会让字段静默丢失。
- 枚举默认序列化为数字，契约需要字符串时注册 `JsonStringEnumConverter`；字段改名用 `[JsonPropertyName]`，不靠改 C# 属性名碰运气。
- 不要把 EF Core 实体、`IQueryable` 或带导航属性的对象直接序列化；响应 DTO 白名单映射，循环引用用 DTO 切断，不靠 `ReferenceHandler.IgnoreCycles` 掩盖。
- AOT、裁剪或高吞吐场景用 `JsonSerializerContext` 源生成；`JsonSerializerOptions` 缓存为静态实例，避免每次调用重建元数据缓存。
- 时间用 `DateTimeOffset` 并输出 ISO 8601，金额用 `decimal`，二进制用 Base64；契约字段命名归 [principles-and-layers.md](../../backend/principles-and-layers.md) 的契约字段一节，本册只保证序列化不改变已定形状。

### 7. 注释与文档

- 公共类型与成员用 XML 文档注释 `///`，覆盖 `<summary>`、`<param>`、`<returns>`、`<exception>` 与 `<example>`；实现接口成员用 `<inheritdoc/>` 避免重复。
- 注释独占一行，不写行尾注释；英文句子首字母大写、句号结尾，中文注释用全角标点。内部注释解释为什么，不用 `/* */` 写长段说明。
- 库项目开启 `GenerateDocumentationFile`，把 CS1591 提为警告或错误，让缺失文档在构建期暴露；该规则属工程约定，不是语言强制。
- 废弃用 `[Obsolete("原因，替代方案")]` 标注，由编译器提示调用方；待办标记写负责人与原因，不留无归属条目。
- 注释与实现同步更新，不复述签名，不保留注释掉的代码；公开 API 的示例写在 `<example>` 中。
- 通用注释、废弃与待办规则归 [comments-and-markers.md](../comments-and-markers.md)；.NET 命名准则与 CS1591 的细节未直验。

### 8. 导入与文件组织

| 维度 | 规则 | 依据 |
|---|---|---|
| `using` 位置 | 放在命名空间之外的文件顶部 | Microsoft 编码约定（L3） |
| 命名空间 | 使用文件作用域命名空间 `namespace X;`，不用大括号包裹 | Microsoft 示例约定 |
| 分组 | `System` → 第三方 → 本项目，组间空行 | 惯例 |
| `global using` | 集中在一个 `GlobalUsings.cs`，只放真正全局的命名空间 | 工程约定 |
| 静态导入 | `using static` 只用于 `Math` 这类明确场景，不批量引入成员 | 工程约定 |
| 未使用项 | 未使用的 `using` 必须删除，`dotnet format` 可自动处理 | 工程约定 |
| 项目循环 | `.csproj` 引用图不得成环 | 构建约束 |
| 文件与类型 | 一个文件一个主要类型，文件名与类型同名 | 工程约定（惯例） |
| 生成代码 | 放独立目录，标注 `<auto-generated>`，不手改 | 生成器约定 |

- `using` 写在命名空间内会按该命名空间解析，依赖库新增同名命名空间时解析结果会静默改变；统一放文件顶部可以避免。
- C# 没有 `using *` 形式的通配符语法，`using X;` 引入该命名空间下的类型；控制范围靠 `global using` 收敛与 `using static` 克制，别名只解决重名。
- 命名空间与目录对应，一个 `.csproj` 一个职责边界；`partial` 用于生成代码或设计器协作，不作为拆分巨型类型的常规手段（惯例）。
- 生成代码与迁移文件由生成器维护，不逐行手改；格式检查按配置跳过，公共面用项目引用与 `internal` 收敛（见项目与模块章）。
- 通用导入分组、文件组织与生成代码规则归 [modules-and-files.md](../modules-and-files.md)。

### 9. 错误与异常

业务异常继承统一基类，携带稳定 `Code`、调用方可见的 `Status` 与 `Retryable`；包装底层异常时传入 `innerException`，保留 `InnerException` 链。禁止空 `catch`、`catch (Exception) { }` 与捕获后返回默认值；捕获点必须处理、转换或重抛。

```csharp
public sealed class OrderTransitionException(string from, Exception? inner = null)
    : Exception($"order cannot transition from {from}", inner)
{
    public string Code => "ORDER_STATE_INVALID";
    public int Status => 409;
}
```

- 重抛用 `throw;` 保留原始堆栈；`throw ex;` 会重置堆栈。需要在 `catch` 之外重抛时用 `ExceptionDispatchInfo.Capture(ex).Throw()`。
- 参数契约用守卫方法表达，不用异常做流程控制；可预期分支用 `TryParse` 模式或 `Result<T>`，异常只留给异常情况。
- `OperationCanceledException` 与 `TaskCanceledException` 表示取消，不按业务失败记录；`AggregateException` 只在同步等待或多个任务聚合时出现，异步 `await` 通常抛出其中一个异常。`Task.WhenAll` 等待多个任务时，其中一个异常会向外抛，其余异常留在任务的 `Exception` 中；需要逐项结果时收集任务并逐个检查，不忽略失败分支。
- 全局异常处理用 `IExceptionHandler`（.NET 8 起）或 `UseExceptionHandler` 加 `AddProblemDetails`，输出 problem 响应，不泄露堆栈、SQL 与内部路径。
- 对外错误码、状态码与原因链归 [errors-and-observability.md](../../backend/errors-and-observability.md)，本册只写异常类型与传播方式。

### 10. 并发、异步与资源

异步链路从入口贯穿到仓储与外部客户端，不在中间用 `.Result`、`.Wait()` 或 `GetAwaiter().GetResult()` 阻塞。`async void` 只允许事件处理器；普通异步方法返回 `Task` 或 `ValueTask`，异常才能被调用方观察。`ValueTask` 只等待一次，需要多次等待或并行时先转成 `Task`。

| 场景 | 陷阱 | 修正 |
|---|---|---|
| 取消 | 公开异步方法不收 `CancellationToken` | 参数末位接收并向下传递，`ThrowIfCancellationRequested` |
| 上下文 | 库代码捕获同步上下文 | 库内 `ConfigureAwait(false)`；ASP.NET Core 无同步上下文，省略不会死锁 |
| 线程池 | `Task.Run` 包裹同步阻塞代码 | 直接异步化底层调用，不额外占线程 |
| 锁 | `lock` 包住 `await` | 用 `SemaphoreSlim.WaitAsync`，锁内不跨异步点 |
| DI | 单例注入 Scoped 服务 | 捕获依赖，请求结束后对象已释放；改工厂或建 scope |
| DI | 后台任务直接解析 Scoped 服务，请求作用域不存在 | 用 `IServiceScopeFactory` 建独立 scope |

- 资源所有权在方法签名与注释中写清：谁创建谁释放；接收调用方借出的 `Stream`、连接或会话时不擅自关闭。
- `using` 与 `await using` 覆盖所有 `IDisposable`/`IAsyncDisposable` 资源；`Dispose` 只清理本对象持有的资源，不抛业务异常。
- 并发集合用 `ConcurrentDictionary`、`Channel` 或 `Interlocked`，不用普通 `Dictionary` 加临时锁；共享可变的复合状态优先收敛到一个所有者。
- 关闭时停止接收新请求，等待在途任务到超时，再释放连接池与后台服务；探针与优雅停机归 [operations/index.md](../../operations/index.md)。

### 11. 依赖与配置

`Directory.Packages.props` 集中版本，项目 `.csproj` 只写 `PackageReference`，`packages.lock.json` 记录解析结果。版本语法用精确版本或 NuGet 区间表示法（`[1.0,2.0)`）。依赖治理、私有源、审计与升级节奏归 [dependencies-and-supply-chain.md](../../operations/dependencies-and-supply-chain.md)，本册只写清单字段与版本语法。

配置用 `IOptions<T>` 绑定，`ValidateDataAnnotations` 与 `ValidateOnStart` 让缺失或非法值在启动阶段失败；用户机密只用于本地开发，生产走环境变量或密钥管理服务。配置与密钥治理归 [operations/index.md](../../operations/index.md)。

### 12. 日志

- 用 `ILogger<T>` 的结构化消息模板，参数占位而不是字符串插值；高频路径用 `LoggerMessage` 源生成，减少装箱与解析开销。
- 请求入口建日志作用域，跨服务传播 W3C `traceparent`，用 `Activity` 与 OpenTelemetry 衔接。
- 禁止 `Console.WriteLine` 写运行日志，库代码尤其不得直接写控制台；CLI 的用户输出例外。
- 字段、级别、采样、内容红线与单一记录点归 [errors-and-observability.md](../../backend/errors-and-observability.md)，采集与保留归 [operations/index.md](../../operations/index.md)。

### 13. 测试

| 项 | 规则 |
|---|---|
| 框架 | xUnit 的 `[Fact]`、`[Theory]`、`[InlineData]` |
| 断言 | FluentAssertions 或内置断言，项目内统一 |
| HTTP | `WebApplicationFactory<TEntryPoint>` 起内存宿主，不占真实端口 |
| 集成 | Testcontainers 起数据库与消息依赖（可选，按依赖规模），测试结束清理 |
| 时间 | `FakeTimeProvider` 或注入时钟，避免真实等待 |

测试项目用 `Microsoft.NET.Test.Sdk` 与 `xunit` 模板，`dotnet test` 在 CI 非交互运行。覆盖率用 `coverlet` 或 `--collect:"XPlat Code Coverage"` 采集。测试分层、契约测试、覆盖率口径、fixture 与 flaky 治理归 [testing/index.md](../../testing/index.md)；后端必须验证的行为归 [backend-verification.md](../../backend/backend-verification.md)。

### 14. 框架陷阱

| 场景 | 陷阱 | 后果 | 修正 |
|---|---|---|---|
| DI | 单例依赖 Scoped 服务 | 启动校验或运行期生命周期错配 | 改工厂、单例或建 scope，开 `ValidateScopes` |
| 模型绑定 | `[FromBody]` 参数为 `null` 未处理 | 空引用或 500 | 校验 DTO，`[ApiController]` 自动返回 400 |
| 绑定 | 直接把实体当输入模型 | 批量赋值与过度暴露 | 专用 DTO，只绑定白名单字段 |
| 验证 | 只靠可空注解与 `required` | 范围、格式与跨字段规则未校验 | DataAnnotations、FluentValidation 或 `IValidatableObject` |
| 中间件 | 认证与授权顺序颠倒 | 授权阶段拿不到主体 | 按认证 → 授权 → 端点排序 |
| 异常 | 每个 action 各写 try/catch | 响应与日志不一致 | 全局 `IExceptionHandler` 或 `UseExceptionHandler` |
| HttpClient | 每次请求 `new HttpClient` | socket 耗尽与 DNS 过期 | 用 `IHttpClientFactory` 或类型化客户端 |
| async | `async void` 写业务方法 | 异常无法被调用方捕获，可能终止进程 | 返回 `Task`，仅事件处理器例外 |

以上只列语言与框架行为，业务规则、状态码语义与事务边界不在本册展开；请求校验与错误响应的契约归 [backend/index.md](../../backend/index.md)。

## 项目化示例

场景（示意）：`OrdersController` 注入单例服务，该服务构造时接收 `DbContext`；action 用 `.Result` 等待异步调用，并在每个 action 各写 `try/catch`。

修正形状：
- 单例改工厂或把 `DbContext` 留在请求 scope，开 `ValidateScopes` 让启动校验失败。
- 全链路改 `await`，action 不再 `.Result`；异常交全局 `IExceptionHandler`，响应统一为 problem 响应。
- `WebApplicationFactory<Program>` 起内存宿主，断言 409 与错误码；`dotnet test` 在 CI 非交互运行。

可观察结果（示意）：单例不再持有随请求释放的上下文，生命周期错配在启动阶段暴露；阻塞与逐 action 异常包装移除，响应形状一致。异常与状态码见 [errors-and-observability.md](../../backend/errors-and-observability.md)，测试分层见 [testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 用 `async void` 写业务方法 | 异常无人观察，可能终止进程 | 返回 `Task`，事件处理器除外 |
| `.Result`/`.Wait()` 阻塞异步调用 | 线程池饥饿或死锁 | 全链路 `await` |
| 空 `catch` 或 `catch (Exception) { }` | 失败被静默吞掉 | 记录、包装或重抛，保留 `InnerException` |
| `throw ex;` 重抛 | 原始堆栈丢失 | 用 `throw;` 或 `ExceptionDispatchInfo` |
| 单例注入 Scoped 服务 | 生命周期错配，对象被提前释放 | 改工厂、单例或建 scope |
| 直接序列化 EF 实体 | 泄露字段、触发懒加载与循环引用 | 响应 DTO 白名单映射 |
| 每次请求新建 `HttpClient` | socket 耗尽 | `IHttpClientFactory` |
| K&R 大括号或 2 空格缩进 | `dotnet format` 整文件重排，评审噪声大 | Allman 加 4 空格 |
| `using` 写在命名空间内 | 同名命名空间解析随依赖漂移 | `using` 放文件顶部 |

## 核对清单

- [ ] SDK、目标框架、`LangVersion` 与 `Nullable` 在 `global.json`/`Directory.Build.props` 固定
- [ ] `dotnet format --verify-no-changes`、分析器与警告提升在 CI 阻断
- [ ] `.csproj` 边界与 `internal` 可见性合理，领域项目不引用基础设施
- [ ] 公共 API 可空注解完整，`!` 使用有理由，XML 文档齐全
- [ ] 异常基类含错误码与状态，`InnerException` 链保留，全局处理器统一输出
- [ ] 无 `async void`、`.Result`/`.Wait()`、`lock` 跨 `await`
- [ ] `CancellationToken` 全链路传递，DI 生命周期无捕获依赖
- [ ] 版本集中在 `Directory.Packages.props`，`.csproj` 不写版本，锁文件名为 `packages.lock.json`
- [ ] 日志经 `ILogger<T>` 输出，测试可在 CI 非交互运行
- [ ] 4 空格与 Allman 一致，行宽按 `.editorconfig` 统一，未按 65 列折行
- [ ] `using` 在命名空间外，使用文件作用域命名空间，未使用项已删除
- [ ] 公共成员有 XML 注释，废弃成员用 `[Obsolete]` 给出替代路径

## 边界与指针

- 语言索引与语言对照表归 [index.md](index.md)；跨语言命名、注释与公共接口总则归 [code-style/index.md](../index.md)。
- 通用格式基线归 [formatting-and-layout.md](../formatting-and-layout.md)；命名与可见性总则归 [naming-and-visibility.md](../naming-and-visibility.md)。
- 类型、不可变与空值的通用判断归 [types-and-design.md](../types-and-design.md)；注释、废弃与待办标记归 [comments-and-markers.md](../comments-and-markers.md)。
- 导入分组、文件组织与生成代码归 [modules-and-files.md](../modules-and-files.md)。
- .NET 项目树、分层与架构风格归 [structure/index.md](../../structure/index.md)、[architecture-hexagonal-onion-clean.md](../../structure/architecture-hexagonal-onion-clean.md) 与 [architecture-mvc-and-layers.md](../../structure/architecture-mvc-and-layers.md)。
- 错误分类、错误码、日志与追踪归 [errors-and-observability.md](../../backend/errors-and-observability.md)；契约、事务与幂等归 [backend/index.md](../../backend/index.md)。
- 测试分层、覆盖率口径与 flaky 治理归 [testing/index.md](../../testing/index.md)；依赖治理、密钥与发布归 [operations/index.md](../../operations/index.md)。
- 本册不重复目录树、API 契约、事务边界、测试策略与依赖治理，只写语言与框架写法。

## 落地参考（核验日期 2026-12-06）

- .NET 支持策略与 .NET 10 LTS：版本支持周期与补丁节奏。https://dotnet.microsoft.com/platform/support/policy/dotnet-core
- C# 版本历史与语言版本配置：C# 14、`LangVersion` 与目标框架的默认关系。https://learn.microsoft.com/dotnet/csharp/language-reference/configure-language-version
- 可空引用类型：注解、警告与迁移策略。https://learn.microsoft.com/dotnet/csharp/nullable-references
- System.Text.Json：Web 默认值、枚举转换、源生成与序列化选项。https://learn.microsoft.com/dotnet/standard/serialization/system-text-json/overview
- ASP.NET Core 依赖注入：lifetimes、scope 校验与捕获依赖。https://learn.microsoft.com/aspnet/core/fundamentals/dependency-injection
- 异步编程指南：`async void`、`Task.WhenAll`、`ConfigureAwait` 与取消。https://learn.microsoft.com/dotnet/csharp/asynchronous-programming/
- NuGet 集中包管理与锁文件：`Directory.Packages.props`、`packages.lock.json`。https://learn.microsoft.com/nuget/consume-packages/central-package-management
- xUnit 与 `WebApplicationFactory`：测试项目结构、内存宿主与并行集合。https://learn.microsoft.com/aspnet/core/test/integration-tests
- 未直验与基线说明：.NET 命名准则、dotnet format 与 xUnit 的细节未直验，按 SDK 与 Microsoft 文档复核；参考稿以 .NET 8/9 起，本册沿用 .NET 10 与 C# 14 基线；参考稿的 `.editorconfig` 示例用 CRLF 并允许 BOM，本册按 UTF-8 无 BOM、LF 统一。

版本以各项目 `global.json`、目标框架与 `packages.lock.json` 为准；框架与工具行为随 SDK 变化，生成前按锁定版本复核。
