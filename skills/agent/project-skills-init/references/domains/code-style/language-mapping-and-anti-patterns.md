# 跨语言差异、映射与反模式

读入时机：多语言仓库统一规范、从一门语言迁移到另一门、定义 API/JSON/数据库字段映射、评审“把别处习惯搬过来”、选择新项目基线时。

## 适用范围

覆盖类型系统、错误模型、编译单元与工具成熟度四种差异，U1–U12 跨语言公约，数据库列/JSON 字段/语言字段的边界映射，十条共性反模式，语言特有误植索引，以及不同项目形态的基线选择。各语言语法、工具与默认值归 `languages/<语言>.md`；API 字段契约归 `../backend/index.md`；目录映射归 `../structure/index.md`；工具门禁归 [tooling-and-gates.md](tooling-and-gates.md)。

## 规范

### 1. 差异来自机制，不是审美

| 机制 | 差异 | 对规范的影响 |
|---|---|---|
| 类型系统 | 静态强类型可把不变量编码进类型；动态语言靠运行期校验 | 类型越强，风格规范越短；类型越弱，越依赖入口校验与测试 |
| 错误模型 | 异常、返回值、Result、错误码的控制流不同 | 不能把 Java 的异常规范搬进 Go，也不能把 Go 的 `if err` 搬进 Rust |
| 编译单元与包 | Java 包=目录=命名空间，Go 目录=包且循环依赖编译期报错，Python 模块=文件但包结构松散 | 文件组织与分层能否被编译器强制，取决于语言 |
| 工具成熟度 | `gofmt`、`rustfmt`、Black 接近唯一答案；`clang-format`、Prettier 可配置 | 工具即规范的语言少写格式条款；可配置工具必须提交配置 |

结论：跨语言规范先解释“为什么不同”，再给“边界怎么统一”。不把某门语言的惯用法当成普遍正确，也不为了统一而违反语言机制。

### 2. 跨语言统一公约

| 编号 | 公约 | 档位 | 说明与例外 |
|---|---|---|---|
| U1 | 格式化交给工具，人不参与 | 必须 | 每语言一个 formatter，CI 检查；例外在配置层 |
| U2 | 行宽按项目统一 100 | 推荐 | Python 需显式配置；已有 80 基线保留 |
| U3 | 缩进跟随语言工具链默认值，不跨语言统一 | 必须 | Go 用 Tab、C# 用 4 空格、JS 用 2 空格 |
| U4 | 命名跟随语言惯例，跨语言边界统一映射 | 必须 | 禁止把 `MAX_RETRY` 写进 Go，或把 `user_name` 写进 Java 字段 |
| U5 | 公共 API 必须有文档注释 | 推荐 | 工具能检查的导出注释进 lint；私有实现只写 why |
| U6 | 注释解释 why，不解释 what | 推荐 | 代码能表达的不要用注释重复 |
| U7 | 禁止通配符导入与隐式全局 | 必须 | 例外仅预导入集合或测试夹具，并说明 |
| U8 | 错误不得被静默丢弃 | 必须 | 捕获后必须处理、包装上报或显式记录 |
| U9 | 禁止注释掉的代码 | 必须 | 历史由版本控制保留 |
| U10 | 测试与实现同 PR，命名描述行为 | 推荐 | 覆盖率阈值由项目定，变更必须有测试 |
| U11 | 禁止魔法值 | 推荐 | 具名常量或配置项；`0/1/-1` 与明确索引除外 |
| U12 | 生成代码隔离并标注 | 必须 | 独立目录、文件头标记、排除评审与格式检查 |

U 系列是跨语言公约，不替代语言规则；与语言机制冲突时以语言机制为准，并在项目规范中记录例外。

### 3. 边界命名映射

