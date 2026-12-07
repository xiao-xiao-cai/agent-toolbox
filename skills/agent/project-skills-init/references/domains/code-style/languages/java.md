# Java 与 Spring

读入时机：写或改 Java 代码、调整 Spring 注解与包结构、排查事务不生效或异步丢上下文；新建模块、升级 JDK 或 Spring Boot、确定 formatter 与静态检查入口；核对缩进与列宽、整理导入与文件结构、补公共 API 的 Javadoc、评审函数与类型设计时。

> 来源基线：无现行官方风格标准；Google Java Style、阿里巴巴 Java 开发手册、OpenJDK 社区参考（L3）。未直验：阿里具体版次、OpenJDK 参考正文。

## 适用范围

覆盖语言版本与编译目标、构建与工具链入口、格式与排版、包与模块可见性、命名、函数与类型设计、注释与文档、导入与文件组织、空值与 DTO 边界、异常体系、线程池与虚拟线程、配置绑定、日志、测试切片与 Spring 代理陷阱，只写语言与框架写法。

- 目录树、Maven 或 Gradle 多模块、Spring Boot 根包与 Modulith 机制归 [../../structure/stack-jvm.md](../../structure/stack-jvm.md)，本册不复制目录。
- 调用方可见的错误语义、状态码、日志字段与追踪归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)；事务边界归 [../../backend/domain-model-and-transactions.md](../../backend/domain-model-and-transactions.md)。
- 通用命名、注释与格式口径归 [../index.md](../index.md)；测试分层与门禁归 [../../testing/index.md](../../testing/index.md)。
- 依赖治理、私服、制品与发布归 [../../operations/index.md](../../operations/index.md)；语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 语言版本 | 21 LTS 或更高的 LTS（推荐） | 新模块、新服务 | `maven.compiler.release`、Gradle toolchain | 「源码按 Java 21 编译」 |
| 编译目标 | `release` 与部署 JRE 对齐（必须） | 所有模块 | 构建配置、镜像基础镜像、启动参数 | 「构建机与运行时都不低于 release」 |
| 运行时 | 容器固定 JRE 大版本与发行版（推荐） | 容器部署 | Dockerfile、`java -version` | 「运行镜像锁定 JRE 21」 |
| CI 入口 | 只用 wrapper（必须） | 仓库带 `mvnw` 或 `gradlew` | wrapper 文件、CI 步骤 | 「CI 执行 wrapper 的 verify 或 check」 |
| formatter | google-java-format 经 Spotless 或等价（推荐） | 多人协作 | 插件配置、`.editorconfig` | 「格式化与 import 顺序由 Spotless 统一」 |
| 静态检查 | Checkstyle、Error Prone、SpotBugs 按需启用（推荐） | 有存量质量要求 | 插件与规则集、CI 报告 | 「Error Prone 在编译期失败」 |
| 类型检查 | javac 加 JSpecify 注解与 NullAway（可选） | 公共库、大型服务 | 注解依赖、检查配置 | 「公共 API 标注 `@Nullable`」 |
| 锁定版本 | wrapper、插件、BOM 三处版本入库（必须） | 可复现构建 | wrapper properties、pluginManagement、BOM import | 「版本只从 BOM 与 wrapper 取」 |

- `javac --release N` 同时约束语言级别、字节码版本与可用平台 API，只设 `source` 与 `target` 拦不住新 API。构建机 JDK 高于 release 时，新 API 可能本机通过而 CI 或低版本运行时失败，以 CI 编译结果为准。
- JDK 21 交付虚拟线程（JEP 444），JDK 24 起 JEP 491 缓解 `synchronized` 造成的载体线程 pinning。Spring Boot 的 Java 基线与虚拟线程开关以项目锁定的 BOM 和官方系统要求为准，不按记忆填版本。
- 线程池队列长度按下游容量反推，排队上限超过「单实例 QPS × 允许排队秒数」即视为过大（经验值，非标准）。

## 格式与排版

Java 没有现行的官方风格标准：Oracle 1999 年的代码约定已停止维护，Google Java Style、阿里巴巴 Java 开发手册与 OpenJDK 社区风格参考都是 L3，项目只能择一。阿里 4 空格、120 列与 `if` 大括号等条款来自通行转述，OpenJDK 参考未见正文，这两项按未直验记录。

