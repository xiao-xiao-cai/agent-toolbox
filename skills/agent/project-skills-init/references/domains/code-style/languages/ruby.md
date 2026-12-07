# Ruby

读入时机：写或改 Ruby 服务、Rails 应用、脚本或 gem，核对 `.ruby-version`、`Gemfile`、`.rubocop.yml` 与测试入口；排查自动加载、`frozen_string_literal`、`rescue` 范围、`respond_to?` 判断与 RSpec 或 Minitest 组织问题时。

> 来源基线：无官方风格标准；RuboCop、Ruby Style Guide（L4，社区/工具默认）。未直验：Ruby Style Guide、RuboCop 默认配置、框架与工具文档。

## 适用范围

覆盖语言版本与运行时、无官方风格标准这一前提、格式与排版、命名与可见性、方法与数据设计、注释、`require` 与文件组织、异常、并发与资源、Bundler 依赖与配置、日志、RSpec 与 Minitest、Rails 与 Zeitwerk 陷阱，只写语言与框架写法。

- 目录与 Rails 默认布局、`app/` 与 `lib/` 的分层归 [../../structure/index.md](../../structure/index.md)，本册不复制目录树。
- 调用方可见的错误语义、日志字段与追踪归 [../../backend/index.md](../../backend/index.md)；事务、幂等与服务分层同归该册。
- 通用命名、类型、注释与导入口径归 [../index.md](../index.md)；测试分层与门禁归 [../../testing/index.md](../../testing/index.md)。
- 依赖治理、私服、安全审计与发布归 [../../operations/index.md](../../operations/index.md)；语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 语言版本 | 3.2 及以上（推荐），新项目取 3.3 或更高 | 新项目 | `.ruby-version`、`.tool-versions`、`Gemfile` 的 `ruby` 行 | 「源码按 Ruby 3.3 运行」 |
| 运行时 | 容器固定 MRI 小版本（推荐），其他实现只按项目既有选择 | 部署 | Dockerfile、`ruby -v` | 「运行镜像锁定 Ruby 3.3」 |
| 规范依据 | 无官方风格标准，以 RuboCop 配置加仓库显式声明为准（必须） | 所有项目 | `.rubocop.yml`、仓库文档 | 「无官方风格，格式以 RuboCop 配置为准」 |
| 依赖管理与锁 | Bundler，`Gemfile.lock` 入库（必须） | 所有项目 | `Gemfile`、`Gemfile.lock` | 「依赖由 Bundler 安装，锁文件随仓库提交」 |
| 格式化 | RuboCop（推荐），安全修正与人工复核分开 | 多人协作 | `.rubocop.yml`、CI 步骤 | 「格式由 RuboCop 统一，修正结果过测试」 |
| lint | RuboCop 加 `rubocop-performance`、`rubocop-rspec`（推荐） | 所有项目 | `.rubocop.yml` 的 `require` | 「规则集显式声明，不随版本默认漂移」 |
| 安全扫描 | Brakeman（Rails 项目推荐） | 有 Web 入口 | CI 步骤、忽略清单 | 「发布前无新增高危告警」 |
| 测试 | RSpec 或 Minitest，按项目既有选择（必须） | 所有项目 | `spec/` 或 `test/`、`Rakefile` | 「测试入口固定为一个框架」 |
| CI 入口 | 安装、lint、测试三步（必须） | 有 CI | workflow 步骤与缓存 | 「bundle 缓存按锁文件键控」 |

- Ruby 没有官方风格标准：核心团队未发布覆盖全量的风格文档，可执行的依据是 RuboCop 默认配置与社区维护的 Ruby Style Guide，两者均属 L4 社区事实标准；引用时写「社区惯例」或「工具默认」，不写「官方要求」。
- RuboCop 的 `Layout/LineLength` 默认上限为 120（未直验默认配置原文）；项目在 `.rubocop.yml` 写定唯一行宽后，以该值为唯一口径。
- `-a` 只做安全修正，`-A` 可能改变语义；自动修正结果必须过测试再提交，两者不在同一个 CI 步骤里混跑。
- 目标 Ruby 版本写进 `.rubocop.yml` 的 `TargetRubyVersion`，与 `.ruby-version` 和 `Gemfile` 保持一致，否则语法判断与运行时不一致。

## 格式与排版

Ruby 没有官方排版标准，下表条款的效力为工具默认与社区惯例，不是官方强制。

