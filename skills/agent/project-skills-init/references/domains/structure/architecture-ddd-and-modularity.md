# DDD 分层与模块化边界

读入时机：划分限界上下文、把单体按业务模块分包或拆项目、引入 DDD 分层、使用 Spring Modulith 或 Phoenix context、处理共享内核、评估是否拆服务时。

## 适用范围

覆盖 DDD 的 Domain Model / Application / Infrastructure 三层与依赖方向、限界上下文的切分判据、同一领域的三种物理形态、Spring Modulith 与 Phoenix context 的模块归位、共享内核的准入与腐化信号。不覆盖：依赖倒置与架构测试的通用机制归 `architecture-hexagonal-onion-clean.md`；按用例切片与 CQRS 归 `architecture-vertical-slices-cqrs.md`；工作区、包边界与发布单元归 `monorepo.md`；Maven/Gradle 物理目录与 Modulith 机制细节归 `stack-jvm.md`；目录命名与深度阈值归 `principles-and-naming.md`；存量迁移步骤归 `anti-patterns-and-migration.md`。

## 规范

### 1. DDD 三层与箭头方向

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 分层 | 业务复杂时按 Domain Model、Application、Infrastructure 三层组织（推荐） | 业务规则非平凡；CRUD 不适用 | 目录、构建配置 | 「领域规则放 `domain/`，用例编排放 `application/`」 |
| Domain 依赖 | Domain 不依赖任何其他层，实体用普通对象（有独立项目或架构测试时必须；否则推荐） | 引入 DDD 分层 | `domain/` 的 import、项目引用 | 「`domain/` 不 import 框架、ORM 与 `application/`」 |
| Application | 保持薄，只编排用例与事务边界，不放业务规则（推荐） | 有 Application 层 | 用例类、调用链 | 「用例只调用领域对象与端口，规则写在领域」 |
| 箭头方向 | Application 与 Infrastructure 都朝 Domain，不是 UI → BLL → DAL（有架构测试时必须；否则推荐） | 声明 DDD 或整洁 | 架构测试、项目依赖图 | 「依赖朝领域；基础设施实现领域定义的接口」 |
| 适用性 | 复杂业务才引入 DDD 战术模式，简单职责用更轻的分层（推荐） | 新项目或重构 | 业务规则数量、变更记录 | 「规则少的模块不建聚合与领域事件」 |

Microsoft 的官方定义把 Domain 视为业务软件的核心，明确 Domain 不依赖任何其他层、Application 保持薄；DDD 与 N-tier 的差别就在箭头方向，不在层数。官方同时限定适用性：只有业务规则复杂的系统才值得引入 DDD，CRUD 服务用更简单的方式。目录的价值在按业务问题对齐，不在堆模式目录。

### 2. 限界上下文

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 切分决定 | 把 BC 切分写成显式清单，每个 BC 有业务语言与职责（推荐） | 出现多个业务能力 | 术语表、模块清单、团队分工 | 「先列 BC 清单，再决定目录」 |
| 内聚与通信 | 边界包住需要内聚的规则；跨边界同步调用过多说明切得过小（推荐） | 划分 BC 时 | 调用图、接口数量 | 「同一规则变化涉及的两块放同一 BC」 |
| 合并判据 | 两个 BC 频繁协作就合并；必须依赖别的服务直接响应请求就不算自治（推荐；拆服务前按此裁决） | 评估拆服务 | 发布记录、调用链、事故记录 | 「总是一起发布的模块不拆服务」 |
| 切分依据 | 按业务能力与统一语言划，不按数据库表划（推荐） | 有现成表结构 | ER 图与目录对照 | 「BC 名用业务动作，不用表名」 |

Microsoft 把边界切分称为设计中的关键任务，并给出两条相互竞争的目标：让需要内聚的东西留在同一上下文，同时避免上下文之间出现闲聊式通信。最可操作的判据是：两个服务需要大量协作时，它们很可能是同一个服务。BC 不按数据库表划分，`user/`、`order/`、`order_item/` 三个目录不构成三个上下文。

### 3. 三档物理形态

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 形态 A | 单项目按 BC 分包，`src/<bc>/{domain,application,infrastructure,api}/`（推荐） | 单部署单元、BC 较少、团队同仓 | 顶层目录、构建清单 | 「BC 是第一层，层是第二层」 |
| 形态 B | 每个 BC 拆四个项目，如 `Ordering.Domain`、`Ordering.Api`（推荐；需要编译期边界时） | 多团队、构建时间变长、需要强制 | 解决方案或模块清单、项目引用 | 「项目引用只允许 Api、Infrastructure 朝 Domain」 |
| 形态 C | 每个 BC 一个服务目录，如 `services/ordering/`、`services/billing/`（可选；能独立交付功能切片时） | 有独立发布或扩容需求 | 部署描述、发布记录 | 「服务目录按 BC 命名，不按层命名」 |
| 项目数 | 项目数 = BC 数 × 4（经验值（非标准）），三个 BC 即 12 个项目 | 形态 B | 项目清单 | 「先算项目数，再决定是否分项目」 |
| 反向判据 | 不能独立交付功能切片就不拆服务（推荐） | 评估形态 C | 发布耦合、共享数据库 | 「两个 BC 总一起发布时保持同进程」 |