| 项 | Google 口径 | 阿里口径 | 落点 |
|---|---|---|---|
| 缩进 | 2 空格，禁 Tab | 4 空格，禁 Tab（未直验） | IDE、`.editorconfig`、Spotless |
| 列宽 | 100 | 120（未直验） | formatter 配置 |
| 花括号 | K&R，`{` 不换行 | K&R | 工具输出 |
| 空行 | 成员之间 1 个 | 同左 | formatter |

- 两套口径只能选一套写进配置：缩进、列宽、import 顺序与 CI 规则同源，规范文本、IDE 与 CI 任一不同都会互相打回。
- 续行相对所在行至少再缩进 4 空格，运算符置于行首；不使用水平对齐，列对齐在改动后必然失真。
- 空块可写成 `{}`，`catch` 块不允许为空；`if`、`for`、`while` 即使只有一条语句也带大括号（阿里口径，未直验）。
- 工具链条目默认 google-java-format 经 Spotless；选阿里 4 空格口径时改用 palantir-java-format 或 IDE 格式化，两者不并行。导入顺序由 Spotless 的 `importOrder` 统一，CI 跑 `spotless:check` 与 `checkstyle:check`。
- 源文件名 `UpperCamelCase.java`，与 public 类同名；包目录与包名一致，目录结构即包结构（语言机制）。
- 测试放 `src/test/java`，包结构镜像主代码，文件名为 `<被测类>Test.java`；集成测试用 `<场景>IT.java`（惯例）。
- 文件编码 UTF-8、无 BOM、行尾 LF、末尾保留换行。
- 格式口径与工具冲突的通用处理归 [formatting-and-layout.md](../formatting-and-layout.md)。

## 项目与模块

- 模块布局与包边界归 [../../structure/stack-jvm.md](../../structure/stack-jvm.md)，本册只写语言级可见性语义。
- 可见性由 `public`、包私有、`protected` 三级构成；包私有是模块内默认，`public` 即跨包契约，改签名前查调用方与二进制兼容性。
- JPMS 的 `module-info.java` 只在 `exports` 列出的包对外可见，类路径运行时不检查。
- 接口实现按技术限定命名（惯例），不建 `OrderService` 与 `OrderServiceImpl` 的空壳对；需要替换实现时先定义端口再给适配器。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 包 | 全小写、点分、域名倒序 | `com.example.order.app` |
| 类、记录、枚举 | `UpperCamelCase`，名词 | `OrderAppService`、`Money` |
| 方法 | `lowerCamelCase`，动词或判断词 | `placeOrder()`、`isEligible()` |
| 常量 | `UPPER_SNAKE_CASE` | `MAX_PAGE_SIZE` |
| 泛型 | 单大写字母或 `T` 加描述 | `T`、`TResult` |
| 异常 | `<场景>Exception` | `OrderStateException` |
| DTO | `<资源><动作>Request` 或 `Response` | `OrderCreateRequest` |
| 测试 | `<被测类>Test` 或 `<场景>IT` | `OrderAppServiceTest` |

- `Manager`、`Helper`、`Util`、`Impl` 不得作为唯一区分词，用技术或领域限定词替代。
- 布尔方法用 `is`、`has`、`can` 前缀，不用 `get` 加动词；缩写按单词处理，`Id` 不写成 `ID`，与既有 API 冲突时以对方为准。
- 公开类型与方法写 Javadoc，说明前置条件、可空性、副作用与抛出的异常；包私有与内部实现只在不显然处注释。

## 函数与类型设计