| 项目 | 规则 | 来源与效力 |
|---|---|---|
| 缩进 | 每级 2 个空格，禁止 Tab | 社区惯例 |
| 行宽 | RuboCop 默认 120（未直验默认配置） | 工具默认 |
| 分号 | 不写分号，一行一条语句 | 社区惯例 |
| `then` | 不用 `if x then`，改写换行或提前返回 | 社区惯例 |
| 块 | 单行用 `{ }`，多行用 `do ... end` | 社区惯例 |
| 方法链 | 超过 3 段换行，点号前置（经验值，非标准） | 社区惯例 |
| 空行 | 方法之间空一行，类体首尾不留空行 | 社区惯例 |
| 字符串 | 无插值用单引号（惯例，工具可配置） | 工具默认 |
| 文件首行 | `# frozen_string_literal: true` 由团队决定，推荐加入 | 社区推荐，非官方强制 |

- `{ }` 与 `do ... end` 的绑定优先级不同：`puts items.map { |item| item }` 与 `puts items.map do |item| ... end` 传给 `puts` 的对象不同，混用会产生静默错误。
- 字面量冻结由文件首行注释控制，只影响该文件；冻结后对字符串原地修改会报错，需要可变字符串时显式复制一份。
- 行宽取工具默认值，不是语言要求；优先在参数列表与链式调用处拆行，避免把条件表达式挤成多行嵌套。
- 格式化冲突以 RuboCop 输出为准，评审不讨论缩进与换行；配置与例外归 [../formatting-and-layout.md](../formatting-and-layout.md)，工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 类与模块 | `UpperCamelCase`，名词 | `UserService`、`Billing::Invoice` |
| 方法与变量 | `snake_case` | `find_by_id`、`retry_count` |
| 文件名 | `snake_case.rb`，与常量对应 | `lib/acme/user_service.rb` |
| 常量 | `UPPER_SNAKE_CASE` | `MAX_RETRY` |
| 谓词方法 | `?` 结尾，表达判断 | `valid?`、`empty?` |
| 破坏性方法 | `!` 结尾，修改接收者或抛异常 | `sort!`、`save!` |
| 实例变量 | `@snake_case` | `@repository` |
| 测试文件 | 与被测文件路径镜像，`_spec.rb` 或 `_test.rb` | `spec/acme/user_service_spec.rb` |

- `?` 与 `!` 是语义约定而非语法强制：`save` 返回 `false`，`save!` 抛异常；`sort` 返回新数组，`sort!` 就地修改。用错会让调用方误判副作用，`!` 也不应滥用为「重要」标记。
- 可见性为 `public`、`protected`、`private` 三种；`private` 之后定义的方法不带显式接收者，单个方法用 `private :name` 声明，`protected` 只在同类对象之间比较时使用。
- 常量路径即命名空间，Rails 下文件名与常量的对应关系由 Zeitwerk 强制；非 Rails 项目由 `require_relative` 的路径与目录结构决定。
- 布尔方法返回 `true` 或 `false`，需要「未知」时改方法名或返回显式对象，不用 `nil` 与 `false` 混作三态。
- 通用命名与可见性口径归 [../naming-and-visibility.md](../naming-and-visibility.md)。

## 函数与类型设计

- 方法短小，10 行以内（经验值，非标准），一个方法一个动作；控制流用 guard clause 提前返回，减少嵌套。
- 参数超过 3 个改用关键字参数或参数对象（经验值，非标准）；布尔参数成组出现时拆成两个方法或改用关键字参数组合。
- 优先组合与模块（mixin），继承层级超过两层时复核是否真的需要抽象；`include` 与 `prepend` 的选择按方法查找顺序确定，不靠猜测。
- 用 `attr_reader`、`attr_accessor` 显式声明访问器，不手写 getter；可变状态收敛到一处，减少跨方法赋值。
- 不用全局变量（`$var`）；脚本入口用方法参数与常量传递配置，需要共享状态时注入对象。
- 不用猴子补丁修改核心类或第三方类；确需扩展时用 refinements（作用域内生效）或自有包装类，风险与替代方案见下文框架陷阱。
- `method_missing` 必须同时实现 `respond_to_missing?`，否则 `respond_to?`、`case`、序列化与框架特性判断全部失效；能用 `define_method` 显式生成时优先显式生成。
- `nil` 判断用 `nil?` 与安全导航 `&.`，不用 `rescue NoMethodError` 兜底；`&.` 链过长说明对象关系需要收窄。
- 金额用 `BigDecimal` 或整数最小货币单位，`Float` 不参与金额计算；时间用带时区的对象，存储与传输统一 UTC。
- 结构化数据用 `Struct`、`Data`（3.2 及以上）或显式类，不用裸 `Hash` 充当领域对象。
- 通用类型与设计口径归 [../types-and-design.md](../types-and-design.md)。

