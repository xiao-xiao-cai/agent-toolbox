# 前端规范（模块入口）

读入时机：命中前端组件、状态、样式、主题、路由、数据获取、表单、可访问性、动效、性能、locale 资源、翻译调用、格式化、多语言、RTL 或多端迁移时。

本模块是前端规范全集，不是项目规则。国际化已并入本模块，不设独立入口；先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条。组件目录、feature 布局、导入方向与状态层归 `../structure/architecture-presentation.md`。

## 先选分册（基础三册 = `principles-and-quality`、`components-and-api`、`state-and-data`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有前端项目 | 基础三册 | 样式、可访问性 | — |
| 有设计系统、主题或组件库 | 基础三册 + `styles-and-tokens` + `accessibility-and-responsive` | `frameworks-and-ecosystem`、`motion-and-interaction` | — |
| 有表单、复杂交互或多步流程 | 基础三册 + `forms-and-validation` | `accessibility-and-responsive` | — |
| 有服务端渲染、RSC 或同构 | 基础三册 + `contract-and-mock` + `performance-and-loading` | 组件、框架 | — |
| 移动端、桌面端、小程序或多端复用 | 基础三册 + 样式 + 可访问性 + `frameworks-and-ecosystem` | 性能、契约 | — |
| 有可访问性、合规或键盘主链 | 基础三册 + `accessibility-and-responsive` | 样式、动效 | — |
| 有动效、转场或滚动效果 | 基础三册 + `motion-and-interaction` + 样式 + 可访问性 | 性能 | — |
| 有 CWV、包体或首屏目标 | 基础三册 + `performance-and-loading` | 动效、契约 | — |
| 多框架、多栈或迁移 | `frameworks-and-ecosystem` + 命中的领域分册 | — | — |
| 只有页面草稿、尚无组件 | `principles-and-quality` + `components-and-api` | `state-and-data` | 样式细节 |

国际化分组（单语也读资源册；第 4–5 轮提问仅在此组命中时进入）：

| 语言画像 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 单语，但文案集中或有多模块 | `i18n-keys-and-resources` | `i18n-formatting-and-locale` | 回退、翻译流程 |
| 双语或多语 | 三册全读 | — | — |
| 有日期、金额、时区或 RTL | `i18n-formatting-and-locale` | `i18n-fallback-and-testing` | 资源细节 |
| 有翻译平台、多端共用或外包翻译 | 三册全读 | — | — |

## 管什么、不管什么

管：组件职责与 API、共享组件与业务组件、服务端与客户端边界、状态事实源与数据获取、请求缓存与错误态、表单与校验、语义 token、主题映射、样式层序与第三方覆盖、焦点与键盘、可访问名称、响应式与缩放、动效与转场、性能与加载、产品界面 i18n（键、资源、格式化、回退）、框架差异与迁移。

