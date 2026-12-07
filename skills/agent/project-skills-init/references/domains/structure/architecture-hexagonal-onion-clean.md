# 六边形、洋葱与整洁架构

读入时机：项目声明六边形、端口与适配器、洋葱或整洁架构，或要加依赖倒置、跨边界 DTO、架构测试时。

## 适用范围

覆盖三种同族风格的共同断言、术语与层数差异、六边形端口与适配器、洋葱同心圆、整洁四圈与 Dependency Rule、目录落地（.NET 官方三项目、两个主流模板、`min-clean`、语言无关通用树）、依赖规则的强制手段与失败模式、三者选择。DDD 与模块化边界归 `architecture-ddd-and-modularity.md`；垂直切片与 CQRS 归 [architecture-vertical-slices-cqrs.md](architecture-vertical-slices-cqrs.md)；MVC 与 N-tier 归 [architecture-mvc-and-layers.md](architecture-mvc-and-layers.md)；Modulith 的包规则与校验归 `stack-jvm.md`；Django 与 Spring Boot 的官方树归 `stack-python.md`、`stack-jvm.md`。

## 规范

### 1. 共同断言与边界

三者共同的三个断言：

1. 领域与业务规则必须能脱离 UI、数据库与框架运行。
2. 依赖必须由外向内，内层不知道外层。
3. 数据库、Web、消息队列都是细节，应可替换。

| 维度 | 六边形 | 洋葱 | 整洁 |
|---|---|---|---|
| 提出者 | Alistair Cockburn（2005） | Jeffrey Palermo（2008） | Robert C. Martin（2012） |
| 核心隐喻 | 内外非对称 + 端口/适配器 | 同心圆，全部耦合朝圆心 | 同心圆 + 一条硬规则 |
| 强调 | 多种外部角色同等驱动 | 领域模型在正中心 | 可执行的 Dependency Rule |
| 层数 | 不固定（端口通常 2–4 个） | 不固定（层数随系统变化） | 四圈（明示是示意图，可多于四） |
| 命名贡献 | port/adapter、driving/driven | Domain Model / Application Services / Infrastructure | Entities / Use Cases / Interface Adapters / Frameworks & Drivers |

**三人的原文都没有规定目录。** Cockburn 只有六边形图与代码片段，Palermo 只有同心圆与层名，Uncle Bob 明确说四圈是示意图。因此本页每棵树都标出来源：官方、模板或推导；网上大量「标准六边形目录」其实是模板作者的发明。

### 2. 六边形：内外非对称

Cockburn 的规则不是左右分层，而是**内外非对称**：属于内部的代码不得泄漏到外部，内部对适配器之外的世界保持无知。六边形不是因为有六条边，而是为了让一张图能放下多个端口，不被一维层状图限制。端口按「一类外部对话」计，不是每个 Service 一个；Cockburn 说他见过最多 4 个，通常 2–3 个。终极收益是应用能进入**完全隔离运行**模式：`main` 不启 Web 服务器、不连数据库也能跑用例。判据很直接——用例必须启动框架上下文才能跑，就不是六边形。

| 概念 | 定义 |
|---|---|
| Port | 两个设备之间「有目的的对话」的协议，落成代码是内部定义的接口 |
| Adapter | 把该接口转换成某个外部设备所需的信号，如 HTTP 控制器、CLI、测试夹具、SQL 仓储 |
| Primary / driving | 外部触发应用：GUI、HTTP、CLI、批处理、测试夹具 |
| Secondary / driven | 应用调用外部：数据库、消息队列、第三方 API、内存 mock |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 端口定义 | 端口接口放内层，由外层实现（推荐；有架构测试时写必须） | 有外部依赖 | 接口位置、import 规则 | 「`domain/ports/` 定义仓储接口，`adapters/outbound/` 实现」 |
| 适配器分类 | 按触发方分 inbound/outbound（推荐） | 多个入口或多个外部依赖 | 目录清单 | 「HTTP、CLI、测试夹具进 `adapters/inbound/`」 |
| 端口数量 | 按外部对话类型计，通常 2–4 个，不为每个 Service 建接口（推荐） | 设计端口时 | 接口清单 | 「新增端口前先合并同类对话」 |
| 隔离运行 | `main` 不启 Web、不连库也能跑用例（推荐） | 声明六边形 | 启动脚本、测试配置 | 「用例测试用内存适配器，不加载框架上下文」 |