## 注释与文档

- 公共 API 用 RDoc 或 YARD 注释说明参数、返回值与抛出的异常；YARD 不是官方标准，属社区惯例（未直验）。
- 注释解释为什么，不复述方法名；「返回用户」这类注释删除，改写约束来源、兼容原因与性能取舍。
- 复杂正则、魔法常量、性能取舍与绕过框架默认值的位置必须注释说明。
- 不用 `=begin` 与 `=end` 屏蔽代码，历史交给版本控制；临时关闭检查要写原因与恢复条件。
- 废弃方法在注释里写替代方案与移除版本，弃用期内保留转发实现；弃用节奏归 [../../operations/index.md](../../operations/index.md)。
- 通用注释与标记口径归 [../comments-and-markers.md](../comments-and-markers.md)。

## 导入与文件组织

- 项目内文件用 `require_relative`，gem 与标准库用 `require`，不依赖加载路径的隐式顺序（惯例）。
- Rails 项目遵循 Zeitwerk 约定：文件名与常量名逐字对应，`app/` 下的文件按目录自动加载，不手动 `require` 应用代码。
- gem 入口 `lib/<gem_name>.rb` 只做 require 聚合，实现放 `lib/<gem_name>/`；入口文件不做业务计算。
- 一个文件一个主要类或模块，嵌套用目录表达，`Acme::Billing` 对应 `acme/billing.rb`。
- 不在文件顶层执行有副作用的代码，脚本入口用 `if __FILE__ == $PROGRAM_NAME` 包裹，被 `require` 时不触发。
- Rails 的初始化器按单一职责拆分，不在其中做网络请求、数据库写入与远程配置拉取；加载顺序归 [../../structure/index.md](../../structure/index.md)。
- 测试放 `spec/`（RSpec）或 `test/`（Minitest），与被测代码路径镜像。
- 通用导入与文件组织口径归 [../modules-and-files.md](../modules-and-files.md)。

## 错误与异常

- 失败用异常表达，不用返回 `nil` 与 `false` 混合作信号；业务异常继承 `StandardError`，不继承 `Exception`。
- 禁用裸 `rescue`，它等价于捕获 `StandardError` 全族，把编程错误一并吞掉；必须指定异常类。
- 禁用 `rescue Exception`，它会捕获 `Interrupt`、`SystemExit` 与内存错误，让进程无法按预期终止。
- 禁止空 `rescue` 块，至少记录并重抛，或转换成带原因的领域异常。
- 重新抛出用裸 `raise` 保留原始回溯，不用 `raise e`；在 `rescue` 内包装时 Ruby 默认把当前异常记为原因，跨方法或需要指定原因时显式传 `cause:`。
- 资源清理用 `ensure` 或块式 API（`File.open` 带块自动关闭）；`ensure` 中不 `return`，避免覆盖原异常。
- `retry` 必须有次数上限与退避，只在可恢复的异常类型上重试，重试逻辑收敛到一处。
- 是否处理异常由边界决定：控制器与任务入口记录并转换，领域代码不构造 HTTP 响应类型。
- 错误分类、状态码与记录点归 [../../backend/index.md](../../backend/index.md)；通用错误口径归 [../errors-and-concurrency.md](../errors-and-concurrency.md)。

## 并发、异步与资源

| 主题 | 陷阱 | 做法 |
|---|---|---|
| 全局解释器锁 | 多线程不能并行执行 CPU 密集代码 | CPU 任务交给进程或作业队列 |
| 线程 | `Thread.new` 中的异常默认静默，线程泄漏 | 用 `join` 或 `value` 取值，异常处理写在块内 |
| 异步框架 | 调度器所在线程被阻塞，其他 Fiber 无法推进 | 用与调度器兼容的驱动（各框架语义未直验） |
| 连接池 | 池上限与线程数不匹配，请求互相等待 | 池容量与服务并发对齐，显式设置超时 |
| 事务 | 长事务持锁，块内做外部调用 | 事务只包数据库操作，外部调用移到事务外 |
| 资源释放 | 异常路径上文件与连接泄漏 | 块式 API 或 `ensure` |

- MRI 的全局解释器锁让多线程只对 IO 阻塞有效，CPU 密集任务用多进程或作业队列，不靠加线程数解决吞吐。
- 后台任务至少一次投递，重复执行是常态：写操作带幂等键或数据库唯一约束，副作用可重复（各队列库语义未直验）。
- 线程池与连接池的容量按下游承载反推，队列无限增长会在内存耗尽之前先把延迟拖垮（经验值，非标准）。
- 事务边界、幂等与并发控制归 [../../backend/index.md](../../backend/index.md)；通用并发口径归 [../errors-and-concurrency.md](../errors-and-concurrency.md)。

