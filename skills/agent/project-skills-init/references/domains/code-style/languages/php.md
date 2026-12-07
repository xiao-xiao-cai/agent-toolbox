# PHP

读入时机：写或改 PHP 服务、库或脚本，核对 `composer.json`、`composer.lock`、PHP-CS-Fixer 与 PHPStan 配置；排查自动加载失败、异常链断裂、`declare(strict_types=1)` 缺失、Laravel 或 Symfony 配置缓存问题时。

> 来源基线：PER Coding Style 3.1（L2，现行；取代 PSR-12）、PSR-1/4（L2）；PHP-CS-Fixer、PHPStan（L4）。未直验：PSR-1/4、PSR-5、工具与框架细节。

## 适用范围

覆盖语言版本与运行时、PER 体系与 PSR 的效力关系、格式与排版、命名与可见性、类型与不可变设计、注释、PSR-4 导入与文件组织、异常、并发与资源、Composer 依赖与配置、日志、PHPUnit 测试、Laravel 与 Symfony 框架陷阱，只写语言与框架写法。

- 目录与源码根、Laravel 与 Symfony 默认布局归 [../../structure/index.md](../../structure/index.md)，本册不复制目录树。
- 调用方可见的错误语义、状态码、日志字段与追踪归 [../../backend/index.md](../../backend/index.md)；事务与幂等同归该册。
- 通用命名、类型、注释与导入口径归 [../index.md](../index.md)；测试分层与门禁归 [../../testing/index.md](../../testing/index.md)。
- 依赖治理、私服、安全审计与发布归 [../../operations/index.md](../../operations/index.md)；语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 语言版本 | 8.2 及以上（推荐），新项目取 8.3 或更高 | 新项目 | `composer.json` 的 `require.php`、CI 矩阵、镜像标签 | 「源码按 PHP 8.3 运行」 |
| 运行时 | 容器固定 PHP 小版本与扩展集（推荐） | 容器部署 | Dockerfile、`php -v`、`php -m` | 「运行镜像锁定 PHP 8.3 与扩展清单」 |
| 规范基线 | PER Coding Style 3.1（必须） | 所有项目 | 规范链接、仓库文档声明 | 「代码风格以 PER Coding Style 3.1 为基线」 |
| 依赖管理与锁 | Composer，`composer.lock` 入库（必须） | 所有项目 | `composer.json`、`composer.lock` | 「依赖由 Composer 安装，锁文件随仓库提交」 |
| 格式化 | PHP-CS-Fixer 加载 PER 规则集（推荐） | 多人协作 | `.php-cs-fixer.php`、CI 步骤 | 「格式化以 PHP-CS-Fixer 的 PER 规则集输出为准」 |
| 规范检查 | PHP_CodeSniffer 用 `PER` 标准（推荐），不用 `PSR12` 规则集 | 需要独立门禁 | `phpcs.xml`、CI 步骤 | 「规范检查按 PER 标准执行」 |
| 静态分析 | PHPStan（推荐，级别 6 及以上为经验值，非标准） | 公共库、核心服务 | `phpstan.neon`、基线文件 | 「PHPStan 在 CI 阻断，基线只降不升」 |
| 测试 | PHPUnit（推荐），Pest 只用于既有项目 | 所有项目 | `phpunit.xml`、`tests/` | 「测试入口固定为 PHPUnit」 |
| CI 入口 | 安装、格式、静态分析、测试四步（必须） | 有 CI | workflow 步骤与缓存 | 「安装依赖后依次跑四项检查」 |

- 规范基线为 PHP-FIG 发布的 **PER Coding Style 3.1**（L2 官方风格指南），页面原文写明「extends, expands and replaces PSR-12」；PSR-12 仍列在 PHP-FIG 的 Accepted 列表，新项目不再引用，存量代码只在新改动处迁移。
- PSR-1 的标签、编码与命名空间基础约定仍然有效，PER 建立在其之上；PSR-4 负责自动加载映射，运行期由 Composer 生成的加载器承担。
- PER 3.1 规定每级 4 个空格、行宽软限 120 并建议不超过 80，两个数字都是上游条款；项目配置写定唯一值后，以配置为唯一口径。
- `declare(strict_types=1)` 不属于 PER 的强制条款，是工程约定：按文件生效，只约束本文件的调用与返回，不改变内部函数的隐式转换。

