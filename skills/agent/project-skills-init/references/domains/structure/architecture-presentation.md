# 表现层模式与前端目录

读入时机：选 MVVM 或 MVP、拆 ViewModel、安排 Flutter 或 SPA 的 feature 目录、决定状态放在哪一层、评审前后端模型映射时。

## 适用范围

覆盖表现层从经典 MVC 到 MVVM 的演化、Passive View 的可测性判据、Flutter 官方架构指南的两层与可选域层、SPA 的 feature 布局与状态分层、前后端分层映射与「前端贫血」判据。不覆盖：Next/Vite/Vue/Angular 的官方目录树归 `stack-js-ts.md`；组件语义、样式、无障碍与交互实现归 `../frontend/index.md`；API 契约与 DTO 归 `../backend/api-*`；后端分层归 `architecture-mvc-and-layers.md` 与 `architecture-ddd-and-modularity.md`；本册只定物理布局与状态层。

## 规范

### 1. 经典 MVC 缺什么

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 视图逻辑 | 显示规则留在表现层，例如颜色、格式、禁用条件（推荐） | 有模板或组件 | 模板、组件、样式 | 「展示规则不进领域层」 |
| 表现状态 | 选中项、滚动位置、按钮可用性由表现模型持有（推荐） | 页面有跨组件状态 | 页面状态清单 | 「界面状态与领域状态分开放」 |

Fowler 指出经典 MVC 假设视图状态都能由模型推导，但选中项、滚动位置、「保存按钮是否可用」推导不出来；于是出现 Presentation Model，它也是 MVVM 这个名称的来源。经典 MVC 缺的正是视图逻辑与表现状态这两个落点，拆分的收益是让这部分逻辑能脱离 UI 验证。

### 2. 演化谱系

| 形态 | View 是否被动 | 谁处理输入 | 谁持有表现状态 | 主要问题 |
|---|---|---|---|---|
| Forms and Controls | 否，双向绑定 | 控件自身与 form | 控件 | 缺分离，难测 |
| Classic MVC | 否，观察 Model | Controller，控件级 | 无归宿 | 视图逻辑与表现状态无处放 |
| Application Model | 部分 | 中间 model | Application Model | 复杂场景仍要直接操作控件 |
| MVP | 半，Presenter 可操作 View | Presenter，页面级 | Presenter | View 接口膨胀 |
| Passive View | 完全被动 | Presenter 填充一切 | Presenter | 测试要用 Test Double 模拟屏幕 |
| Presentation Model / MVVM | 否，声明式绑定 | ViewModel 暴露命令 | ViewModel | 绑定难调试，ViewModel 易膨胀 |

Passive View 的收益判据：拆完仍只能靠 UI 测试验证，说明拆分没有产生价值。可测逻辑应该能在不启动界面、不模拟屏幕的情况下验证，否则这一层只是把代码搬了个位置。

### 3. Flutter 官方两层

Flutter 官方推荐 UI 与 Data 两层，域层可选；feature 由 UI 层定义，一对 View 与 ViewModel 就是一个 feature。官方没有给统一目录树，下面的树按其组件关系推导（推导，非官方）。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 分层 | UI 层含 View、ViewModel，Data 层含 Repository、Service，域层可选（推荐） | Flutter 应用 | `lib/` 树 | 「先分 UI 与 Data，再按需加 domain」 |
| View 与 ViewModel | 一对一，一个 feature 由一对 View 与 ViewModel 定义（推荐） | 拆分页面 | 页面与 ViewModel 清单 | 「一屏一个 ViewModel，不跨屏复用」 |
| Repository | 模型数据的事实源，负责缓存、错误处理、重试与刷新（推荐） | 有远端数据 | Repository 类 | 「ViewModel 只依赖 Repository」 |
| Service | 最底层、无状态，封装 API、平台与文件（推荐） | 有外部依赖 | Service 类 | 「Service 不持有状态，不反向依赖 Repository」 |
| UseCase | 只在合并多源、逻辑极复杂、被多个 ViewModel 复用时添加（可选） | 出现上述信号 | 现有用例类 | 「不为每个 ViewModel 方法包一层 UseCase」 |
| 共享 | `shared/` 只放跨 feature 的 Repository 与 Service，不放 ViewModel（推荐） | 多 feature 复用 | `shared/` 内容 | 「ViewModel 与 View 同目录，不进 shared」 |