模板：单项目按 BC 分包，BC 为第一层。

```text
src/
├── ordering/{domain,application,infrastructure,api}/
├── billing/{domain,application,infrastructure,api}/
└── shared/
```

官方示例：Microsoft eShopOnContainers 的项目命名（整理）。官方说明把层做成类库更容易强制，因为库之间的依赖清晰可见，代价是项目数量随 BC 数线性增长。

```text
Solution/
├── Ordering.{Domain,Application,Infrastructure,Api}/
└── Billing.{Domain,Application,Infrastructure,Api}/
```

### 4. Spring Modulith

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 模块识别 | 主包的直接子包即一个应用模块（推荐；使用 Modulith 时必须） | Spring Boot 单体要按域约束 | 根包、主类位置 | 「模块放主包下一层，不再套 `modules/`」 |
| 内部实现 | `internal` 子包放实现，其他模块不得引用（使用 `verify()` 时必须；否则推荐） | 模块有对外 API 与内部实现 | 包结构、`package-info.java` | 「跨模块只引用模块根包的 public 类型」 |
| 对外 API | 模块根包的 public 类型，或用 `@NamedInterface` 显式声明额外包（推荐） | 需要暴露 SPI | `package-info.java`、注解 | 「额外出口用 Named Interface 声明」 |
| 校验 | `ApplicationModules.verify()` 作为测试执行（使用 Modulith 时必须） | 声明模块边界 | 测试类、CI | 「跨模块违规让测试失败」 |

官方：Spring Modulith 参考文档的模块结构（整理）。`internal` 里的 public 类型在编译期仍可能被跨模块引用，只有 `verify()` 能拦住。

```text
com.example.shop
├── ShopApplication.java
├── inventory/
│   ├── InventoryManagement.java
│   └── internal/InventoryRepository.java
├── order/internal/
└── payment/
```

物理目录、依赖与检测配置归 `stack-jvm.md`；本册只取模块边界规则。

### 5. Phoenix context

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 平级模块 | `lib/my_app` 与 `lib/my_app_web` 平级，Web 依赖业务，反向不成立（推荐） | Phoenix 项目 | `lib/` 树 | 「HTTP 概念留在 `my_app_web`」 |
| context 入口 | 每个 context 一个目录加同名入口模块（推荐） | 业务有多个上下文 | `lib/my_app/<context>.ex` | 「跨 context 只调用入口模块」 |
| 生成器归位 | `mix phx.gen.*` 的第一个参数写 context，生成文件归入该上下文（推荐） | 用生成器建功能 | 生成命令、目录 | 「生成前先定 context 名」 |
| 边界 | `my_app` 不含 controller、router、LiveView（推荐） | 所有 Phoenix 项目 | import、目录 | 「Web 层 import 业务，业务不 import Web」 |

官方：Phoenix 生成器输出的项目骨架（整理）。业务模块与 Web 模块平级，等于把「内外」固化进框架骨架。

```text
lib/
├── my_app/
│   ├── posts.ex
│   ├── posts/post.ex
│   ├── accounts.ex
│   ├── accounts/user.ex
│   ├── application.ex
│   └── repo.ex
└── my_app_web/    # controllers、live、components、endpoint.ex、router.ex
```

生成器把功能归位到指定 context：第一个参数是上下文模块，后续文件与测试落在该上下文目录，而不是散在 controller 或 LiveView 旁。

### 6. 共享内核

共享内核是跨 BC 复用的稳定部分，只有三种结局：稳定内核、万能包、隐式耦合。它只放值对象、稳定接口与跨 BC 契约，业务规则不进；两个 BC 必须同改共享目录才能上线时，先合并这两个 BC，而不是继续加抽象。

通用共享层的三条约束与「变更频率低于任一业务模块」判据归 `principles-and-naming.md` 第 7 节；本册只保留 BC 之间的准入口径。

### 7. 组合与取舍

DDD 提供第一层怎么切，其他风格提供切完之后内部怎么排：与整洁叠加时每个 BC 内部一套依赖规则；与 VSA 叠加时 BC 作粗分组、内部按用例切片；与 CQRS 叠加只在个别 BC 内做读写分离；与微服务叠加是一个 BC 一个服务，前提是能独立交付功能切片。

优点是与业务语言一致、边界可校验、领域模型可独立测试并为拆服务留路径；代价是需要领域专家参与划分、项目或包数量随 BC 数增长、过早拆服务引入分布式复杂度、战术模式学习曲线陡。