## 格式与排版

格式基线由 PER 3.1 给出，执行由 PHP-CS-Fixer 承担；能由工具机械判定的规则不写进人工评审。

| 项目 | 规则 | 来源与效力 |
|---|---|---|
| 缩进 | 每级 4 个空格，禁止 Tab | PER 3.1（官方风格） |
| 行宽 | 软限 120，建议不超过 80，超出应拆分 | PER 3.1（官方风格） |
| 行尾 | 不留多余空白，每行以单个 LF 结束 | PER 3.1（官方风格） |
| 文件结尾 | 纯 PHP 文件省略结束标记 `?>` | PER 3.1（官方风格） |
| 编码 | UTF-8，无 BOM | PSR-1（未直验原文） |
| 关键字与类型 | 全小写，如 `true`、`null`、`int`、`function` | PER 3.1（官方风格） |
| 大括号 | 类与方法左括号独占一行，控制结构左括号与语句同行 | PER 3.1（官方风格） |
| 尾随逗号 | 多行参数、数组与 `match` 分支保留；单行列表不得有 | PER 3.1（官方风格） |
| 空行 | 方法之间空一行，同一逻辑段内不空行 | 惯例 |

- 纯 PHP 文件末尾的 `?>` 之后若混入空白或换行，包含该文件时会提前输出内容并触发「响应头已发送」错误；省略结束标记是 PER 的硬性要求，不是审美选择。
- 多行列表的尾随逗号让新增一项只产生一行 diff；单行列表加尾随逗号，会在后续追加参数时留下语法错误。
- 120 是软限：长条件、长三元表达式与长字符串拼接在 80 附近主动拆行，不靠关闭检查过关。
- 格式化冲突以 PHP-CS-Fixer 输出为准，评审不讨论空格与换行；通用排版口径归 [../formatting-and-layout.md](../formatting-and-layout.md)，工具基线与例外归 [../tooling-and-gates.md](../tooling-and-gates.md)。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 类、接口、trait、枚举 | `PascalCase`，名词 | `UserService`、`OrderState` |
| 方法 | `camelCase`，动词或判断词 | `findById()`、`isActive()` |
| 常量 | `UPPER_SNAKE_CASE` | `MAX_RETRY` |
| 属性与变量 | `camelCase`（PSR 未强制，属惯例） | `$retryCount` |
| 文件名 | 与类同名，`PascalCase.php` | `UserService.php` |
| 命名空间 | 与目录逐级对应 | `Acme\User` 对应 `src/User/` |
| 枚举成员 | `PascalCase` | `OrderState::Paid` |
| 测试类 | `<被测类>Test` | `UserServiceTest` |

- 命名大小写的基础约定来自 PSR-1（未直验原文）；PSR-4 把文件名与类名绑定，Linux 上大小写不符会让自动加载直接失败，Windows 本地往往能通过。
- 可见性顺序为 `public`、`protected`、`private`，属性默认 `private`；跨包协作面用接口表达，不用 `public` 属性代替访问器。
- 布尔方法用 `is`、`has`、`can` 前缀并返回 `bool`，不用 `get` 加动词，也不返回 `0`、`1` 或字符串。
- `Manager`、`Helper`、`Util` 不作为唯一区分词；需要说明职责时用领域词或技术词限定。
- 通用命名与可见性口径归 [../naming-and-visibility.md](../naming-and-visibility.md)。

## 函数与类型设计

