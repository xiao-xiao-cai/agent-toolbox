# 垂直切片与 CQRS

读入时机：项目按用例切片、评估 VSA 门槛、局部使用 CQRS，或要把命令与查询路径分开时。

## 适用范围

覆盖垂直切片架构（VSA）的三条立论、唯一规则与三条实践、切片目录与用例命名、与按 feature 分目录的区别、`min-clean` 单项目形态、团队门槛、CQRS 的原始定义与三种目录形态、L1–L4 成本、VSA 与 CQRS 的关系、优缺点与常见错误。MVC 与分层归 [architecture-mvc-and-layers.md](architecture-mvc-and-layers.md)；六边形、洋葱、整洁与依赖规则归 [architecture-hexagonal-onion-clean.md](architecture-hexagonal-onion-clean.md)；DDD 与限界上下文归 `architecture-ddd-and-modularity.md`。事件驱动、消息队列与 CDC 的机制归 `../backend/events-and-async.md`，平台与运维归 `../operations/observability-platform.md`，本页只写目录与分层选择。

## 规范

### 1. VSA 的三条立论

| 立论 | 现象 | 对目录的含义 |
|---|---|---|
| 分层只适配少数请求 | 多数请求是「取数据并展示」，跨层抽象只对少数复杂请求成立 | 不必要求所有请求走同一套层 |
| 过度抽象与 mock | 「Controller 必须调 Service，Service 必须用 Repository」的链条本身是成本 | 切片内不强制接口，按需要再抽 |
| 变更沿层被拆散 | 加一个功能要改 UI、模型、校验，变更天然是纵向的 | 一个用例的改动应收在一个目录 |

### 2. 唯一规则与三条实践

> "Minimize coupling between slices, and maximize coupling in a slice." —— Jimmy Bogard, *Vertical Slice Architecture*

两个文件如果总是一起改，就该在同一个切片里；如果分属两个切片，就不该共享代码。

| 实践 | 含义 | 目录后果 |
|---|---|---|
| 取消跨切片共享抽象 | 不建 `Repositories/`、`Services/`、`Controllers/` 这类跨切片层 | 没有全应用共享的抽象层 |
| 每片自选实现 | 每个切片决定如何完成请求：事务脚本、聚合、存储过程、HTTP 调用 | 目录内文件形态可以不同 |
| 领域模式不做全应用统一选择 | 从简单开始，出现坏味道再演化 | 不预先为所有切片选定领域模式 |

第三条最容易被误读：VSA 不是「不要领域模型」，而是「不要预先为全应用选定一种领域模式」。

### 3. 切片目录与用例命名

推导，非官方（按 Bogard 的 .NET / MediatR 描述整理）：

```text
Features/Orders/
├── PlaceOrder/
│   ├── PlaceOrderCommand.cs
│   ├── PlaceOrderHandler.cs
│   └── PlaceOrderEndpoint.cs
└── GetOrderSummary/
    ├── GetOrderSummaryQuery.cs
    └── OrderSummaryHandler.cs
```

- `Orders/` 是**可选的分组**（按业务域粗分），真正的切片是 `PlaceOrder/`；切片目录名用**用例名**（动词短语），不用技术名。
- 没有 `Repositories/`、`Services/`、`Controllers/` 这类跨切片目录；每片可自选持久化方式。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 切片粒度 | 一个请求或一个用例一个切片（推荐） | 请求形态差异明显 | 路由表、handler 清单 | 「`PlaceOrder/` 放该请求的全部关注点」 |
| 命名 | 用例名，动词短语；不用 `Handlers/`、`CreateHandler/`（推荐） | 所有切片 | 目录清单 | 「目录名回答系统能做什么」 |
| 共享层 | 不建跨切片共享层；确需共享时收窄为契约与基础类型（推荐） | 出现重复 | `shared/` 内容 | 「共享目录只放契约，业务代码回切片」 |
| 持久化 | 每片自选，不要求全应用统一（可选） | 请求差异大 | 数据访问代码分布 | 「简单请求用查询，复杂请求用聚合」 |

### 4. 与按 feature 分目录的区别

| 维度 | 按 feature 分目录（NestJS / 前端） | 垂直切片（VSA） |
|---|---|---|
| 切分粒度 | 领域对象（`cats/`、`orders/`） | 单个请求或用例（`PlaceOrder/`） |
| 片内是否分层 | 是（controller + service + dto） | 否（handler 直接干完） |
| 跨片共享 | 允许（`exports`、shared module） | 尽量禁止 |

### 5. `min-clean`：单项目 + 切片 + 强制边界

