# MVC 与分层架构

读入时机：项目按 `controller/`、`service/`、`model/` 等目录分层，使用 MVC 框架做服务端渲染，或要判断 N-tier、`Controller-Service-Repository` 是否该改为按域时。

## 适用范围

覆盖分层模式本体（Presentation / Domain / Data 的职责与依赖方向）、MVC 的原始三角色与退化、目录与框架发现规则的关系、Rails / Django / Laravel / ASP.NET Core / NestJS / Spring Boot 六种物理化对照、N-tier 三层、`Controller-Service-Repository` 的混合身份与改按域的判据、常见变体。六边形、洋葱、整洁归 [architecture-hexagonal-onion-clean.md](architecture-hexagonal-onion-clean.md)；垂直切片与 CQRS 归 [architecture-vertical-slices-cqrs.md](architecture-vertical-slices-cqrs.md)；DDD 与模块化边界归 `architecture-ddd-and-modularity.md`；前端表现层与 MVVM 归 `architecture-presentation.md`。Django 与 Spring Boot 的完整官方树分别见 `stack-python.md`、`stack-jvm.md`，本页只取与风格相关的差异。

## 规范

### 1. 三个前提

1. **架构风格不直接产生目录。** 目录形态是三个变量的交集：切分维度（第一层按技术角色、功能还是领域）、依赖方向（谁可以 import 谁）、框架可发现的路径（路由、模板、静态资源、依赖注入的扫描范围）。前两项由风格决定，第三项由框架决定，几乎没有自由度。
2. **MVC 不是 N-tier 三层。** MVC 是 UI 内部的角色划分，回答「输入之后谁处理、谁刷新界面」；N-tier 是编译期依赖分层，回答「业务逻辑能不能不依赖数据库」。MVC 常落成三个目录，N-tier 常落成三个项目；REST 无 View 时 MVC 三元组退化，业务层依赖数据访问时 N-tier 单测必须连数据库。
3. **六边形、洋葱、整洁是同一族。** 三者都在分层之上把依赖翻转为朝内，差别只在术语与图示；本页只用于对比，端口、Dependency Rule 与目录落地见第 2 册。

### 2. 分层模式本体

| 层 | 职责 | 不该做 |
|---|---|---|
| Presentation | 接收 HTTP、渲染、组装响应 | 写业务规则、拼 SQL |
| Domain logic | 校验、计算、业务规则 | 知道 HTTP 状态码、知道表结构 |
| Data access | 读写数据库与远程服务 | 做业务判断 |

Fowler 把三层归为一种模块化方式（*Presentation Domain Data Layering*），依赖默认自上而下：Presentation → Domain → Data access。唯一常见变体是在 domain 与 data source 之间加 mapper，让 **domain 不依赖数据源**——这正是六边形的起点，分层与六边形不是对立阵营，而是同一模式的两种依赖方向。层是逻辑层，不是物理 tier，可以落在函数、文件、namespace、包、项目任意一级；「将来可能换数据库」通常不是分层的真实理由，真实收益是改业务时不必同时想 UI 与 SQL。分层只在较小粒度成立：层变大后第一层必须按域切分，域内再分层。

推导，非官方：

```text
按层做第一层              按域做第一层，域内再分层
presentation/             ordering/{presentation,domain,data}
domain/                   billing/{presentation,domain,data}
data/                     shipping/{presentation,domain,data}
```

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 第一层切分 | 中小规模按层；单层文件数超阈值后改为按域（推荐） | 有明确的小规模边界 | 顶层目录、各层文件数、10 个典型需求的改动路径 | 「新领域建 `orders/{presentation,domain,data}`，不再往 `controllers/` 里加」 |
| 依赖方向 | Presentation → Domain → Data access（推荐；有架构测试或独立项目时写必须） | 声明了分层 | 架构测试配置、项目引用、import 规则 | 「`domain/` 不引用数据访问实现，查询接口由 domain 定义」 |
| 层落在哪一级 | 按团队规模与构建成本选文件、包或项目，不默认三项目（推荐） | 新项目 | 项目数、构建时长、IDE 导航 | 「单项目内按目录分层，拆分理由写进 ADR」 |
| Service Layer | 在 presentation 与 domain 之间加薄服务层（可选） | 多个入口复用同一用例 | `services/` 或 `use_cases/` 目录 | 「Service 只编排，规则放 domain」 |