- 公共方法标注参数与返回类型，包括 `?Type`、`void`、`never`；联合类型在边界收窄，内部函数不重复判断同一取值。
- 优先 `final` 类与 `readonly` 属性（8.1 及以上）；构造器属性提升（8.0 及以上）让依赖与不可变字段在同一处声明。
- 依赖通过构造器注入；不用全局变量、`static` 可变状态与服务定位器，测试替身从构造器替换。
- 参数超过 4 个改用 DTO 或参数对象（经验值，非标准）；布尔参数成组出现时改枚举，避免调用点读不出含义。
- 用枚举（8.1 及以上）替代字符串常量集；`match` 穷尽分支，兜底分支只用于兼容外部输入。
- 一个文件一个类，文件名与类名一致，满足 PSR-4 的查找规则；同文件内的辅助函数下沉为私有方法或独立类。
- 文件要么只声明类、函数与常量，要么只产生副作用，两种职责不混在同一文件。
- 失败语义用 `null` 加 `?Type` 表达并写明含义，不把 `false`、`null` 与空字符串混作三态。
- 金额用整数最小货币单位或 BCMath 的字符串运算，浮点数不参与金额计算；时间用 `DateTimeImmutable` 与显式时区，存储统一 UTC。
- 泛型由 PHPDoc 的 `@template` 表达并由 PHPStan 校验，运行期不做泛型检查，边界仍需显式验证元素类型。
- 通用类型与设计口径归 [../types-and-design.md](../types-and-design.md)。

## 注释与文档

- 公共 API 用 DocBlock（`/** */`）说明参数、返回与抛出的异常，`@param`、`@return`、`@throws` 与签名保持一致。
- DocBlock 的规范 PSR-5 仍为 Draft，不把 PHPDoc 写法称为官方标准；工具能解析并据此检查即可视为有效（未直验）。
- 注释解释为什么，不复述签名；「返回用户」这类注释删除，改写约束来源、兼容原因或性能取舍。
- 废弃用 `@deprecated` 注明替代方案与移除条件；弃用周期与迁移节奏归 [../../operations/index.md](../../operations/index.md)。
- 不用注释屏蔽大段代码，历史交给版本控制；临时关闭检查要写原因与恢复条件。
- 复杂正则、魔法常量、绕过框架默认值的位置必须注释说明原因，避免下一位修改者误以为冗余。
- 通用注释与标记口径归 [../comments-and-markers.md](../comments-and-markers.md)。

## 导入与文件组织

- 自动加载遵循 PSR-4（未直验原文）：命名空间与目录逐级对应，Composer 的 `autoload.psr-4` 是唯一映射来源。
- 文件头顺序为 `<?php`、文件 DocBlock、`declare(strict_types=1)`、`namespace`、类 `use`、函数与常量 `use`。
- `use` 按字母序排列，同类导入不写重复前缀；`use function` 与 `use const` 只在调用密集处使用，避免命名污染。
- 业务代码不用 `require`、`include` 手工加载，交给 Composer；脚本入口与模板文件才允许直接包含。
- 测试目录与源码目录镜像，命名空间与 `src/` 一致，文件名以 `Test.php` 结尾。
- 生成代码（ORM 代理、IDE 助手）放独立目录，并在格式检查与静态分析中排除，不手工修改。
- 配置文件与密钥不入库，`.env` 只放本地，`.env.example` 提供键名清单。
- 目录布局与源码根归 [../../structure/index.md](../../structure/index.md)；通用导入与文件组织口径归 [../modules-and-files.md](../modules-and-files.md)。

## 错误与异常

- 失败通过 `Throwable` 体系表达，不混用 `trigger_error`、返回 `false` 与异常三种信号。
- 禁用 `@` 抑制符，它把失败变成静默；读取可能缺失的键用 `??` 与显式判断。
- 禁用松散 `==`，比较一律 `===` 与 `!==`；`in_array`、`array_search` 传严格比较参数。
- 捕获具体异常类，`catch (Throwable $e)` 只出现在最外层入口；禁止空 `catch`，至少记录并重抛，或转为业务异常。
- 包装异常时传入上一异常（`new AppException('...', 0, $e)`），保留原因链与原始堆栈。
- 数据库访问用预处理语句或 ORM 绑定，不拼接 SQL；查询构造器同样不接受字符串插值。
- 业务异常继承统一基类并携带错误码；基础设施异常在边界翻译，不把 SQL、驱动信息与内部地址返回调用方。
- `finally` 只做资源归还与状态复位，不在其中 `return`，也不用新的异常覆盖原异常。
- 错误响应字段、状态码映射与记录点归 [../../backend/index.md](../../backend/index.md)；通用错误口径归 [../errors-and-concurrency.md](../errors-and-concurrency.md)。