模板（ardalis `min-clean`）：单项目，`Features/` 按切片，`Core/` 放少量共享领域类型，`Infrastructure/` 放适配器，用 NsDepCop 守住 `Core` 不被 `Features` 引用。它证明整洁架构的依赖规则与垂直切片不冲突：单项目、按切片、静态分析守边界，同时得到两边的主要收益；定位 MVP 与小型应用。

### 6. 团队门槛与适用条件

Bogard 明说这套方法**假定团队理解坏味道与重构**：如果团队看不出一个 service 做了太多事、不会把逻辑推向领域，VSA 会退化成每个切片一座泥山。

| 条件 | 满足 | 不满足 |
|---|---|---|
| 能识别「这个 handler 太胖了」 | 可用 VSA | 切片会变成巨型事务脚本 |
| 有持续重构习惯 | 可用 | 重复代码跨切片累积 |
| 请求形态差异大 | 收益最大 | 所有请求同质时分层更省心 |
| 需要跨切片共享大量逻辑 | 慎用 | 应回到分层或模块化 |

不要用 VSA 的信号：业务本质是表单存表加列表查询；团队没有评审与重构习惯；组织要求所有功能长一个样；跨用例共享逻辑占主导。

### 7. CQRS 的原始定义与警告

CQRS（Command Query Responsibility Segregation）是**模型数量**的决定：更新用一个模型，读取用另一个模型，不是目录规范。两个模型可以共享同一个数据库（数据库充当通信），也可以各用独立数据库，后者使查询侧成为实时的 ReportingDatabase。Fowler 的警告比定义更重要：他遇到的多数案例效果不好，CQRS 应只用于系统的**特定部分**（DDD 的限界上下文），不是整个系统；适用是少数情况，共享模型通常更简单，报表复杂时 ReportingDatabase 是更便宜的替代。CQRS ≠ 读写分离数据库 ≠ 事件溯源：三者可以组合，但互不蕴含。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 使用范围 | 只在一个限界上下文或局部模块用（推荐） | 有明确读写差异 | 模块边界、读写路径 | 「CQRS 只作用于 `<context>`，不全局化」 |
| 模型分离 | 先分代码路径，再评估模型分离（推荐） | 读写关注点不同 | handler 与 query 清单 | 「命令走聚合，查询走投影 DTO」 |
| 存储 | 默认同库；分库需量化理由（推荐） | 读写负载严重不均 | 读写比、报表延迟要求 | 「分库前记录 QPS 比与延迟目标」 |

### 8. 三种目录形态

| 形态 | 目录 | 适用 | 代价 |
|---|---|---|---|
| A. 同库同模型，只分目录 | `orders/commands/`、`orders/queries/` | 读写逻辑差异明显但存储一致 | 最小，收益也最小 |
| B. 分层内分离 | `Application/Orders/Commands/`、`Application/Orders/Queries/` | 整洁或 DDD 项目里局部使用 | 需处理读写模型转换 |
| C. 独立读模型 | 独立项目或服务 + 同步机制 | 查询极重、需独立扩容 | 最终一致性、同步链路运维 |

形态 C 的目录示意，推导，非官方：

```text
services/
├── ordering-write/{Domain,Application/Commands,Infrastructure}/
├── ordering-read/{Queries,Projections,Infrastructure}/
└── contracts/            # 两侧共享的事件契约
```

### 9. L1–L4 成本与适用

| 层级 | 内容 | 成本 | 谁需要 |
|---|---|---|---|
| L1 代码路径分离 | `PlaceOrder/` 与 `GetOrder/` 是两个切片 | 极低 | 几乎所有项目 |
| L2 模型分离 | 写用聚合，读用投影 DTO | 中 | 读写关注点显著不同 |
| L3 存储分离 | 读库独立 + 同步 | 高 | 读写负载严重不均 |
| L4 事件溯源 | 写侧以事件为事实源 | 很高 | 需要审计或回放 |

### 10. VSA 与 CQRS 的关系

Bogard 说 VSA 让系统天然分成 command 与 query 请求，因此「开箱即得 CQRS」；VSA 自带 L1，这里的 CQRS 只是**代码路径分离**，不是两套模型与两套存储。VSA 可以不用 CQRS，CQRS 也不必按切片组织。多数团队只需要 L1，少数需要 L2；L3 与 L4 必须有量化理由（QPS 比、报表延迟、合规审计）。

| 对比项 | VSA | CQRS |
|---|---|---|
| 改变什么 | 切分维度：按用例而非按层 | 模型数量：读写两套模型 |
| 最小形态 | 一个请求一个目录 | 命令与查询路径分开（L1） |
| 成本 | 低到中，取决于团队重构能力 | L1 低，L2 中，L3/L4 高 |
| 是否互相必需 | 否 | 否 |
| 典型失败 | 切片变巨型事务脚本 | 全局化后一致性难以处理 |