按层拆团队是 Fowler 点名的反模式：层之间来回切换是最高频的协作路径，团队边界落在这条路径上，每次改动都会变成跨团队交接；团队应按业务域划分。

### 3. MVC 的原始角色与退化

| 角色 | 职责 | 关键约束 |
|---|---|---|
| Model | 领域状态与领域行为 | 完全不知道 UI；可同时支撑多个呈现 |
| View | 把 Model 的状态画出来 | 不处理用户输入 |
| Controller | 接收输入，决定改哪个 Model | 不直接改 View，而是改 Model，由 Model 通知 View |

MVC 最有价值的贡献是 Fowler 所称的 **Separated Presentation**（领域对象与呈现对象分离），而非「分三层」。经典 MVC 用 **Observer Synchronization** 同步：View 与 Controller 观察 Model，Model 变化后自行通知；代价是只读代码看不出运行时会发生什么。经典 MVC 是**控件级**的，屏幕上每个控件乃至整个屏幕都有一对 view-controller；现代框架里的 Controller 是页面级或资源级类，已经不是经典 Controller，而是它的后代。REST 场景没有 View，MVC 三元组退化为「Controller + Model」，View 的职责被响应模型与序列化接管；缺这一层时，ORM entity 会直接出网。

### 4. 目录来自框架的发现规则

| 框架需要发现 | 靠什么发现 | 目录约束 |
|---|---|---|
| 路由 → 处理器 | 文件路径、URLconf、注解或注册表 | 有约定则必须放指定位置 |
| 处理器 → 模板 | 命名约定或显式返回 | 模板目录常被硬编码 |
| 静态资源 | 固定目录 | 没有自由度 |
| 依赖装配 | 入口文件或根包的扫描范围 | 包层级有约束 |

因此「MVC 目录」的来源不是 MVC 理论，而是框架的查找算法。判断目录是否合规，要引框架文档与配置，不能引 MVC 教科书；反过来，MVC 理论也不能证明 `controllers/` 必须存在（Django 里就没有这一层）。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 模板目录 | 跟随框架查找路径；偏离时写明配置与理由（必须） | 服务端渲染 | 框架配置、模板路径 | 「模板放 `<app>/templates/<app>/`，不自建全局模板树」 |
| 路由位置 | 以框架约定为准；路由与目录解耦的框架不要求目录反映 URL（推荐） | Django、Spring 等 | `urls.py`、注解、路由表 | 「URL 结构由路由文件表达，不靠目录层级」 |
| 静态资源与扫描根 | 静态资源放框架指定目录，入口类放根包（必须） | 有静态资源或 DI 扫描 | `public/`、`wwwroot/`、`static/`、主类包名 | 「静态资源只放框架目录；主类在根包」 |

### 5. 六框架对照

| 框架 | 第一层按什么分 | View 在哪 | Controller 在哪 | 强制力 | 偏离后果 |
|---|---|---|---|---|---|
| Rails | 技术角色（`app/` 下三目录平铺） | `app/views/<资源复数>/` | `app/controllers/<资源复数>_controller.rb` | 命名约定 + 自动渲染 | 视图找不到、路由 helper 失效 |
| Django | 项目包 + 多个 app | `<app>/templates/` | `<app>/views.py`（框架自身承担派发） | `startproject`/`startapp` 结构 | settings 与 URLconf 找不到模块 |
| Laravel | 技术角色（`app/Http`、`app/Models`） | `resources/views/` | `app/Http/Controllers/` | 仅 PSR-4 自动加载 | 几乎无惩罚，全靠团队纪律 |
| ASP.NET Core | 技术角色，可叠加 Areas | `Views/`、`Areas/<A>/Views/` | `Controllers/`、`Areas/<A>/Controllers/` | 视图查找顺序 + `[Area]` | 视图 404、路由匹配错区 |
| NestJS | feature | 无（前后端分离） | `<feature>/<f>.controller.ts` | DI 容器作用域 | provider 注入失败 |
| Spring Boot | 域（官方示例） | `resources/templates/`（若服务端渲染） | `<domain>/XController.java` | 根包扫描范围 | Bean 扫描不到、默认包全扫描 |

