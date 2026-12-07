# 命名与可见性

读入时机：新增类型、函数、常量、测试或布尔字段，定义公共接口，评审命名争议，处理导出面、兼容承诺或跨语言字段映射时。

## 适用范围

覆盖命名意图、同概念同词、类型与函数命名、常量与字面量、布尔与集合、缩写与 ID、单位、测试命名、最小可见性、公开面与兼容承诺。文件与目录命名归 [../structure/principles-and-naming.md](../structure/principles-and-naming.md)；各语言大小写与分隔符归 `languages/<语言>.md`；数据库、JSON 与 API 字段映射归 [language-mapping-and-anti-patterns.md](language-mapping-and-anti-patterns.md)；翻译键归 `../frontend/i18n-keys-and-resources.md`，CSS token 归 `../frontend/styles-and-tokens.md`。

## 规范

### 1. 命名先表达意图

命名的目标是让调用方不看实现就能判断“能不能用、有没有副作用、单位是什么”。同一概念在代码、接口、日志与文档里用同一个词，订单不再同时叫 order、purchase 与 deal（惯例）。

| 对象 | 约定（档位） | 判据 | 反例 |
|---|---|---|---|
| 类型 | 名词或名词短语，承载领域概念（推荐） | 不看实现能说出职责 | `Data`、`Info`、`Object` |
| 函数 | 动词或动宾短语，读与写可区分（推荐） | 调用点能看出有无副作用 | `process`、`handle`、`doIt` |
| 常量 | 具名，同一含义只写一处（必须） | 改一处即可改全部 | 散落的 `86400`、`"pending"` |
| 测试 | 名称写被测行为与条件（推荐） | 失败时无需打开用例即知预期 | `test1`、`testCreate2` |
| 布尔 | 肯定式，配 `is`、`has`、`can` 一类前缀（推荐） | 能直接读成判断句 | `notReady`、`isDisabled`、`noCache` |

### 2. 类型、函数与常量

- 类型用名词，不用动词；`OrderService`、`RetryPolicy` 比 `OrderManager`、`RetryHelper` 更容易判断职责。
- 函数用动词或动宾短语；读操作与写操作在名字上可区分，如 `findOrder` 与 `cancelOrder`。
- 返回布尔值的函数读成判断句；返回集合的函数用复数名词，不用 `getUserList` 这类把类型编进名字的写法。
- 常量替代魔法值；`0`、`1`、`-1` 在明确索引或计数场景可直接使用。
- 单位写进名字：超时用 `timeoutMs`，金额用 `amountCents`，字节数用 `sizeBytes`；单位靠注释说明时，调用方迟早会传错。
- 避免 `Manager`、`Helper`、`Util`、`Common` 结尾的容器类；它们通常说明职责没有定清，容易吸收互不相关的代码并成为循环依赖入口。改法是按能力命名，或把无归属代码拆回它真正服务的模块。

### 3. 布尔、集合与否定式

| 场景 | 约定（档位） | 说明 |
|---|---|---|
| 布尔字段/参数 | 肯定式，带 `is`、`has`、`can`、`should` 前缀（推荐） | `enabled: false` 比 `disabled: true` 更不容易写反 |
| 双重否定 | 禁止（必须） | `notDisabled`、`noCache` 在默认值与序列化处反复出错 |
| 布尔参数数量 | 超过两个改用枚举或选项对象（推荐，经验值（非标准）） | `f(true, false, true)` 无法阅读 |
| 集合命名 | 复数名词（推荐） | `users`、`items` 优于 `userList`、`userArray` |
| 映射/字典 | 表达内容而非类型（推荐） | `usersById` 优于 `userMap` |
| 空集合与缺失 | 用不同形状表达（推荐） | 空数组、空字符串与“没有值”不是同一种状态 |

### 4. 缩写、ID 与大小写