## 项目化示例

| 画像 | 目录与形态 | 规则量 | 规则重点 |
|---|---|---|---|
| S 单人、单应用 | `src/ordering/{domain,application,infrastructure,api}/`，单 BC，形态 A | 3–5 条 | BC 为第一层；Domain 不依赖 ORM；跨 BC 走入口 |
| M 团队、3 个 BC | `src/{ordering,billing,shipping}/...`，单项目形态 A，`shared/` 只放值对象 | 6–8 条 | 依赖方向；共享内核准入；生成器或构建的边界校验 |
| L 多团队、多部署单元 | `Ordering.Domain/` 等 12 个项目，或 `services/{ordering,billing,shipping}/` | 8–12 条 | 项目引用方向；`verify()` 或 ArchUnit；拆服务准入 |

规则量按 `adaptation.md` 的 5–12 条裁剪，S 可低于 5 条；目录与依赖规则先于模式目录，不按 BC 数平均分配规则。

## 核对

```bash
rg -n "internal" src/main/java --glob '!**/internal/**'
rg -n "ArchUnit|ApplicationModules|import-linter|NsDepCop" .
./mvnw -q -Dtest='*ApplicationModules*' test
git log --format= --name-only -- shared | wc -l
```

- 每个 BC 有对外入口清单，跨 BC 引用点可枚举。
- `shared/` 的改动次数低于任一业务目录。
- `verify()`、ArchUnit 或项目引用在 CI 中执行，不只在本地运行。
- 拆服务前确认两个服务可分别发布，且不共享数据库表。

## 反例

| 反例 | 症状 | 后果 | 改法 |
|---|---|---|---|
| 按表划 BC | `user/`、`order/`、`order_item/` 三个上下文 | 目录跟着 schema 变，业务规则跨三处 | 按业务能力重划，表结构留在基础设施 |
| BC 内技术分层为第一层 | `ordering/controllers/`、`ordering/services/` | 回到按层分包，BC 只是前缀 | BC 内先分 domain、application、infrastructure、api |
| 共享内核垃圾场 | `shared/utils/` 有几十个互不相关文件 | 改动波及所有 BC，循环依赖 | 只留值对象与稳定接口，其余下沉 |
| 模块只有目录没有校验 | 跨模块 import 照样编译通过 | 模块化名存实亡 | 加 `verify()`、ArchUnit 或独立项目 |
| DDD 用在 CRUD | 每个简单表配聚合、仓储、领域事件 | 类数量翻倍，改字段要动多层 | 退回简单分层，规则复杂后再引入 |
| 跳过模块化直接拆服务 | 所有服务必须一起发布 | 分布式单体，故障面变大 | 先按 BC 分包，再分模块，最后拆服务 |

## 边界与指针

- 限界上下文不是目录名：有 `billing/` 目录不等于有边界，要看对外入口、依赖方向与独立测试。
- 模块没有校验只是命名：可选手段包括 Modulith `verify()`、ArchUnit、独立项目与容器作用域；强度与生态对照归 `principles-and-naming.md`。
- 工作区工具、包边界、发布单元与包间依赖归 `monorepo.md`；本册只定 BC 与层。
- Maven/Gradle 物理目录、Spring Boot 根包与 Modulith 配置细节归 `stack-jvm.md`；Phoenix 的完整官方树以框架文档为准。
- 六边形、洋葱与整洁的依赖规则与架构测试归 `architecture-hexagonal-onion-clean.md`；垂直切片与 CQRS 的切片粒度归 `architecture-vertical-slices-cqrs.md`。
- 存量目录迁移、`git mv`、转发层与评审五问归 `anti-patterns-and-migration.md`。
- 目录命名、深度与扇出阈值归 `principles-and-naming.md`；本册不重复命名矩阵。

## 落地参考（核验日期 2026-12-05）

- Microsoft Learn，Design a DDD-oriented microservice：三层职责、Domain 不依赖任何层、Application 保持薄、只对复杂业务适用，https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice 。
- Microsoft Learn，Use DDD to solve business problems：限界上下文切分、内聚与闲聊式通信、两个服务频繁协作应合并、不能独立交付功能切片就不要拆。
- eShopOnContainers 的多项目分层示例：每层一个类库，项目引用表达依赖，代价是项目数量随 BC 数增长。
- Spring Modulith 参考文档：主包直接子包为模块、`internal`、`@NamedInterface`、`ApplicationModules.verify()` 与检测策略，https://docs.spring.io/spring-modulith/reference/ 。
- Phoenix，Intro to Contexts：context 封装数据访问与校验、`MyApp.Posts` 集中该上下文的功能、生成器第一个参数是 context，https://hexdocs.pm/phoenix/contexts.html 。
- 上述结论核验于 2026-12-05 版文档；框架升级后复核模块检测策略、生成器参数与官方示例结构。