- Django、Spring Boot 的完整官方树分别在 `stack-python.md`、`stack-jvm.md`，本页不重复；Rails、Laravel、ASP.NET Core、NestJS 不新增生态分册，细则以官方文档为准。
- 强制力越弱，越需要团队自建规则：Laravel 几乎不惩罚偏离；NestJS 的模块是运行时容器边界；Spring 官方示例是「域包 + 域内分层」而不是三层目录。Areas 只分区路由与视图，不做依赖隔离。

### 6. N-tier 三层

Microsoft 的典型表述是 UI → BLL → DAL：UI 只调 BLL，不得直接访问 DAL 或持久化。官方三项目形态，项目名示例化：

```text
MyApp.Web/        # UI：Controllers、Views、ViewModels、组合根
MyApp.Business/   # BLL：领域服务、业务规则
MyApp.Data/       # DAL：DbContext、Repositories、Migrations
```

弱点在依赖方向：编译期依赖自上而下，BLL 依赖 DAL 的实现细节，业务逻辑测试往往需要真实数据库。修法只有一条——把 DAL 的接口上提到 BLL，让 DAL 反过来实现；一旦这么做，目录就从 N-tier 变成六边形或整洁架构。三层不必是三个项目，也可以退化为单项目的五个文件夹：`Models/`、`Views/`、`Controllers/`、`Data/`、`Services/`。Microsoft 对这种形态的批评很直接：UI 关注点散在多个目录，业务逻辑分散在 Models 与 Services，**没有任何线索说明哪个目录的类该依赖哪个目录的类**，项目级失序 frequently leads to spaghetti code（*Common web application architectures*，意译）。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 项目数 | 单项目目录分层优先；拆项目要有编译期隔离收益（推荐） | 新项目 | 项目数、构建时长 | 「先单项目，出现独立发布或独立团队再拆」 |
| 依赖方向 | UI 只调 BLL，BLL 不直接依赖 DAL 实现（推荐；有独立项目时写必须） | 三层结构 | 项目引用图 | 「DAL 接口在 BLL，实现项目反向引用」 |
| 单项目退化 | 五文件夹形态只作为过渡，写明退出条件（推荐） | 存量 MVC 项目 | 目录清单、文件数 | 「按域迁移，旧目录保留一个版本」 |

### 7. `Controller-Service-Repository` 的真实身份

多数 Java/Node 项目的目录如下（推导，非官方，来自教程与脚手架惯例）：

```text
app/
├── controller/
├── service/
├── repository/
├── entity/ 或 model/
└── dto/
```

它既不是纯 MVC（缺 View），也不是 N-tier（没有独立部署层），而是两者在单项目内的混合退化：`controller/` 来自 MVC 的 C，`service/` 来自 N-tier 的 BLL，`repository/` 来自 DAL，`entity/` 是 MVC 的 M，`dto/` 没有对应物。Spring 官方明示不要求特定布局，Laravel 明示几乎不限制，这套目录没有框架背书。成本可以量化：改「退款」要同时动 `RefundController`、`RefundService`、`RefundRepository`、`Refund`、`RefundDto`，5 次跳转、5 个评审上下文。

| 判据（经验值，非标准） | 阈值 | 说明 |
|---|---|---|
| 单目录文件数 | > 20 | 「层」比「功能」更碎，检索与导航开始失真 |
| 一个需求平均跨目录数 | > 3 | 变更边界与目录边界不重合 |
| Service 内出现别的领域逻辑 | 出现即问题 | 领域边界已经烂掉，如 `OrderService` 里写 `UserService` 的规则 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 保留现行结构 | 现有目录可维护时保留，不为风格名重排（推荐） | 存量项目 | 顶层目录、近 10 个需求的改动分布 | 「新增功能沿用现有分层，不并行两套」 |
| 改按域 | 命中任一判据时先迁一个域，旧路径留转发（推荐） | 命中阈值 | 单目录文件数、需求跨目录数 | 「`orders/` 内含 api、service、repository；旧路径保留一个版本」 |
| Service 边界 | Service 只放本域规则，跨域调用经对方公开接口（推荐） | 有多个域 | Service 依赖图 | 「跨域只调公开接口，不直接读对方表」 |