## 并发、异步与资源

| 主题 | 陷阱 | 做法 |
|---|---|---|
| 请求模型 | FPM 每个请求重建运行时，静态属性不跨请求；常驻运行时才跨请求存活 | 常驻运行时中不把请求态数据放进静态属性，请求结束显式复位 |
| 阻塞 IO | 同步驱动占满 worker，后续请求排队 | 连接与超时显式配置，慢调用移到队列 |
| 队列任务 | 闭包任务不可序列化，重复投递时无幂等 | 用可序列化的任务类，写幂等键与重试上限 |
| 资源释放 | 异常路径上文件与连接泄漏 | `try/finally` 归还，或用支持自动关闭的对象 |
| 长任务 | CLI 与 FPM 的超时、内存上限不同 | 按执行环境显式配置，长任务拆批处理 |
| 并发写 | 无锁的读改写丢失更新 | 事务加行锁，或版本列做乐观锁 |

- PHP 本身没有常驻事件循环，异步能力来自扩展或常驻运行时（Swoole、RoadRunner、FrankenPHP 等）；引入前先确认阻塞调用是否都已换成异步驱动（各扩展语义未直验）。
- 请求内不等待自己提交到同一队列的任务完成，避免队列满时死锁；超时与重试上限按下游容量反推。
- 长驻运行时（队列 worker、常驻应用服务器）下静态属性、全局变量与连接必须显式复位，否则上一请求的数据会串到下一请求。
- 事务边界、幂等与并发控制归 [../../backend/index.md](../../backend/index.md)；通用并发口径归 [../errors-and-concurrency.md](../errors-and-concurrency.md)。

## 依赖与配置

- 依赖清单为 `composer.json`，锁文件为 `composer.lock` 且必须入库；CI 与生产都用 `composer install`，不用 `composer update`。
- 直接依赖写版本约束，间接依赖由锁文件固定；`composer.json` 与 `composer.lock` 在同一次提交内更新。
- 生产安装用 `--no-dev`，开发工具放 `require-dev`；自动加载优化按部署方式选择，开启后新增类需重建加载器。
- 私有包源写在 `repositories` 或全局 `auth.json`，凭证不入库；版本策略、安全审计与升级节奏归 [../../operations/index.md](../../operations/index.md)。
- 配置从环境变量读取并在启动时校验，缺失即失败；配置缓存之后，`config/` 之外读取环境变量的调用会拿到空值。
- 配置缓存与容器编译会改变运行期的解析顺序，上线前在目标环境完整走一遍，不只在本地开发环境验证。
- 密钥、数据库连接串与第三方令牌只从环境注入，`.env` 不入库，日志不打印配置对象。
- 框架配置入口与加载顺序归 [../../structure/index.md](../../structure/index.md)，本册只写读取方式与失败时机。

## 日志

- 用 PSR-3 的 `LoggerInterface`，类库依赖接口而非具体实现，实现由容器注入。
- 结构化上下文用第二个参数数组传入，键名稳定；异常对象放在约定键上，由处理器输出堆栈，不先转成字符串。
- 字段口径、级别与记录点归 [../../backend/index.md](../../backend/index.md)；采样、脱敏与留存归 [../../operations/index.md](../../operations/index.md)。
- 不记录密码、令牌、完整证件号与卡号；请求参数与请求体按字段白名单记录。
- 提交前清理 `var_dump`、`print_r` 与调试断点，由 lint 规则兜底，不靠人工复查。