### 3. 洋葱：所有耦合朝圆心

Palermo 的出发点是批评自上而下分层：每层耦合下层，UI 与业务逻辑又耦合数据访问，「传递依赖仍然是依赖」。规则是**所有代码可以依赖更靠内的层，不能依赖更靠外的层**。层从内到外是 Domain Model、Domain Services、Application Services、Infrastructure、UI、Tests，层数随系统变化；仓储接口放在 Domain Model 外的第一层，保存行为不在核心，因为那涉及数据库，「数据库不在中心，它是外部的」。Palermo 也明说这套架构**不适合小网站**，适合长期演进的业务应用与复杂行为。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 圆心 | 领域模型只依赖自身，领域服务与用例编排分居外圈（推荐） | 领域较复杂 | 目录层级、引用 | 「`domain/` 不出现应用服务与基础设施类型」 |
| 仓储接口 | 接口在核心，实现在 Infrastructure（推荐；有架构测试时写必须） | 有持久化 | 接口与实现位置 | 「仓储接口随领域放，实现进 `infrastructure/persistence/`」 |
| 适用规模 | 小型站点不采用；长期业务系统才用（推荐） | 项目选型 | 需求寿命、领域复杂度 | 「小项目按域分包，不引入六层」 |

### 4. 整洁：四圈与 Dependency Rule

| 圈层 | 内容 | 变化频率 |
|---|---|---|
| Entities | 企业级业务规则 | 最低 |
| Use Cases | 应用级业务规则，编排实体之间的数据流 | 低 |
| Interface Adapters | 把用例与实体方便的数据格式转成外部方便的形式 | 中 |
| Frameworks & Drivers | 数据库、Web 框架与胶水代码 | 最高 |

唯一硬规则是 **Dependency Rule**：源代码依赖只能朝内，内层不能知道外层的任何东西，尤其**不能提及外层声明的名字**（函数、类、变量都算）。措辞是「名字不能被提及」，比「不能调用」严格：内层连 import 外层类型的资格都没有。控制流与依赖流相反时，用 **Output Port** 解决：用例调用内层定义的接口，外层的 Presenter 实现它。跨边界只传简单数据结构，不传 Entity 或数据库行，且采用对内层最方便的形式——这直接要求 DTO / Response Model 层，也是整洁架构样板代码多的根源，不是可选项。MVC 属于 Interface Adapters 圈：Presenter、View、Controller 都在这里；用整洁架构不等于不要 Controller，而是 Controller 不能被内层知道。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 依赖规则 | 源码依赖只朝内，内层不提及外层名字（推荐；有架构测试时写必须） | 声明整洁 | import 检查、架构测试 | 「`entities/` 与 `use_cases/` 不 import `adapters/`」 |
| 输出端口 | 控制流逆依赖时用 Output Port（推荐） | 需要回调外层 | 接口位置 | 「用例定义输出接口，Presenter 实现」 |
| 跨边界数据 | 只传简单结构；必须有 DTO / Response Model（推荐） | 有跨层调用 | 响应类型、映射代码 | 「Entity 不出内层，出参用 DTO」 |

### 5. 目录落地

来源分三类：Cockburn、Palermo、Uncle Bob 原文只有图、层名与规则；Microsoft Learn 给出三项目；ardalis、jasontaylordev、`min-clean` 是模板。

**官方（Microsoft Learn 类型清单重组，项目名示例化）：**

```text
MyApp/
├── MyApp.ApplicationCore/      # 不依赖其他层：Entities、Aggregates、Interfaces、DomainServices
├── MyApp.Infrastructure/       # 引用 ApplicationCore：Data、Services
├── MyApp.Web/                  # 引用 ApplicationCore：Controllers、Views、ViewModels
│   └── Program.cs              # 组合根
└── MyApp.Tests/
```

官方同时给了一个现实妥协：Web 为了在启动时装配依赖注入，可能需要引用 Infrastructure；这条引用**只允许出现在组合根**（`Program.cs`），写进规则可避免被误判为架构违规。