### 8. 常见变体

| 变体 | 长相 | 何时用 | 代价 |
|---|---|---|---|
| 按域分包、域内分层 | `customer/{Customer,CustomerController,CustomerService,CustomerRepository}` | 中大型单体 | 跨域共享要另立 `shared/`，须防其成为垃圾场 |
| MVC + Areas | `Areas/Billing/{Controllers,Views}` | 一个应用含多个业务单元 | 只分区路由与视图，不隔离依赖 |
| MVC + 模块目录 | `modules/billing/{controllers,services,models}` | 想物理隔离但不拆服务 | 需自建模块加载与边界校验 |
| 仅 API（无 View） | `controllers/ services/ repositories/` | 前后端分离 | 必须补响应模型层，否则 entity 外泄 |
| Rails engine / Django reusable app | 独立可安装的子应用 | 多项目复用同一功能 | 版本与迁移管理成本上升 |

### 9. 与其他风格的差异

| 对比项 | MVC | N-tier | 六边形/整洁 | 垂直切片 |
|---|---|---|---|---|
| 切分依据 | UI 角色 | 技术层 | 内外（领域 vs 适配器） | 用例 |
| 依赖方向 | 未规定 | 朝数据库 | 朝领域 | 切片间无依赖 |
| 业务逻辑归宿 | Model（理论）/ Service（实践） | BLL | Domain / Use Case | 切片内 Handler |
| 换数据库与加功能的成本 | 换库高；加功能改 3–5 个目录 | 换库高；加功能改 3 层 | 换库低；加功能改 2 层 | 换库中；加功能只加 1 个目录 |

### 10. 优缺点

| 风格 | 优点 | 缺点 |
|---|---|---|
| MVC（框架式） | 路由、处理器、视图由框架串好，零设计成本；新人凭经验导航；模板可独立改 | 变更横跨三目录；REST 下三元组退化；领域逻辑易沉淀成胖控制器；测试要拖起框架 |
| N-tier | 层职责清晰，可按层分工；低层能力可复用；部署仍是单单元 | 编译期依赖朝下，业务层被数据库绑架；单测依赖数据库；层数固定，复杂业务也用同一套切法；易演化成转发壳 |

### 11. 常见错误清单

| 错误 | 识别信号 | 改法 |
|---|---|---|
| 把 MVC 当分层架构 | 以为写了 `controllers/services/models` 就完成分层 | 分开 UI 角色与业务分层，业务规则另立规则 |
| 照 MVC 理论自建 controller 层 | 框架里本来没有这一层，多出空壳 | 跟随框架发现规则，先读框架文档 |
| 把逻辑层拆成物理 tier | 三个服务、三套部署、分布式事务 | 单进程分层；拆服务按领域而非按层 |
| 小项目三项目或四层 | 构建慢、改一个字段动 6 个文件 | 单项目按域，架构测试守住依赖 |
| 按层建团队 | 每个需求都跨团队交接 | 团队按域划分，域内全栈 |
| 仅 API 直接返回 entity | 响应字段随表结构漂移 | 增加响应模型与映射 |
| Areas 或目录按域但依赖照旧 | 跨区实现随意引用，`orders/` 直接查 `billing/` 的表 | 先定接口与依赖方向，再搬目录 |
| 用五个目录覆盖所有功能 | 一个需求 5 次跳转 | 命中判据后按域拆分 |

## 项目化示例

**S 内容站或后台 CRUD**：保留框架默认树，不拆项目。以 Django 官方 `startapp` 形态为例：`polls/{models.py,views.py,urls.py,admin.py,templates/polls/}`。规则 5–7 条：模板与静态资源跟随框架路径、View 只做入参与响应、业务规则放 Model 或薄 Service、仅 API 时补响应模型、测试位置按框架。不写分层依赖规则，因为没有强制手段。