- 一个源文件恰好一个 public 顶层类，文件名与类名一致（语言强制）；包级私有辅助类可同文件，数量保持在一两个以内（惯例）。
- 成员顺序为静态常量 → 静态字段 → 实例字段 → 构造器 → 方法（Google 建议），重载方法相邻，不插在别的成员之间。
- 可见性最小化：能用 `private` 不用包级，能用包级不用 `public`；接口只暴露必要方法，实现类不泄露内部集合。
- 参数超过 4 个改用 Builder 或参数对象（经验值，非标准）；返回值为空时给空集合或空 `Optional`，不用 `null` 表示正常分支。
- 不可变优先：字段能 `final` 就 `final`，纯数据载体用 `record`，集合返回不可变视图或副本，构造器用 `Objects.requireNonNull` 校验不变量。
- 类型写完整参数：不写裸类型（`List` 而非 `List<String>`），不建泛型数组，生产者用 `? extends T`、消费者用 `? super T`。
- 组合优先于继承，继承层级控制在 2 层以内（经验值，非标准）；不用 `finalize()`，资源交给 try-with-resources 与 `AutoCloseable`。
- 引用类型默认可空，公共签名用 `@Nullable`、`@NonNull` 标注，空值判断与序列化写法见下一章。
- 类型与设计的通用判断归 [types-and-design.md](../types-and-design.md)。

## 类型、空值与序列化

- 引用类型默认可空，字段与参数用 `@Nullable`、`@NonNull` 表达；`Optional` 只作返回值，不作字段与参数。
- 集合返回空集合而非 null，`Map.get` 的缺失返回 null 需显式分支；`Objects.requireNonNull` 用于构造器与入口的快速失败。
- 金额用 `BigDecimal` 并固定 scale 与舍入模式，禁止 `double` 与 `float`；时间用 `java.time` 的 `Instant` 或 `OffsetDateTime`，不用 `Date` 与 `Calendar`。
- 泛型不写裸类型，不建泛型数组；生产者用 `? extends T`，消费者用 `? super T`，复杂通配符改为提取方法。
- 序列化边界用 record 或专用 DTO，Jackson 按访问器与 record 组件绑定；禁止实体直接出参，`@JsonInclude(NON_NULL)` 会改变契约，需与契约所有者确认。
- 枚举序列化固定为 `name()` 或 `@JsonValue`，时间统一 ISO-8601；未知字段的拒绝策略由绑定器显式配置，不依赖框架默认值；契约字段命名归 `../../backend/principles-and-layers.md`。

## 注释与文档

- 每个 public 类与成员写 Javadoc（`/** ... */`），摘要句以第三人称动词开头、首字母大写、句号结尾（Google）。
- 标签写全：`@param` 覆盖每个参数，`@return` 用于非 void 方法，`@throws` 覆盖每个受检异常；代码用 `{@code ...}`，链接用 `{@link ...}`，段落之间用 `<p>` 分隔。
- 公共 API 说明前置条件、可空性、副作用、线程安全与所有权；包私有与内部实现只在不显然处写注释。
- 废弃用 `@Deprecated` 加 `@deprecated` 说明替代方案与计划移除的版本；不用注释掉的代码代替删除。
- 待办标记带负责人或追踪号与原因（惯例），无主标记按技术债登记清理。
- 注释解释为什么，不复述代码；方法内的块注释与代码同缩进。
- 注释、废弃与待办标记的通用规则归 [comments-and-markers.md](../comments-and-markers.md)。

## 导入与文件组织

- 禁止通配符导入（`import java.util.*`）；静态导入只用于静态成员常量与方法，不整类导入。
- 分组顺序为静态导入 → 第三方 → `java.*` → `javax.*`，组间空一行，组内按 ASCII 排序；单条导入不换行，不用的导入删除，由 Spotless 与 Checkstyle 在 CI 校验。
- 文件顺序为许可证 → `package` → `import` → 唯一 public 顶层类；包与目录同名，测试放 `src/test/java` 并镜像包结构。
- 循环依赖在编译期可解，靠模块边界与 ArchUnit 拦截；模块间依赖单向，不引用其他模块的 `internal` 包。
- 生成代码放独立目录或专用模块，文件头加生成标记，排除格式检查与评审，只经生成器更新。
- 导入与文件组织的通用规则归 [modules-and-files.md](../modules-and-files.md)。

## 错误与异常