## 测试

- PHPUnit 为测试入口（未直验文档细节），测试类以 `Test` 结尾并继承 `TestCase`，文件路径与被测类对应。
- 用例方法用 `test<行为>` 命名或 `#[Test]` 属性，名称描述行为与条件，不用编号。
- 结构按「准备、执行、断言」三段，一个用例一个行为；数据驱动用 `#[DataProvider]`，数据集命名写清条件。
- 不 mock 被测类本身，只 mock 协作者接口；`final` 类改为依赖接口或替换整类，不为测试放宽可见性。
- 断言校验状态码、错误码与字段路径，不比较整段文案；异常断言校验类型与消息关键片段。
- 外部依赖用 fake 或容器化的真实依赖，测试不连真实第三方与生产端点；时间用可注入的时钟。
- 用例不依赖执行顺序与共享可变状态；数据库用迁移加事务回滚，或每个用例独立数据集。
- 覆盖率口径、flaky 治理与 CI 门禁归 [../../testing/index.md](../../testing/index.md)；本册只写框架写法。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| 配置缓存后读环境变量得到空值 | 缓存只保留配置文件内解析出的结果 | 业务代码读配置访问器，环境变量只在配置文件中读一次 |
| 配置或路由缓存未重建 | 部署后新增的类与路由不生效 | 部署脚本按框架要求重建缓存，失败即中止发布 |
| 容器单例持有请求数据 | 单例在长驻进程与队列 worker 中跨请求存活 | 请求态数据用请求作用域绑定 |
| 自动加载在 Windows 通过、Linux 失败 | 文件系统大小写不敏感掩盖了命名不符 | 文件名与类名逐字一致，CI 跑在 Linux |
| 循环内触发懒加载查询 | 关联逐条加载，查询次数随行数放大 | 预加载关联，开发环境开启严格模式 |
| 批量赋值把请求字段写进模型 | 可写字段不受控，越权字段被填充 | 显式白名单，请求层先校验 |
| 事务失败后继续使用实体管理器 | 单元已关闭，后续操作抛异常 | 在边界重建，不在同一请求内继续使用 |
| 控制器直接返回实体 | 字段过度暴露，关联序列化成环 | 显式资源类或 DTO，字段白名单 |

上表只保留框架机制层面的现象；事务、幂等与 API 契约归 [../../backend/index.md](../../backend/index.md)。

## 项目化示例

场景（示意）：`UserService.php` 的 `find()` 用 `==` 比较入参，用 `@` 包住仓库调用，并在同一文件里定义一个辅助函数拼接查询条件。

修正形状：
- 比较改 `===`，入参在边界收窄为字符串，方法签名标注可空的返回类型。
- 仓库调用放进 `try/catch` 捕获具体的连接异常，记录入参与异常对象后包装为业务异常，并保留上一异常。
- 辅助函数移到独立的查询对象类，文件名与类名一致，交给 PSR-4 自动加载。