| 场景 | 约定 | 示例 |
|---|---|---|
| 数据库列 | `snake_case` | `created_at`、`total_amount_cents` |
| JSON / HTTP 字段 | `camelCase` 或全站统一 `snake_case`，二选一 | `createdAt` |
| Java/C#/Kotlin/TS 字段 | 跟随 JSON 名，序列化注解处理差异 | `createdAt` |
| Python/Go/Rust 字段 | `snake_case`，序列化时转换 | `created_at` ↔ `createdAt` |
| 枚举值 | 语言支持时 `UPPER_SNAKE`，否则 `PascalCase` | `STATUS_ACTIVE` |
| 布尔字段 | 肯定式，跨语言同名 | `isActive` |
| 金额 | 整数分或十进制定点，字段名带单位 | `amountCents` |
| 时间 | 带偏移的时间点，字段名区分时间与日期 | `createdAt`、`dueDate` |

映射只允许发生在边界层：序列化、ORM、API 网关。业务代码只用一个名字；同一字段在数据库、JSON 与代码里出现三种拼写时，映射不能渗透到领域层。

### 4. 十条共性反模式

| # | 反模式 | 典型表现 | 检测手段 |
|---|---|---|---|
| 1 | 魔法值 | `if status == 3`、`timeout = 86400` | lint 规则、评审 |
| 2 | 深层嵌套 | `if` 套五层 | 圈复杂度、认知复杂度 |
| 3 | 超长函数 | 300 行的 `handleRequest` | 函数长度规则、评审 |
| 4 | 布尔参数 | `create(true, false, true)` | 评审，改选项对象或枚举 |
| 5 | 注释掉的代码 | 大段旧实现 | 评审，删除并交给版本控制 |
| 6 | 吞异常 | 空捕获、丢弃错误返回值 | error 级 lint |
| 7 | 可变全局状态 | 模块级可变缓存 | 评审与架构约束 |
| 8 | 复制粘贴 | 三处相同逻辑 | 重复率检测 |
| 9 | 命名泄漏实现 | `userList`、`dataMap`、`strName` | 命名评审 |
| 10 | 过时注释 | 注释与代码矛盾 | 评审与文档检查 |

### 5. 语言特有误植索引

| 语言 | 常见误植 | 正确方向 |
|---|---|---|
| Python | 把 Java 的 getter/setter 搬进来；用 `assert` 做生产校验 | 属性与 `@property`；显式校验与异常 |
| JavaScript/TypeScript | 把 Java 的 `I` 接口前缀、`any` 泛用、默认导出混用 | 无 `I` 前缀、具体类型、统一导出风格 |
| Java | 把 Go 的短名与全小写包名搬进来；忽略受检异常 | 按 Java 命名与异常模型 |
| Go | 把 Java 的异常与全大写常量搬进来；用 `panic` 代替错误 | `error` 返回值、MixedCaps、常量无全大写 |
| Rust | 用 `clone()` 消除借用检查；到处 `unwrap()` | 借用与所有权、`Result` 与 `?` |
| C/C++ | 把 Java 的异常与 GC 习惯搬进来；混用两套 `clang-format` 基线 | RAII/清理跳转、单一格式基线 |
| C# | 把 Java 的 `camelCase` 方法名搬进来；用 `.Result` 阻塞异步 | PascalCase 方法、`async`/`await` |
| Kotlin | 把 Java 的 `!` 平台类型、`get` 前缀搬进来；滥用 `!!` | 空安全、属性、`val` 优先 |
| Swift | 把 Java 的 `get` 前缀、全大写常量搬进来；用 `!` 强解包 | API 命名指南、lowerCamelCase、Optional |
| PHP | 继续用 PSR-12；用 `@` 抑制错误；松散比较 | PER 3.1、异常、严格比较 |
| Ruby | 把 Java 的接口与 getter 搬进来；用裸 `rescue` | 模块与 `attr_reader`、具体异常 |
| Shell | 用 Python/Java 的结构化错误处理；变量不加引号 | 先判断该不该用 Shell；引用与退出码 |
| SQL | 把 ORM 的链式思维写成隐式连接；关键字与标识符混用大小写 | 显式 JOIN、统一大小写与方言 |
| HTML/CSS/config | 把设计 token 写进语言规范；JSON 加注释；YAML 用 Tab | 设计系统归前端；遵守语法约束 |