- 业务异常继承统一非受检基类，携带 `code`、HTTP 状态与 `retryable`；领域异常只表达不变量被违反，不依赖日志与 HTTP 类型。
- 原因链用 `super(message, cause)` 保留，禁止 `printStackTrace()`、空 catch 与以 `return null` 表示失败。
- 基础设施异常在边界按类型翻译，不泄漏 SQL、驱动栈与内部地址；状态码映射与记录点归 [../../backend/api-response-and-errors.md](../../backend/api-response-and-errors.md) 与 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)。
- 受检异常默认不用；与 Spring 的默认回滚规则保持一致，确需抛出时显式 `rollbackFor = Exception.class`，否则可能只写入一部分。
- 全局处理器用 `@RestControllerAdvice` 与 ProblemDetail，按类型映射；`@ExceptionHandler(Exception.class)` 只记录完整堆栈，响应体不含细节。
- 不用异常做正常流程控制，存在性与状态判断返回结果对象；失败语义与错误分类归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)。

## 并发、异步与资源

| 主题 | 陷阱 | 约定 |
|---|---|---|
| 线程池 | `Executors.newFixedThreadPool` 无界队列，`newCachedThreadPool` 无界线程 | 有界队列、明确拒绝策略、线程名前缀、`TaskDecorator` 传 MDC |
| 虚拟线程 | 池化虚拟线程、长持 `synchronized`、跑 CPU 密集任务 | 不池化，用 `Semaphore` 限并发，CPU 任务留在平台线程池 |
| `@Async` | 自调用绕过代理，返回 `void` 丢异常 | public、经代理、返回 `CompletableFuture` 并设超时与异常处理 |
| 共享状态 | `HashMap` 加自行加锁、静态 `Map` 当缓存 | `ConcurrentHashMap`、`Atomic*`，缓存用带容量与过期的组件 |
| 资源释放 | 借入连接或流被提前关闭、`AutoCloseable` 忘记关闭 | 自建资源用 try-with-resources，按初始化逆序关闭 |

- `spring.threads.virtual.enabled=true` 自 Boot 3.2 提供，开启后请求处理跑在虚拟线程上；该线程上不放 `ThreadLocal` 大对象。
- 请求线程内不等待自己提交到同一池的任务，避免池满死锁；`CompletableFuture` 显式指定执行器，不用默认 `ForkJoinPool`。
- 虚拟线程上的阻塞 IO 是设计目标，但 `synchronized` 在 JDK 21 会 pin 载体线程，升级到 JDK 24 前用 `ReentrantLock` 替代长临界区。

## 依赖与配置

- 版本由 Spring Boot BOM 或平台 BOM 对齐，不手写传递依赖版本；Maven 用 `maven-enforcer-plugin` 收敛冲突，Gradle 可用 version catalog。
- 清单为 `pom.xml` 或 `build.gradle(.kts)`；Maven 无原生锁文件，以 BOM 加固定版本近似锁定，Gradle 可开 dependency locking 生成 `gradle.lockfile`。
- 私服地址写在 `settings.xml` 或 `gradle.properties`；版本策略、锁定、私服与升级节奏归 [../../operations/dependencies-and-supply-chain.md](../../operations/dependencies-and-supply-chain.md)。
- 配置用 `@ConfigurationProperties` 加 `@Validated`，启动时 fail-fast，不用散落的 `@Value`；缺省值写在绑定对象里，不写在业务分支。
- 环境差异用 `application-<env>.yml` 覆盖，密钥与连接串只从环境变量注入；测试配置与生产配置分离，禁止测试指向生产端点。

## 日志

- 门面用 SLF4J，实现用 Logback；参数化占位符 `log.info("order {} {}", id, status)`，不拼接字符串，不先判级别再拼接。
- JSON 编码输出结构化日志；字段口径、级别与记录点归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)。
- MDC 在请求入口写入、出口清理；线程池与 `@Async` 用 `TaskDecorator` 复制上下文，虚拟线程不共享 MDC 时显式传递。
- 异常作为最后一个参数传给日志框架，由框架输出堆栈，不先转成字符串。

## 测试