## 依赖与配置

- 依赖清单为 `Gemfile`，锁文件为 `Gemfile.lock` 且必须入库；CI 与生产都用 `bundle install`，不用 `bundle update`。
- 直接依赖写带上下界的版本约束，避免只有 `>=` 的开区间；`Gemfile` 与 `Gemfile.lock` 在同一次提交内更新。
- 分组用 `group :development, :test`，生产安装排除开发与测试分组；平台相关依赖的锁文件差异按团队约定处理。
- 私有源与凭证写进 Bundler 的本地配置，不入库；版本策略、许可证审计与升级节奏归 [../../operations/index.md](../../operations/index.md)。
- Rails 配置按环境分文件，业务配置用 `config_for` 或显式配置类读取，启动时校验，缺失即失败。
- 密钥用凭据文件或环境变量注入，`.env` 不入库；凭据主密钥单独分发，不随仓库走。
- 初始化器只做注册与装配，不连库、不发请求、不读取远端配置。

## 日志

- 用 `Rails.logger` 或标准库 `Logger`，类库接收传入的 logger，不直接引用全局 logger。
- 结构化字段用键值或 `tagged` 传递，不把键值拼进消息；字段口径、级别与记录点归 [../../backend/index.md](../../backend/index.md)。
- 异常用 `logger.error` 输出完整回溯（`full_message`），不先 `to_s` 只留一句消息。
- 不记录密码、令牌、完整卡号与证件号；Rails 用参数过滤配置，非 Rails 项目在记录点按白名单取值。
- 请求与后台任务的日志带可关联的请求标识或任务标识，采样与留存归 [../../operations/index.md](../../operations/index.md)。

## 测试

- RSpec 或 Minitest 二选一，不混用两套断言与桩风格；测试文件路径与被测文件镜像。
- `describe` 描述被测对象，`context` 描述条件，`it` 描述期望；一个 `it` 一个行为。
- 用 `let` 与 `subject` 延迟构造，避免 `before` 里堆状态；需要提前创建的用 `let!` 或显式工厂，不建类变量共享数据。
- 外部依赖用 stub 或 fake，测试不打真实网络；需要真实依赖时用容器或独立测试数据库。
- 断言校验返回值与副作用，不比较整段文案；异常断言校验类型与消息关键片段。
- 用例不依赖执行顺序与全局状态；数据库用事务包裹或截断，开启随机顺序以暴露耦合。
- 时间用可注入的时钟或时间旅行辅助方法，随机数固定种子，时区固定，避免本地差异。
- 覆盖率口径、flaky 治理与 CI 门禁归 [../../testing/index.md](../../testing/index.md)；本册只写框架写法。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| 自动加载报常量未定义 | 文件名与常量名的大小写或单复数不符 | 按约定重命名文件，不用手动 `require` 绕过 |
| 控制器堆业务逻辑 | 请求处理与领域逻辑耦合，难测试 | 抽到服务对象或模型，控制器只做参数与响应 |
| `method_missing` 未配 `respond_to_missing?` | `respond_to?` 与框架特性判断失效 | 成对实现，或改 `define_method` 显式生成 |
| 猴子补丁核心类或第三方类 | 升级或 gem 冲突时全局失效，排查成本高 | 用 refinements 或包装类，风险写进评审记录 |
| `rescue` 范围过宽 | 吞掉编程错误与中断信号 | 指定异常类，只捕获已知失败 |
| 回调里做外部调用 | 事务回滚后副作用已发生 | 副作用移到作业，事务提交后触发 |
| 循环内逐条查库 | 查询次数随行数放大 | 预加载关联，开发环境开启严格模式 |
| 初始化器读环境变量 | 预编译与部署阶段取值不一致 | 延迟到启动后读取，或改成显式配置 |

上表只保留框架机制层面的现象；事务、幂等与 API 契约归 [../../backend/index.md](../../backend/index.md)。

## 项目化示例

场景（示意）：`user_service.rb` 的 `find` 用裸 `rescue` 吞掉失败并返回 `nil`，`to_h` 上打了猴子补丁，`method_missing` 转发属性却没有 `respond_to_missing?`。

修正形状：
- 裸 `rescue` 改为捕获仓库的连接异常，记录入参后 `raise UserLookupError`，并用 `cause:` 保留原始异常。
- 猴子补丁改为服务对象里的显式映射方法，或改用 refinement 限定作用域。
- `method_missing` 同时实现 `respond_to_missing?`，或改为 `define_method` 显式生成读取器。