### 6. 基线选择

| 场景 | 推荐基线 | 理由 |
|---|---|---|
| 新 Python 项目 | PEP 8 + Ruff format + Ruff lint + mypy/pyright | L2 官方 + L4 工具，口径清楚 |
| 新 Java 项目（国内团队） | 阿里巴巴 Java 开发手册 + Spotless(google-java-format) | 4 空格与 IDE 默认一致，但 formatter 必须同宽 |
| 新 Java 项目（外企/开源） | Google Java Style + google-java-format | 规范与工具同源 |
| 新 Go 项目 | `gofmt` + `goimports` + `staticcheck` | 工具即规范，不做额外选择 |
| 新 Rust 项目 | `rustfmt` 默认 + Clippy `-D warnings` | 默认即官方风格参考 |
| 新 TS 前端 | Prettier + ESLint flat config + typescript-eslint | 社区事实标准，不手写格式规则 |
| 新 C++ 项目 | Google 或 LLVM 择一，`clang-format` 固化 | 两套都自洽，混用是灾难 |
| 嵌入式 C | MISRA C（如行业要求）+ clang-format + 静态分析 | MISRA 是合规要求，不是风格偏好 |
| 存量多语言 monorepo | 各语言工具链默认值 + 统一行宽 100 + EditorConfig | 不制造跨语言格式迁移成本 |
| 外包/多团队协作 | 只强制 U1/U7/U8/U9/U12，其余推荐 | 强制项越少，执行率越高 |

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 跨语言统一范围 | 只统一行宽、编码、导入禁令与错误不吞（推荐） | 多语言仓库 | 现有配置、语言清单 | 「缩进跟随语言，行宽统一 100」 |
| 语言基线 | 每语言选一套 L2 或 L3 + 工具（必须） | 新项目或迁移 | 技术选型、工具配置 | 「<语言> 采用 <基线>」 |
| 边界命名 | DB/JSON/代码只在边界映射（必须） | 跨语言接口 | 契约、ORM、序列化配置 | 「边界转换，业务一个名字」 |
| 通配符导入 | 全语言禁止（必须） | 所有项目 | lint 规则、代码检索 | 「禁止 `import *`」 |
| 错误静默 | 全语言禁止（必须） | 所有项目 | 错误处理、lint | 「捕获后必须处理」 |
| 生成代码 | 隔离并标注（必须） | 有代码生成 | 生成器、目录标记 | 「生成目录排除评审与格式检查」 |
| 语言迁移 | 先改机制，再改风格（推荐） | 从一门语言迁到另一门 | 迁移计划、评审记录 | 「先按目标语言机制重写，再套格式」 |
| 项目基线 | 按团队工具链与合规要求选（推荐） | 新项目 | 团队技能、CI、合规 | 「基线选择记录进选型表」 |

## 项目化示例

多语言 monorepo，Go 服务、Python 数据任务、TypeScript 前端共享订单字段：

- 数据库列 `created_at`、`total_amount_cents`；JSON 字段 `createdAt`、`totalAmountCents`；Go 结构体 `CreatedAt`、`TotalAmountCents`；Python 字段 `created_at`、`total_amount_cents`；TypeScript 字段 `createdAt`、`totalAmountCents`。转换只在序列化层。
- 三语言都禁止通配符导入与空捕获；行宽统一 100，缩进各自跟随工具。
- Go 用 `gofmt`，Python 用 Ruff format，TS 用 Prettier；ESLint 不做格式。
- 生成的 API 客户端放独立目录，文件头有生成标记，三语言都排除格式检查。
- 从 Java 迁到 Go 的开发者先读 Go 分册的“误植”表，不在 Go 里用 `panic` 代替错误。