### 11. 优缺点与常见错误

| 风格 | 优点 | 缺点 |
|---|---|---|
| VSA | 加功能只加一个目录；review 上下文完整；每片可选最合适的实现 | 跨切片重复增加；无统一模式；共享边界难划；依赖团队重构能力 |
| CQRS | 读写各自建模；可独立扩展与优化；查询可为屏幕定制 | 模型翻倍与转换代码；最终一致性；认知负担大；只适合局部 |

| 常见错误 | 后果 | 改法 |
|---|---|---|
| 全局使用 CQRS | 一致性、同步与运维复杂度全面上升 | 收窄到一个限界上下文 |
| VSA 里保留共享 service/repository | 切片之间重新耦合 | 共享收窄为契约，业务回切片 |
| 每个切片复制整套领域模型 | 重复代码累积 | 先简单实现，出现坏味道再抽 |
| 以为引入 MediatR 就是 CQRS | 只有消息总线，没有模型分离 | 按 L1–L4 判断实际层级 |
| 拆读库后要求强一致读己写 | 前端读到旧数据 | 同库、同步读己写或改交互 |

## 项目化示例

**S 后台 CRUD**：10–20 个同质请求，不采用 VSA 与 CQRS。按域分层，目录如 `src/orders/{controller,service,repository}`；规则 3–5 条：第一层按域、DTO、测试位置、禁止跨域引用；不为单项目引入 `Features/` 与两套模型。

**M 请求形态差异大的 API**：单项目 `src/Features/`（按域分组、按用例切片）+ `Core/` + `Infrastructure/`，NsDepCop 守边界。规则 8–10 条：切片命名、无跨切片共享层、`Core` 不被切片引用、每片持久化自选、切片测试独立、重复代码先容忍后抽取。

**L 读写负载严重不均的系统**：只在一个限界上下文做 L2 或 L3；写侧 `services/ordering-write/`、读侧 `services/ordering-read/`、共享 `contracts/`。规则 10–12 条：CQRS 范围、读模型同步方式、延迟与读己写要求、契约版本、回放与审计、失败重试与对账。

## 核对

```bash
rg -l "Features" src/Core src/Domain          # 共享层不应引用切片
rg -n "Repositories?|Services?|Controllers?" src/Features
rg -n "ICommand|IQuery|MediatR" src --glob '*.cs'
```

- 近 10 个需求平均改几个目录；抽查最胖的 handler，规则是否都在切片内；有独立读库时核对读己之写延迟与同步失败的对账方式。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 全局 CQRS | 一致性、同步与运维复杂度全面上升 | 收窄到一个限界上下文 |
| 共享 `Shared/` 成为垃圾场 | 切片重新耦合，边界失效 | 只放契约与基础类型 |
| 切片目录按技术名命名 | 目录不表达用例 | 用动词短语 |
| 为每个切片复制整套领域模型 | 重复代码累积、修一处漏多处 | 先简单实现，坏味道出现再抽 |
| 用 CQRS 等同于读写分离或事件溯源 | 引入不需要的存储与事件机制 | 按 L1–L4 逐级判断 |

## 边界与指针

- VSA 的目录形态为推导与示例，Bogard 原文未规定目录；CQRS 的目录树同为推导，不冒充官方。
- 事件驱动、消息队列、CDC 与读模型同步的语义归 `../backend/events-and-async.md`，平台运维归 `../operations/observability-platform.md`，本页只写目录与层级选择。
- 依赖倒置、端口、Dependency Rule 与架构测试强度归 [architecture-hexagonal-onion-clean.md](architecture-hexagonal-onion-clean.md)，本页不重复。
- MVC、N-tier、框架发现规则与 `Controller-Service-Repository` 归 [architecture-mvc-and-layers.md](architecture-mvc-and-layers.md)；DDD 与限界上下文归 `architecture-ddd-and-modularity.md`。
- 风格选型与迁移步骤归 `architecture-selection-and-migration.md`。

## 落地参考（核验日期 2026-12-05）

- Jimmy Bogard, *Vertical Slice Architecture*：<https://www.jimmybogard.com/vertical-slice-architecture/>。
- Martin Fowler, *CQRS*：<https://martinfowler.com/bliki/CQRS.html>。
- ardalis/CleanArchitecture 的 `min-clean` 说明：<https://github.com/ardalis/CleanArchitecture>。
- MediatR、NsDepCop 与各框架的版本、模板目录以当日文档为准；模板名可能随版本变化。
- CQRS 的存储与同步机制不在本页；落地前复核消息中间件与数据库的当前能力。