两个主流模板：ardalis 把用例单独成项目（`Core` / `UseCases` / `Infrastructure` / `Web`，DDD、CQRS、Mediator）；jasontaylordev 把 Domain 与 Application 分开（`Domain` / `Application` / `Infrastructure` / `Web`，`Application` 内含按 feature 的 `Commands` / `Queries`）。`min-clean` 是单项目按切片加 NsDepCop，定位 MVP 与小型应用。

**推导，非官方（语言无关通用树）：**

```text
src/
├── domain/{model,services,events,ports}/
├── application/{use_cases,ports/{input,output}}/
├── adapters/{inbound/{http,cli},outbound/{persistence,messaging}}/
└── main.py                   # 组合根：装配 adapter → port
```

`adapters/inbound|outbound` 是社区对 primary/secondary 的常见改写，两套词都有人用，团队内统一即可，不要混用。

### 6. 与通用树的映射

| 六边形 | 洋葱 | 整洁 | 通用树 |
|---|---|---|---|
| 应用内部 | Domain Model / Domain Services / Application Services | Entities / Use Cases | `domain/` + `application/` |
| 驱动端口 | 无独立概念 | Input Port | `application/ports/input/` |
| 被驱动端口 | Repository 接口（第一层） | Output Port | `domain/ports/` + `application/ports/output/` |
| 驱动适配器 | UI / Tests | Interface Adapters + Frameworks | `adapters/inbound/` |
| 被驱动适配器 | Infrastructure | Interface Adapters + Frameworks | `adapters/outbound/` |
| 组合根 | 无 | Main / 最外圈 | `main.py` |

### 7. 依赖规则怎么真正成立

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 独立项目或包（强，编译期） | 用独立项目/包隔离内层（推荐）；已存在时依赖方向写必须 | 中大型、构建成本可接受 | `.csproj`、Maven module、包清单 | 「内层项目不被外层引用，反向引用只在组合根」 |
| 容器作用域（强，运行时） | 用模块 `exports` 限定注入（推荐） | NestJS 等 | 模块配置 | 「只导出公共 provider」 |
| 架构测试（中，CI） | 单项目也要加（推荐）；已配置时依赖规则写必须 | 单项目声明分层 | ArchUnit / import-linter / NsDepCop / dependency-cruiser | 「`domain` 到 `adapters` 的 import 由架构测试拦截」 |
| 命名与评审（弱） | 只作补充，不单独作为强制（可选） | 小团队 | CODEOWNERS、评审记录 | 「命名只表达意图，不当作隔离」 |

判据：**删掉架构测试后，内层 import 外层仍然能编译、CI 仍然绿，这套分层就只是命名习惯。** 反向引用只应存在于组合根一处。语言级可见性（`internal/`、`pub(crate)`）等机制清单与强度见 `principles-and-naming.md` 第 6 节，本册只判断哪种手段足以支撑声明。

### 8. 五个失败模式

| 失败模式 | 症状 | 根因 | 修正 |
|---|---|---|---|
| 目录分层、依赖照旧 | `domain/` 里 import ORM 或基础设施 | 只搬文件，没提接口 | 先在内层定义接口，外层实现 |
| 端口爆炸 | 每个 Service 一对接口 | 把「端口」当成「每个类一个」 | 按外部对话合并，通常 2–4 个 |
| 贫血用例 | `use_cases/place_order.py` 只有三行转发 | 规则留在 Controller 或 ORM 回调 | 规则下沉 domain，用例只编排 |
| 实体外泄 | Controller 直接返回 ORM Entity | 缺 DTO 层 | 跨边界只传简单结构 |
| 把整洁当部署架构 | 以为要拆四个服务 | 混淆逻辑分层与物理部署 | 单进程部署，拆分按限界上下文 |

### 9. 优缺点与选择

| 优点 | 代价 |
|---|---|
| 业务逻辑可脱离框架单测，这是最难替代的收益 | 接口数量增加，每个被驱动端口至少接口、实现、映射 |
| 换数据库或换入口只动 adapter；延迟技术决策 | 跨边界必须 DTO，样板代码显著增加；目录层级深 |
| 新人能靠依赖方向判断代码放哪 | 团队不懂依赖倒置时会写成每层一个转发壳 |
| 与 DDD、CQRS、Modulith 兼容 | 小项目上是纯开销，Palermo 明说不适合小网站 |