可观察结果：同一字段在日志与接口中只有一个业务名；跨语言评审引用同一套 U 公约；语言迁移不再把旧习惯带进新代码。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 要求所有语言缩进 4 空格 | 与 Go、JS 工具链冲突 | 缩进跟随语言 |
| 把 Go 的 `if err != nil` 搬进 Rust | 与 `Result`/`?` 冲突，代码别扭 | 按目标语言错误模型重写 |
| 字段在 DB、JSON、代码各叫一个名字 | 映射渗透到业务层，字段漂移 | 只在边界映射 |
| 为了统一禁止所有默认导出 | 与现有生态冲突，改造量大 | 同仓库统一，按生态决定 |
| 把 MISRA 当风格规范 | 合规要求与可读性偏好混淆 | 分开写合规与风格 |
| 覆盖率必须 80% | 为凑数写无断言测试 | 覆盖率归测试模块，按风险定 |
| 生成代码参与格式检查 | 噪声淹没真问题，抑制越来越多 | 按路径排除 |

## 核对清单

- [ ] 跨语言公约只覆盖真正可统一的维度，没有强行统一缩进与花括号
- [ ] 每门语言选了唯一基线，formatter 与规范同源
- [ ] DB/JSON/代码字段只在边界映射，业务代码一个名字
- [ ] 通配符导入、空捕获、注释掉的代码在全语言被禁止
- [ ] 语言迁移先改机制，再改风格
- [ ] 语言特有误植已在对应分册或项目规范中列出
- [ ] 生成代码隔离并标注，不参与评审与格式检查
- [ ] 项目基线选择有工具链、团队与合规依据，并记入选型表

## 边界与指针

- 各语言语法、工具命令、默认值与未直验项归 `languages/index.md` 与对应语言分册；本册只给跨语言判断。
- API 字段、错误码、版本与兼容归 `../backend/index.md`；本册只给边界命名映射。
- 目录、包布局与依赖方向归 `../structure/index.md`；本册不画目录树。
- 工具选择、配置归属与门禁归 [tooling-and-gates.md](tooling-and-gates.md)。
- 项目证据、画像与规则压缩归 `../../scouting.md` 与 `../../adaptation.md`；本册只给基线选项。
- 评审分级与阻塞归 `../review/code-review.md`。

## 落地参考（核验日期 2026-12-06）

- ECMA-262 与 TypeScript 类型系统，https://tc39.es/ecma262/ 、https://www.typescriptlang.org/docs/ ；Go 错误与并发，https://go.dev/doc/effective_go ；Rust 所有权与 `Result`，https://doc.rust-lang.org/book/ 。
- PEP 8 的命名与导入，https://peps.python.org/pep-0008/ ；Google Java Style，https://google.github.io/styleguide/javaguide.html ；.NET 命名准则，https://learn.microsoft.com/dotnet/standard/design-guidelines/ 。
- C++ Core Guidelines，https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines ；Linux 内核 CodingStyle，https://www.kernel.org/doc/html/latest/process/coding-style.html 。
- PHP-FIG PER Coding Style 3.1，https://www.php-fig.org/per/coding-style/ ；Ruby Style Guide 标“未直验”，https://github.com/rubocop/ruby-style-guide ；Swift API Design Guidelines 标“未直验”，https://www.swift.org/documentation/api-design-guidelines/ 。
- SQLFluff 方言与规则，https://docs.sqlfluff.com/ ；Google HTML/CSS Style，https://google.github.io/styleguide/htmlcssguide.html ；RFC 8259，https://www.rfc-editor.org/rfc/rfc8259 。
- U 公约、边界映射与基线选择属跨语言工程约定；行宽 100、覆盖率和函数阈值为经验值（非标准）或项目决定。