不管：页面与组件的物理目录、feature 布局、导入方向与状态层归 `../structure/index.md` 与 `../structure/architecture-presentation.md`；API 设计、错误码、错误体成员、分页协议与版本头语义归 `../backend/index.md`；测试分层、用例选择与 CI 门禁归 `../testing/index.md`；构建、CDN、缓存头、部署与发布归 `../operations/index.md`；文档站的多语言覆盖、回退与术语归 `../docs/index.md`；文案的产品语气、术语表与品牌用词由产品与本地化负责人决定；服务端鉴权、注入与基础设施安全归后端与运维模块。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 组件 | 层级、职责、共享准入、props 与事件、可访问名称 | 组件源码、story、使用点 |
| 状态 | 服务端、全局、路由、表单、局部 UI 的事实源 | store、hooks、路由、缓存 |
| 数据 | 请求位置、查询键、缓存、失效、错误与重试 | API client、查询库、组件 |
| 样式 | token 层、主题映射、层序、第三方覆盖、加载顺序 | CSS 变量、主题文件、入口样式 |
| 可访问性 | 语义、名称、焦点、键盘、错误关联、缩放 | 组件、浏览器、读屏 |
| 动效与性能 | 时长与缓动来源、属性、减少动效、CWV 与包体 | 样式、动效封装、RUM、Lighthouse |
| 国际化 | 支持语言、默认语言、键策略、资源、格式化、回退 | locale 目录、i18n 配置、调用点 |
| 框架 | 框架与版本、组件模型、样式隔离、迁移点 | 依赖清单、构建配置、组件源码 |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 2–5 轮推进，每轮 1–3 个；第 4–5 轮只在国际化信号命中时进入。
1. 写画像：渲染形态、设计系统与组件库、状态与数据、表单、主题、可访问性、动效、性能目标、语言范围、框架与多端。
2. 按上表选分册；简单项目 3 个，设计系统或多端通常 4–7 个，国际化另加 1–3 个。
3. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`；视觉值只写 token 与映射，不写单页硬编码。
4. 压缩成 5–12 条；物理目录、导入方向与状态层用指针交给 structure；契约语义用指针交给 backend。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [principles-and-quality.md](principles-and-quality.md) | 定规范深度、跨域优先级与提交发布门禁时 |
| [styles-and-tokens.md](styles-and-tokens.md) | 定层序、token、主题、隔离方案与第三方覆盖时 |
| [accessibility-and-responsive.md](accessibility-and-responsive.md) | 定 WCAG、语义、焦点、键盘、缩放与组件模式时 |
| [components-and-api.md](components-and-api.md) | 定组件职责、共享准入、变体、受控与组件库时 |
| [state-and-data.md](state-and-data.md) | 定状态事实源、请求、缓存、错误态、竞态与 URL 时 |
| [forms-and-validation.md](forms-and-validation.md) | 定表单状态、校验、错误映射与提交时 |
| [contract-and-mock.md](contract-and-mock.md) | 定类型生成、错误归一化、Mock、弃用采用与流式时 |
| [performance-and-loading.md](performance-and-loading.md) | 定 CWV、SSR、包体、图片字体与缓存时 |
| [motion-and-interaction.md](motion-and-interaction.md) | 定动效分层、令牌、转场、滚动与减少动效时 |
| [frameworks-and-ecosystem.md](frameworks-and-ecosystem.md) | 比较多框架、选组件库或迁移时 |
| [i18n-keys-and-resources.md](i18n-keys-and-resources.md) | 定语言范围、命名空间、键、复数、服务端文本与提取时 |
| [i18n-formatting-and-locale.md](i18n-formatting-and-locale.md) | 定日期、金额、时区、协商、RTL 与排序时 |
| [i18n-fallback-and-testing.md](i18n-fallback-and-testing.md) | 定回退、缺键、伪语言、翻译流程与多语言矩阵时 |

## 建 Skill 判定

- 只有一两句「组件放 `components/`」「用某个状态库」：写进 AGENTS.md，不建 Skill。
- 有设计系统、多端复用、复杂状态、表单主链、可访问性、动效、性能预算、多语言或框架迁移，且误判代价高：建 Skill；把主题切换、键盘主链、请求四态、缺键回退写进完成条件。
- 只有技术选型、没有组件与页面：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。
- i18n 默认并入 `frontend`；只有独立 owner、独立翻译流程或平台、独立验收、触发语料无法合并时，才拆 `frontend-i18n`。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把物理目录写进前端模块 | 与 structure 双重维护 | 目录与依赖方向归 structure，本模块只写语义 |
| 把服务端状态放进全局 store | 缓存与失效失控 | 服务端状态交给查询层 |
| 只写样式值，不写 token | 主题切换失效 | 写语义 token 与映射 |
| 只测快照，不测键盘与读屏 | 可访问性回归 | 键盘主链与可访问名称核对 |
| 把错误文案硬编码 | 多语言与一致性差 | 用错误码映射翻译键 |
| 只写组件清单，不写职责与 API | 组件语义无法判定 | 写职责、识别信号与 API 约束 |
| 把 i18n 当第二个模块再读一遍 | 入口重复、规则漂移 | 从前端入口的国际化分组选三册 |
| 把参考文档整段搬进项目 Skill | 触发后读不完 | 按画像压成 5–12 条 |

## 来源与核验

整理自参考目录《前端开发规范体系》总览与样式、国际化、前后端协作、组件、动效、框架对照六份文档，React、Vue、Angular、Svelte 官方文档，WCAG 2.2、WAI-ARIA Authoring Practices、MDN、ECMA-402 与 Unicode CLDR、web.dev Core Web Vitals，以及 2026-12-06 版项目目录结构调研稿的表现层章节。版本、Baseline 与库默认值以各分册「落地参考」的核验日期为准；组件数量、规则条数、包体预算与文本膨胀阈值标「经验值（非标准）」；社区做法标「惯例」。