可观察结果（示意）：调用方能区分「未找到」与「连接失败」；`respond_to?` 与序列化库的判断一致；升级 Ruby 或 gem 时不再因核心类改动失效。错误语义见 [../../backend/index.md](../../backend/index.md)，测试分层见 [../../testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 裸 `rescue` | 吞掉全部 `StandardError`，故障静默 | 指定异常类 |
| `rescue Exception` | 捕获中断与退出信号，进程无法终止 | 只捕获 `StandardError` 子类 |
| 空 `rescue` 块 | 失败被当成正常流程 | 记录、重抛或转领域异常 |
| `raise e` | 回溯被替换，丢掉原始出错位置 | 用裸 `raise` 或传 `cause:` |
| 猴子补丁核心类 | 全局副作用，升级即冲突 | refinements 或包装类 |
| `method_missing` 无 `respond_to_missing?` | `respond_to?` 判断失效 | 成对实现 |
| 全局变量 `$var` | 隐式共享，测试串扰 | 常量或依赖注入 |
| `and` 与 `or` 替代 `&&` 与逻辑或 | 优先级极低，赋值与判断顺序出错 | 布尔运算用 `&&` 与逻辑或 |
| 视图里写业务逻辑 | 难测试、难复用 | 抽到 presenter 或服务对象 |

## 核对清单

- [ ] 格式以 RuboCop 输出为准，`.rubocop.yml` 入库，社区规则没有被写成官方要求
- [ ] 每级缩进 2 个空格，行宽取配置唯一值，`TargetRubyVersion` 与运行时一致
- [ ] 类名 `UpperCamelCase`，方法与文件名 `snake_case`，`?` 与 `!` 的语义与实现一致
- [ ] 文件首行的 `frozen_string_literal` 按团队决定统一，未逐文件漂移
- [ ] 无裸 `rescue`、无 `rescue Exception`、无空 `rescue`，重抛保留回溯
- [ ] 自定义异常继承 `StandardError`，包装时传 `cause`
- [ ] `method_missing` 与 `respond_to_missing?` 成对，无核心类猴子补丁
- [ ] 依赖由 Bundler 管理，`Gemfile.lock` 入库，生产安装排除开发与测试分组
- [ ] 配置启动即校验，密钥不入库，日志过滤敏感字段
- [ ] 测试不打真实网络、不依赖顺序，时间与随机数可注入
- [ ] Rails 项目文件名符合 Zeitwerk，初始化器无外部调用与副作用

## 边界与指针

- 目录与 Rails 默认布局、`app/` 与 `lib/` 分层归 [../../structure/index.md](../../structure/index.md)；本册只写常量路径与加载方式。
- 错误分类、日志字段、追踪与指标归 [../../backend/index.md](../../backend/index.md)；事务、幂等与并发控制同归该册。
- 测试分层、覆盖率与 flaky 归 [../../testing/index.md](../../testing/index.md)；依赖治理、私服、审计与发布归 [../../operations/index.md](../../operations/index.md)。
- 通用命名、类型、注释、导入与错误口径归 [../index.md](../index.md) 及其子册；工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)。
- 语言对照与选读顺序见 [index.md](index.md)；本册只写 Ruby 的写法与框架机制，不重复其他分册的框架细节。

## 落地参考（核验日期 2026-12-06）

- Ruby Style Guide（社区维护，RuboCop 载体）：2 空格、命名、块与 `?`、`!` 约定；仓库原文本次未取到。https://github.com/rubocop/ruby-style-guide （未直验）
- RuboCop 文档：`Layout/LineLength` 默认 120、`-a` 与 `-A` 的差异、`TargetRubyVersion`。https://docs.rubocop.org/ （未直验）
- Ruby 官方文档：异常层级、`ensure`、`Fiber` 与 `Data` 类。https://docs.ruby-lang.org/en/ （未直验）
- Bundler 文档：`Gemfile.lock`、部署模式与分组排除。https://bundler.io/docs.html （未直验）
- RSpec 文档：`describe`、`context`、`it` 与 `let`。https://rspec.info/ （未直验）
- Minitest 文档：断言与测试组织。https://docs.seattlerb.org/minitest/ （未直验）
- Rails 指南：Zeitwerk 自动加载、参数过滤与回调。https://guides.rubyonrails.org/ （未直验）
- Brakeman 静态安全扫描。https://brakemanscanner.org/ （未直验）
- 版本变化：Ruby 3.2 起提供 `Data` 类；`frozen_string_literal` 仍为社区推荐而非官方强制，生成前按 `.ruby-version` 与 `TargetRubyVersion` 复核。