可观察结果（示意）：PHPStan 不再报类型与抑制符问题；连接失败时调用方拿到带原因链的业务异常；CI 在 Linux 上能跑通自动加载。错误语义见 [../../backend/index.md](../../backend/index.md)，测试分层见 [../../testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `==` 松散比较 | 类型混淆，`"1" == "01"` 成立 | 一律用 `===` |
| `@` 抑制符或关闭错误报告 | 故障被静默，日志无记录 | 显式判断加异常，保留错误报告级别 |
| 空 `catch` 块 | 失败被当成正常流程 | 记录、重抛或转为业务异常 |
| 纯 PHP 文件保留 `?>` | 多余输出导致响应头已发送 | 删除结束标记 |
| 一个文件多个类 | 自动加载找不到类 | 一类一文件，文件名与类名一致 |
| 缺 `declare(strict_types=1)` | 隐式类型转换掩盖调用错误 | 文件头声明严格类型 |
| 字符串拼接 SQL | 注入风险 | 预处理语句或 ORM 绑定 |
| 全局状态与单例 | 测试串扰，隐式依赖 | 构造器注入 |
| 业务代码直接读环境变量 | 配置缓存后取不到值 | 通过配置访问器读取 |

## 核对清单

- [ ] 新代码按 PER Coding Style 3.1 与 PER 规则集格式化，未把 PSR-12 写成现行基线
- [ ] 所有入库 PHP 文件带 `declare(strict_types=1)`，纯 PHP 文件无 `?>`，UTF-8 无 BOM
- [ ] 类名 `PascalCase`、方法 `camelCase`、常量 `UPPER_SNAKE_CASE`，文件名与类名逐字一致
- [ ] 每级缩进 4 个空格，多行列表有尾随逗号，类与方法左括号独占一行
- [ ] 无 `@` 抑制符、无松散 `==`、无空 `catch`
- [ ] 异常保留原因链，业务异常有基类与错误码
- [ ] 公共方法有参数与返回类型，金额与时间类型明确
- [ ] 依赖由 Composer 管理，`composer.lock` 入库，生产安装用 `--no-dev`
- [ ] 配置启动即校验，密钥不入库，日志不打印敏感字段
- [ ] 测试不连网、不依赖顺序，覆盖率口径与 CI 门禁已写明

## 边界与指针

- 目录与源码根、Laravel 与 Symfony 默认布局归 [../../structure/index.md](../../structure/index.md)；本册只写命名空间与文件映射。
- 错误分类、日志字段、追踪与指标归 [../../backend/index.md](../../backend/index.md)；事务、幂等与并发控制同归该册。
- 测试分层、覆盖率与 flaky 归 [../../testing/index.md](../../testing/index.md)；依赖治理、私服、审计与发布归 [../../operations/index.md](../../operations/index.md)。
- 通用命名、类型、注释、导入与错误口径归 [../index.md](../index.md) 及其子册；工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)。
- 语言对照与选读顺序见 [index.md](index.md)；本册只写 PHP 的写法与框架机制，不重复其他分册的框架细节。

## 落地参考（核验日期 2026-12-06）

- PHP-FIG PER Coding Style 3.1：4 空格缩进、行宽软限 120 与建议 80、纯 PHP 文件省略 `?>`，页面原文写明「extends, expands and replaces PSR-12」。https://www.php-fig.org/per/coding-style/ （已直验）
- PSR-1 基础编码规范：PHP 标签、编码与命名空间约定，状态仍为 Accepted。https://www.php-fig.org/psr/psr-1/ （未直验）
- PSR-12 扩展编码风格：状态页仍列 Accepted，但已被 PER 取代，新项目不用。https://www.php-fig.org/psr/psr-12/ （直验状态页）
- PSR-4 自动加载：命名空间与目录映射，Composer 的 `autoload.psr-4` 为实现方。https://www.php-fig.org/psr/psr-4/ （未直验）
- PSR-5 PHPDoc 标准：仍为 Draft，不作为官方强制要求。https://github.com/php-fig/fig-standards/blob/master/proposed/phpdoc.md （未直验）
- PHP-CS-Fixer 与 PHP_CodeSniffer 的 PER 规则集，版本以 Releases 为准。https://github.com/PHP-CS-Fixer/PHP-CS-Fixer · https://github.com/squizlabs/PHP_CodeSniffer （未直验）
- PHPStan 级别、基线与配置项，以官方文档为准。https://phpstan.org/config-reference （未直验）
- PHPUnit 的属性、数据提供器与断言写法。https://docs.phpunit.de/ （未直验）
- Composer 的锁文件、`--no-dev` 与自动加载优化。https://getcomposer.org/doc/ （未直验）
- Laravel 配置缓存与严格模式、Symfony 私有服务与容器编译，按对应版本文档复核。https://laravel.com/docs/configuration · https://symfony.com/doc/current/service_container.html （未直验）
- 版本变化：PER 3.1 已取代 PSR-12；PHP 新版本的枚举、属性提升与只读属性用法在生成前按锁定的 `require.php` 复核。