**M 中型 API**：NestJS 或 Spring Boot，第一层按域，域内 controller/service/repository（推导，非官方）：`src/{orders,billing}/` 各含 `*.controller`、`*.service`、`dto/`，另设白名单 `shared/` 只放跨域契约与基础类型。规则 8–10 条：第一层按域、域间只经公开接口、DTO 必填、跨 3 个以上目录的需求评估迁移、`shared/` 准入、禁止按层拆团队、模块边界测试。

**L 多业务单元单体**：ASP.NET Core Areas 或 Spring 多模块，业务单元为第一层，单元内再分层，目录如 `Areas/Billing/{Controllers,Views}` 或 `<unit>/{api,domain,infra}`；公共层只放契约与基础类型。规则 10–12 条：业务单元清单与负责人、单元内分层、Areas 不共享实现、公共层准入、旧层目录冻结、迁移分步验收。

## 核对

```bash
rg --files -g '*/controllers/**' -g '*/services/**' -g '*/repositories/**'
rg -n "\[Area\(" --glob '*.cs'
rg -n "import .*(infrastructure|repositories)" src/domain src/service
```

- 入口是否唯一、模板目录是否就是框架查找的位置、仅 API 响应是否都有模型，以及分层规则是否有架构测试或独立项目承接；没有强制手段时只写推荐。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 用 MVC 理论证明目录合规 | 与框架查找规则冲突，模板 404 | 改引框架文档，按发现规则放文件 |
| 业务逻辑全部堆在 Controller | 无法复用与单测，控制器膨胀 | 规则下沉到 Model 或 Service |
| 三个逻辑层拆成三个部署单元 | 凭空引入分布式复杂度 | 单进程分层，按域再拆 |
| 按层建团队 | 跨团队交接成为常态 | 团队按域，域内端到端负责 |
| 仅 API 直接序列化 entity | 数据库字段外泄、接口随表漂移 | 增加 DTO 与映射 |
| 把 Areas 当依赖隔离 | 跨区实现随意引用 | 加模块边界或架构测试 |
| 目录按域但依赖仍跨域 | 大泥球换了个外观 | 先定接口与依赖方向再搬 |

## 边界与指针

- 六边形、洋葱、整洁、端口与依赖倒置归 [architecture-hexagonal-onion-clean.md](architecture-hexagonal-onion-clean.md)；垂直切片与 CQRS 归 [architecture-vertical-slices-cqrs.md](architecture-vertical-slices-cqrs.md)；DDD、模块化单体与 Spring Modulith 归 `architecture-ddd-and-modularity.md`。
- 前端 feature 布局、MVVM、状态归属归 `architecture-presentation.md`；风格选型、评分与迁移步骤归 `architecture-selection-and-migration.md`。
- 官方框架完整树归 `stack-python.md`、`stack-jvm.md`；Rails、Laravel、ASP.NET Core、NestJS 不设生态分册，以官方文档为准。
- 目录命名、深度与扇出归 `principles-and-naming.md`；产物与测试位置归 `cross-cutting-assets.md`。

## 落地参考（核验日期 2026-12-05）

- Martin Fowler, *Presentation Domain Data Layering*：<https://martinfowler.com/bliki/PresentationDomainDataLayering.html>；*GUI Architectures* 与 *Model View Controller*：<https://martinfowler.com/eaaDev/uiArchs.html>、<https://martinfowler.com/eaaCatalog/modelViewController.html>。
- 框架目录：Rails Guides（Getting Started、Action Controller Overview）、Django FAQ 与教程、Laravel *Directory Structure*、ASP.NET Core *Areas*、NestJS *Modules*、Spring Boot *Structuring Your Code*；Microsoft Learn, *Common web application architectures*（N-tier 依赖缺陷、单项目文件夹职责与 spaghetti 批评）。
- 六框架的完整树不在本页；框架版本与路径以官方文档当日版本为准，偏离处复核配置。`Controller-Service-Repository` 三目录为教程与脚手架惯例，无框架官方依据。