- 缩写按单词处理：`loadHttpUrl`、`customerId`，不写 `loadHTTPURL` 或 `customerID`（Google L3 与多数语言惯例）。
- 同一缩写在全仓保持同一种拼写；跨语言边界允许序列化层转换，业务代码不出现三种写法。
- 各语言的大小写与分隔符不同：类型多用 `UpperCamelCase`，函数与变量按语言用 `lowerCamelCase` 或 `snake_case`，常量按语言用 `UPPER_SNAKE` 或普通 `MixedCaps`。具体值归语言分册，本册不列完整矩阵。
- `ID` 在多数现代风格中写 `Id`；Java 生态若沿用 `ID`，在同一仓库保持一致，不跨模块混用。
- 文件与目录命名不归本册；测试文件命名与位置见 [modules-and-files.md](modules-and-files.md)。

### 5. 最小可见性与公开面

- 必须：默认最小可见，只有被跨模块使用的符号才进入公开面；公开即承诺，改名与删除按兼容性演进。
- 推荐：不为测试放宽可见性，用同包测试、接口或测试夹具替代把私有成员改成公开。
- 推荐：导出面集中在一处，避免散落的通配导出；新增公开符号在评审中说明用途与使用者。
- 推荐：公开 API 的名称、参数顺序与返回形状一旦发布，变更走弃用周期；具体版本策略归 `../backend/api-auth-and-versioning.md` 与 `../git/release-and-tags.md`。
- 可选：内部包用语言机制限制导入，如 Go 的 `internal/`、Java 的包私有、Rust 的 `pub(crate)`；具体写法归语言分册。

### 6. 命名与重构

- 重命名先看调用点，不只看定义；跨模块公开名先加别名或弃用层，再迁移调用方。
- 同一概念在数据库、JSON 与代码里可以有不同拼写，但映射只发生在边界层，业务代码只用一个名字。
- 测试名描述行为与条件，不描述实现步骤；参数化用例的名称包含输入特征与预期。
- 生成代码的命名由生成器决定，不手工改名；需要不同名称时改 schema 或模板。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 类型与函数命名 | 名词与动宾短语，避免 Manager/Helper 后缀（推荐） | 所有项目 | 现有公共接口、类清单 | 「命名描述职责，不留泛化后缀」 |
| 常量与魔法值 | 具名常量替代重复字面量（必须） | 有重复值或配置值 | 代码检索、配置项 | 「同一含义只写一处」 |
| 布尔命名 | 肯定式，超过两个参数改枚举（推荐） | 有布尔字段或参数 | 签名、配置项 | 「布尔用肯定式」 |
| 集合命名 | 复数名词，不把类型编进名字（推荐） | 有集合字段 | 类型定义、接口 | 「集合用复数名」 |
| 缩写与 ID | 按单词处理，全仓统一（推荐） | 有缩写或 ID 字段 | 现有 API、序列化配置 | 「缩写按单词大小写」 |
| 可见性 | 默认最小，公开即承诺（必须） | 库、跨模块引用 | 导出清单、版本记录 | 「只导出跨模块使用的符号」 |
| 公开面变更 | 弃用周期与兼容说明（推荐） | 已发布 API | 版本记录、调用方 | 「先弃用再删除」 |
| 边界命名 | 只在序列化/ORM 层映射（必须） | 跨语言或跨存储 | 契约、映射配置 | 「业务代码只用一个名字」 |

## 项目化示例

退款服务里同时存在 `OrderManager`、`PaymentHelper` 与 `RefundUtil`，调用方无法判断哪个类负责退款状态。

- 按能力拆为 `RefundService`、`PaymentGateway` 与 `RefundPolicy`；容器只做编排，不再吸收无关代码。
- 布尔字段 `disabled` 改为 `enabled`；默认值与序列化都按肯定式表达。
- 金额字段 `amount` 改为 `amountCents`，货币代码单独字段；调用方不再猜单位。
- 公开接口只导出 `RefundService` 与错误类型；内部实现留在包内，测试用同包访问。
- 数据库列 `created_at` 与 JSON `createdAt` 在序列化层映射，业务代码统一用 `createdAt`。