- 单元测试用 JUnit 5、AssertJ 与 Mockito，不启动 Spring，构造器注入便于替换协作对象。
- 切片测试用 `@WebMvcTest`、`@DataJpaTest`、`@JsonTest`，只加载相关上下文；`@SpringBootTest` 数量受控，优先切片。
- 集成测试用 Testcontainers 起真实数据库与中间件，迁移脚本在测试启动时执行；测试数据库口径归 [../../testing/index.md](../../testing/index.md)。
- 时间与随机数注入 `Clock` 与 `RandomGenerator`，禁止直接调 `LocalDateTime.now()` 与 `new Random()`；时区固定为 UTC。
- `@Transactional` 测试默认回滚，会掩盖提交后才生效的事件、缓存与异步；关键路径用 `@Commit` 或容器直连验证。
- 异常断言校验类型与 `code`，不比较 message 全文；负例与正例同等重要，权限与并发冲突都要有用例。
- 覆盖率口径、flaky 治理与 CI 门禁归 [../../testing/index.md](../../testing/index.md)，本册只写框架写法。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| 同类内调用 `@Transactional` 方法，事务不生效 | 默认代理只拦截外部调用，自调用绕过 | 拆到另一 Bean，把事务放在对外方法 |
| 注解写在接口或非 public 方法上，事务不生效 | CGLIB 代理不覆盖 private 与 final，JDK 代理按接口匹配 | 注解写实现类的 public 方法 |
| 请求或响应直接绑定实体 | 批量赋值、懒加载代理序列化失败、字段过度暴露 | 接口层 DTO 白名单加显式映射 |
| `@Async` 方法由同类调用或返回 `void` | 未经代理，异步未发生；异常无处回传 | 独立 Bean，返回 `CompletableFuture` 并处理异常 |
| 配置绑定缺 `@Validated` | 非法配置在启动时通过 | 加校验注解，让启动失败 |
| `@Valid` 只写在顶层字段 | 嵌套对象与集合元素的约束不生效 | 嵌套字段与集合元素同样加 `@Valid` |
| `@Scheduled` 用默认单线程调度 | 长任务阻塞其他定时任务 | 显式配置调度线程池与任务超时 |

事务边界、`readOnly` 语义与传播级别归 [../../backend/domain-model-and-transactions.md](../../backend/domain-model-and-transactions.md)；本表只保留代理与注解等框架机制层面的现象。

## 项目化示例

场景（示意）：`OrderController.java` 的 `create` 直接返回 `OrderEntity`，折扣写入放在同类的 `settle()` 上并标注 `@Transactional`，自调用绕过代理。

修正形状：
- 控制器只做绑定与映射，返回 `OrderCreateResponse`，实体不出接口层。
- 事务移到外部 Bean 的 `OrderAppService.placeOrder()`，该 public 方法覆盖订单与折扣写入。
- CI 执行 `./mvnw -B verify`，`--release` 低于代码用到的平台 API 时在编译期失败。