```text
# 推导，非官方：按 Flutter 官方的 feature 定义整理
lib/
├── features/
│   ├── login/
│   │   ├── ui/{login_view,login_view_model}.dart
│   │   ├── domain/login_use_case.dart              # 可选
│   │   └── data/{login_repository,login_service}.dart
│   └── checkout/{ui,domain,data}/
├── shared/{repositories,services}/
└── main.dart
```

| 取舍 | 收益 | 代价 |
|---|---|---|
| 加域层与 UseCase | 复用逻辑、提高可测性、ViewModel 更薄 | 类与样板增加，认知负担与 mock 数量上升 |

### 4. SPA 的 feature 布局

按类型组织时，加一个页面要动 `components/`、`pages/`、`hooks/`、`services/` 等多个目录；按 feature 组织让一个页面自包含。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 第一层 | 按 feature 切，不按 `components/`、`pages/`、`hooks/` 切（推荐） | 多页面应用 | `src/` 树 | 「一个 feature 自包含」 |
| 唯一出口 | `features/<x>/index.ts` 是外部唯一入口（有 lint 边界规则时必须；否则推荐） | 有跨 feature 引用 | import 路径、lint 配置 | 「跨 feature 只从 `index.ts` 导入」 |
| shared/ui | 只放无业务语义的组件（推荐） | 有设计系统 | 组件名、import | 「出现业务名词的组件回 feature」 |
| app/ | 只做路由、Provider、布局等装配（推荐） | 所有 SPA | `app/` 内容 | 「业务组件不进 `app/`」 |

社区惯例，非官方：按 feature 组织 SPA 目录，框架本身不规定树。

```text
src/
├── features/
│   ├── checkout/{components,hooks,api.ts,model.ts,index.ts}
│   └── cart/
├── shared/{ui,lib}/
├── app/{router.tsx,providers.tsx}
└── main.tsx
```

三条判据：`features/x/index.ts` 是唯一出口，外部不 import 深层路径；`shared/ui` 不含业务语义，`OrderStatusBadge` 属于 `features/orders`；`app/` 只做装配，不放业务组件。

### 5. 状态放在哪一层

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 组件局部状态 | 放组件内，如 `useState`（推荐） | 输入框内容、展开与收起 | 组件代码 | 「只在该组件用的状态不外提」 |
| feature 状态 | 放 `features/<x>/model` 或该 feature 的 store slice（推荐） | 购物车列表、筛选条件 | feature 目录 | 「与 feature 同生命周期的状态不进全局」 |
| 应用级状态 | 放 `app/` 或 `shared/`（推荐） | 当前用户、主题、权限 | 全局 Provider、根布局 | 「跨 feature 的单例状态才全局」 |
| 服务端状态 | 交给请求层缓存，如 query cache（推荐） | 列表、详情来自 API | 请求库配置 | 「服务端数据当缓存管理，不复制进全局 store」 |

服务端状态本质是缓存，不是界面状态。把所有状态塞进一个全局 store，会让任一 feature 的改动触发全局重渲染，也把评审范围扩大到整个前端；全局 store 只放应用级状态。

### 6. 前后端映射与贫血判据

| 前端层 | 后端对应 | 差异 |
|---|---|---|
| View | Interface Adapter 的 Controller 或 View | 前端 View 是声明式的 |
| ViewModel | Application Service 或 UseCase 的输出模型 | 前者持有 UI 状态，后者不持有 |
| UseCase | UseCase | 基本同构 |
| Repository | Repository | 前端 Repository 负责缓存与重试，权重更高 |