可观察结果：调用点能读出职责与副作用；布尔默认值不再写反；金额单位错误在评审中可直接发现；公开面变更能追到兼容承诺。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `OrderManager` 同时承接订单、支付与通知 | 改动影响无法判断，成为循环依赖入口 | 按能力拆分，容器只做编排 |
| 布尔写成 `disabled` 与 `notReady` | 双重否定与默认值处反复写反 | 改肯定式，超过两个用枚举 |
| 金额字段只写 `amount` | 调用方猜单位，精度错误进入账目 | 单位写进名字，按契约类型处理 |
| 集合叫 `userList`、`dataMap` | 类型一变名字就错 | 用复数名词或内容名 |
| 私有成员为了测试改成公开 | 公开面膨胀，兼容成本上升 | 同包测试、接口或夹具 |
| 同一概念在代码、JSON、数据库各叫一个词 | 映射渗透到业务层，字段漂移 | 边界层映射，业务代码统一 |
| 缩写写成 `customerID` 与 `loadHTTPURL` | 跨语言生成名称不一致 | 按单词处理，全仓统一 |

## 核对清单

- [ ] 类型、函数、常量与测试命名一致，同概念同词，无泛化后缀容器
- [ ] 布尔为肯定式，未堆叠成难以阅读的实参
- [ ] 集合用复数或内容名，没有把类型编进名字
- [ ] 缩写与 ID 全仓统一，跨语言边界只在映射层转换
- [ ] 单位写进名字，金额、时间、字节数没有歧义
- [ ] 公开面最小，公开符号有用途与使用者，测试未放宽可见性
- [ ] 公开 API 变更走弃用周期，有兼容说明
- [ ] 文件、目录、翻译键与 CSS token 命名已交给对应模块

## 边界与指针

- 文件、目录、包与模块命名归 [../structure/principles-and-naming.md](../structure/principles-and-naming.md)；本册只写符号命名与可见性。
- 各语言大小写、分隔符、私有机制与导出语法归 `languages/index.md` 与对应语言分册。
- 数据库列、JSON 字段与 API 字段的跨语言映射归 [language-mapping-and-anti-patterns.md](language-mapping-and-anti-patterns.md)。
- 公共 API 的契约、版本与兼容归 `../backend/api-auth-and-versioning.md`；本册只写名称与公开面。
- 翻译键归 `../frontend/i18n-keys-and-resources.md`；CSS token 归 `../frontend/styles-and-tokens.md`；组件 props 归 `../frontend/components-and-api.md`。
- 测试命名与文件位置归 [modules-and-files.md](modules-and-files.md)；测试分层归 `../testing/index.md`。

## 落地参考（核验日期 2026-12-06）

- PEP 8 的命名约定与可读性取向，https://peps.python.org/pep-0008/ 。
- Go Code Review Comments 与 Effective Go 对命名、缩写与包名的建议，https://go.dev/wiki/CodeReviewComments 、https://go.dev/doc/effective_go 。
- Google Java Style 对命名、常量与成员顺序的约束，https://google.github.io/styleguide/javaguide.html ；Google JavaScript/TypeScript 对缩写与 `ID` 的说明，https://google.github.io/styleguide/jsguide.html 。
- .NET 命名准则对 PascalCase、`_camelCase` 私有字段与 `I` 接口前缀的约定，https://learn.microsoft.com/dotnet/standard/design-guidelines/ 。
- Rust API Guidelines 对可预测命名与 getter 的建议，https://rust-lang.github.io/api-guidelines/ ；Swift API Design Guidelines 的命名原则标“未直验”，https://www.swift.org/documentation/api-design-guidelines/ 。
- 布尔参数超过两个改用选项对象、单位写进名字属惯例或经验值（非标准），按项目评审决定。