| 处境 | 建议 |
|---|---|
| 只关心业务逻辑能单测，不关心端口叫法 | 整洁四圈 + Dependency Rule，术语最通用 |
| 有多个驱动入口（HTTP、CLI、定时任务、测试） | 六边形思路，显式建 inbound 适配器 |
| 领域模型复杂、需要长期演进 | 洋葱的圆心直觉 + DDD 分层 |
| 小团队、业务是 CRUD | 都不用，回到按域分包的分层 |

三者选择不影响目录长什么样（都能用通用树），只影响文档与评审用词；真正的分水岭是有没有强制机制。

## 项目化示例

**S 五个接口的 CRUD**：不采用三者。单项目按域分包（如 `src/{orders,billing}/` 各含入口、服务与 DTO），规则 3–5 条：领域目录、响应模型、测试位置、禁止跨域引用；不建 `domain/`、`application/`、`adapters/` 三件套，也不加架构测试。

**M 中等服务、需要业务可单测**：单项目 `src/{domain,application,adapters}` + import-linter。规则 8–10 条：内层端口由外层实现、组合根唯一、跨边界 DTO、端口数量上限、`shared/` 白名单、架构测试进 CI、禁反向引用。

**L 多入口、长期演进系统**：三项目或三包（ApplicationCore / Infrastructure / Web）+ ArchUnit 或等价工具 + 组合根。规则 10–12 条：项目引用矩阵、组合根特权、端口清单与归属、用例可脱离上下文运行、DTO 与映射、事件契约位置、模板来源与升级方式。

## 核对

```bash
rg -n "adapters|infrastructure" src/domain src/application    # 应无命中
lint-imports
./gradlew test --tests "*ArchitectureTest*"
```

- 删掉架构测试后重跑构建，确认内层 import 外层是否仍能编译；组合根之外是否存在反向引用。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `domain/` 里 import ORM 或 HTTP 类型 | 依赖规则名存实亡，换库仍要改内层 | 接口上提，实现下沉 |
| 每个 Service 一对接口 | 端口爆炸，目录与映射翻倍 | 按外部对话合并端口 |
| 用例只有三行转发 | 贫血用例，规则仍在 Controller | 规则下沉 domain |
| Controller 返回 Entity | 数据库字段外泄 | 增加 DTO 与映射 |
| Web 全局引用 Infrastructure | 组合根特权被滥用 | 限制到 `Program.cs` |
| 小项目上四层 | 纯开销，改一个字段动六处 | 按域分包或 `min-clean` |

## 边界与指针

- 本页 .NET 树由 Microsoft Learn 的类型清单重组，项目名示例化；其余目录树为推导，不冒充官方；Cockburn、Palermo、Uncle Bob 的原文只给规则与图，未规定目录。
- DDD 聚合、限界上下文、模块化单体与 Modulith 机制归 `architecture-ddd-and-modularity.md`、`stack-jvm.md`；Django 与 Spring 的官方树归 `stack-python.md`、`stack-jvm.md`。
- 垂直切片与 `min-clean` 的切片组织归 [architecture-vertical-slices-cqrs.md](architecture-vertical-slices-cqrs.md)；MVC、N-tier 与框架发现规则归 [architecture-mvc-and-layers.md](architecture-mvc-and-layers.md)；架构测试工具的安装与 CI 接入归测试与 CI 模块。

## 落地参考（核验日期 2026-12-05）

- Alistair Cockburn, *Hexagonal Architecture*：<https://alistair.cockburn.us/hexagonal-architecture/>。
- Jeffrey Palermo, *The Onion Architecture: part 1*：<https://jeffreypalermo.com/2008/07/the-onion-architecture-part-1/>。
- Robert C. Martin, *The Clean Architecture*：<https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html>。
- Microsoft Learn, *Common web application architectures* 与 *Design a DDD-oriented microservice*；ardalis/CleanArchitecture、jasontaylordev/CleanArchitecture 模板；ArchUnit、import-linter、NsDepCop、dependency-cruiser 的能力与版本以当日文档为准，模板目录名可能随版本变化。