如果前端 `model.ts` 的类型与后端表结构一一对应，说明前端没有自己的领域模型；一旦后端改表，前端跟着全崩。这是「前端贫血」的典型症状，前端模型应按界面与用例建模，只保留界面需要的字段与状态。

### 7. 优缺点

优点是表现逻辑可脱离 UI 单测、UI 可替换、feature 自包含、与后端分层同构；代价是类数量增加、绑定调试困难、跨 feature 共享需要纪律、前端团队常缺域层经验而把 API 调用当业务逻辑。

## 项目化示例

- **S 单人、3–5 个页面**：`lib/features/{login,home}/{ui,data}/`，组件局部加 feature 状态，规则 3–5 条，重点是 feature 为第一层、ViewModel 不调 HTTP、状态不全局化。
- **M 团队、SPA 加移动端**：`src/features/<x>/{components,hooks,api,model,index.ts}`、`shared/ui/`、`app/`，规则 6–8 条，重点是唯一出口、shared 无业务语义、服务端状态进 query cache。
- **L 多端、多团队**：每端 `features/<x>/` 独立出口，跨端共享 `packages/ui` 与 `packages/contracts`，规则 8–12 条，重点是一屏一 ViewModel、共享层准入、feature 私有模型不上升。

## 核对

```bash
rg -n "features/.+/(components|hooks|api)" src --glob '!**/index.ts*'
rg -n "fetch\(|axios" src/features/*/ui src/features/*/components
flutter test
```

- ViewModel 能在不渲染界面的测试中验证主要分支。
- 全局 store 的每个字段都有跨 feature 的消费者。
- `shared/ui` 的组件没有 import 业务 model，前端 model 与后端表没有一一对应。

## 反例

| 反例 | 症状 | 后果 | 改法 |
|---|---|---|---|
| ViewModel 上帝对象 | 一个 ViewModel 有几十个字段、十几个方法、数百行 | 无法测试，改动互相牵连 | 拆一屏一 ViewModel，或下沉到 UseCase |
| View 里发请求 | `onPress` 里直接 `fetch` 或调用 API 客户端 | 界面与网络耦合，无法复用与测试 | 移到 Repository，ViewModel 只调 Repository 或 UseCase |
| 域层过度 | 每个 ViewModel 方法都包一层 UseCase | 类爆炸，样板代码淹没有效逻辑 | 只在合并多源、逻辑复杂、被复用时加 UseCase |
| 全局 store 一把抓 | 所有状态进 `store/` | 任一改动触发全局重渲染与全局评审 | 按生命周期分四层，全局只放应用级状态 |

## 边界与指针

- Next、Vite、Vue、Angular 的官方目录树与文件路由归 `stack-js-ts.md`；本册只取 feature 与状态层。
- 组件语义、样式、无障碍、交互实现与组件内部状态的写法归 `../frontend/index.md`；本册只定状态放在哪一层与目录归属。
- API 契约、DTO 与生成类型归 `fullstack.md`；本册只写前后端层映射。
- 后端 MVC、整洁、DDD 与 VSA 的目录归对应 `architecture-*` 分册；目录命名、深度与文件行数阈值归 `principles-and-naming.md`。
- Flutter 官方指南定义分层与组件职责，不规定统一目录树；本册的 Flutter 树是推导，不是官方产物。

## 落地参考（核验日期 2026-12-05）

- Martin Fowler，GUI Architectures 与 Presentation Model：经典 MVC 的视图状态假设、视图逻辑与表现状态的落点、Presentation Model 与 MVVM 的命名关系，https://martinfowler.com/eaaDev/uiArchs.html 。
- Flutter，Guide to app architecture：UI 与 Data 两层、域层可选、View 与 ViewModel 一对一、Repository 是事实源、Service 最底层无状态、UseCase 的适用条件与取舍，https://docs.flutter.dev/app-architecture/guide 。
- React 与 Vue 官方文档不规定目录结构，SPA 的 feature 布局是社区惯例；上述结论核验于 2026-12-05 版文档，框架升级后复核。