可观察结果（示意）：响应字段由 DTO 白名单决定，实体字段与懒加载代理不再外泄；折扣与订单同事务提交，失败时整单回滚；版本漂移由 CI 拦住，不落到运行期。事务语义见 [../../backend/index.md](../../backend/index.md)，测试见 [../../testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 无界线程池承接请求 | 队列堆积，OOM 或雪崩 | 有界队列加拒绝策略 |
| 实体直接作请求体或响应体 | 批量赋值与过度暴露 | 专用 DTO 与显式映射 |
| 同类自调用事务方法 | 事务静默失效 | 拆 Bean 或改由外部调用 |
| 空 catch 或返回 null | 失败被当成正常数据 | 转换异常并保留原因链 |
| 静态 `Map` 当缓存 | 无过期、内存泄漏 | 带容量与过期的缓存组件 |
| 全量 `@SpringBootTest` | CI 变慢，反馈变迟 | 切片测试加少量集成测试 |
| 文档写 Google 风格，IDE 与 CI 用另一套 | 三方口径互相打回，最后没人遵守 | 规范、formatter 与 CI 规则取同一套 |
| 通配符导入图省事 | 命名冲突、依赖不可追溯 | 显式导入，由 IDE 与 CI 自动整理 |

## 核对清单

- [ ] 可见性按 `public`、包私有与 `protected` 分级，`module-info.java` 的 `exports` 与对外 API 一致
- [ ] 新代码按 `release` 编译，未误用高于 release 的平台 API
- [ ] 公共签名与空值注解一致，`Optional` 只作返回值
- [ ] DTO 与实体分离，响应字段白名单，嵌套校验带 `@Valid`
- [ ] 异常统一继承基类，`@RestControllerAdvice` 兜底，无空 catch
- [ ] 事务注解写在实现类 public 方法上，自调用已拆 Bean，`rollbackFor` 显式
- [ ] 线程池有界、有名字、传 MDC，虚拟线程不跑 CPU 密集任务
- [ ] 配置用 `@ConfigurationProperties` 加校验并在启动时失败
- [ ] 单测不启动 Spring，集成测试用容器化真实依赖
- [ ] 缩进与列宽在规范、IDE 与 CI 中是同一套（2 空格/100 或 4 空格/120），花括号与续行由工具输出
- [ ] 导入分组与排序固定，无通配符导入，静态导入只用于静态成员
- [ ] 公共类与成员有 Javadoc，`@Deprecated` 说明替代方案，待办标记带负责人

## 边界与指针

- 目录与模块布局、多模块 reactor、Modulith 机制归 [../../structure/stack-jvm.md](../../structure/stack-jvm.md)；本册只写语言级可见性。
- 错误分类、日志字段、追踪与指标归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)；事务、幂等与并发控制归 [../../backend/domain-model-and-transactions.md](../../backend/domain-model-and-transactions.md)。
- API 契约、状态码与版本归 [../../backend/index.md](../../backend/index.md)；测试分层、覆盖率与 flaky 归 [../../testing/index.md](../../testing/index.md)。
- 依赖治理、私服、SCA、制品与发布归 [../../operations/index.md](../../operations/index.md)；格式工具安装与平台配置同样归该册。
- 通用命名、注释与评审口径归 [../index.md](../index.md)；语言对照与选读顺序见 [index.md](index.md)。
- 格式与排版口径、工具冲突与例外归 [formatting-and-layout.md](../formatting-and-layout.md)；命名与可见性的通用判断归 [naming-and-visibility.md](../naming-and-visibility.md)；类型、空值与函数设计归 [types-and-design.md](../types-and-design.md)。
- 注释、废弃与待办标记归 [comments-and-markers.md](../comments-and-markers.md)；导入与文件组织归 [modules-and-files.md](../modules-and-files.md)。
- 受检异常的取舍以项目既有异常体系为准：本册取「默认非受检，确需抛出时显式声明并核对回滚」的写法，与参考文档「对外 API 用受检异常表达可恢复错误」的建议不同，项目择一后统一。

## 落地参考（核验日期 2026-12-06）

- Java SE 21 语言规范 §14.20.3：try-with-resources 的关闭顺序与抑制异常语义。https://docs.oracle.com/javase/specs/jls/se21/html/jls-14.html#jls-14.20.3
- JDK 21 `javac` 手册：`--release` 同时约束源码级别、目标字节码与平台 API。https://docs.oracle.com/en/java/javase/21/docs/specs/man/javac.html
- JEP 444 虚拟线程（JDK 21）；JEP 491（JDK 24）缓解 `synchronized` 的 pinning。https://openjdk.org/jeps/444 · https://openjdk.org/jeps/491
- Spring Framework 参考：声明式事务、代理语义与 `@Transactional` 设置。https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative.html
- Spring Boot 参考：`@ConfigurationProperties` 校验、虚拟线程开关与测试切片。https://docs.spring.io/spring-boot/reference/
- RFC 9457 Problem Details for HTTP APIs：错误响应字段与媒体类型。https://www.rfc-editor.org/rfc/rfc9457
- Google Java Style Guide：缩进 2 空格、列宽 100、导入分组与 Javadoc 要求，属 L3。https://google.github.io/styleguide/javaguide.html
- 阿里巴巴 Java 开发手册：4 空格、120 列、禁通配符导入与 `if` 大括号等条款来自通行转述，未直验。https://github.com/alibaba/p3c
- OpenJDK 风格参考：社区维护的 JDK 源码风格参考，非 Oracle 发布文档，未直验。https://cr.openjdk.org/~alundblad/styleguide/
- 版本变化：`spring.threads.virtual.enabled` 自 Boot 3.2 提供；Boot 4.x 的配置键与测试注解以对应版本文档复核。
