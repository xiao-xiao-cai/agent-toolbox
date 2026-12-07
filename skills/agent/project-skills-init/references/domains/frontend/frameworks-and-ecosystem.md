# 框架与生态差异

读入时机：团队同时维护多个前端栈、做框架或组件库选型、把规范从一套栈迁到另一套、或从 Web 迁到小程序时。

## 适用范围

覆盖跨框架最小集的索引、六个框架在样式/文案/契约与数据/组件/动效五个领域的差异矩阵、各栈组件库对照、shadcn/ui 的三种基底、组件库选型树、Vue 与 React 互迁、Web 迁小程序、Radix 迁 Base UI、以及多栈团队的一致性约束。

不覆盖：样式、组件、状态、契约、动效的完整规则分别归 [styles-and-tokens.md](styles-and-tokens.md)、[accessibility-and-responsive.md](accessibility-and-responsive.md)、[components-and-api.md](components-and-api.md)、[state-and-data.md](state-and-data.md) 与对应领域分册；JS/TS 语法与语言惯用法归 `../../domains/code-style/languages/javascript-typescript.md`；目录、包边界与官方框架树归 [../structure/stack-js-ts.md](../structure/stack-js-ts.md) 与 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)；契约语义、错误码与版本归 [../backend/index.md](../backend/index.md)。本册只回答“不同栈之间哪里不同、选哪套、迁移时先改什么”。

## 规范

### 1. 跨框架最小集（只索引，不展开）

以下十条与框架无关，任何栈都应满足。每条只给判断入口，细则归对应分册。

| # | 最小集规则 | 本册只判断 | 细则归 |
|---|---|---|---|
| 1 | 设计令牌分 primitive 与 semantic 两层 | 是否有单一令牌源 | [styles-and-tokens.md](styles-and-tokens.md) |
| 2 | 组件只消费 semantic token | 是否直接引用基础色值 | 同上 |
| 3 | 文案外置，键按 `{域}.{子域}.{语义}` | 是否有第二套键命名 | [i18n-keys-and-resources.md](i18n-keys-and-resources.md) |
| 4 | 禁止字符串拼接成句 | 是否有跨语言语序风险 | 同上 |
| 5 | 接口类型由契约生成 | 各栈是否从同一契约生成 | [../backend/index.md](../backend/index.md) 与 [contract-and-mock.md](contract-and-mock.md) |
| 6 | 错误统一 problem+json，按 `code` 分支 | 是否按状态码猜文案 | [../backend/api-response-and-errors.md](../backend/api-response-and-errors.md) |
| 7 | 组件分原语、模式、业务、页面四层，依赖单向 | 四层名称是否跨栈一致 | [components-and-api.md](components-and-api.md) |
| 8 | 动效只动 `transform` 与 `opacity`，响应减少动效 | 各栈是否共用动效令牌 | [motion-and-interaction.md](motion-and-interaction.md) |
| 9 | 状态用 `data-*` 暴露 | 是否有跨栈可读的状态属性 | [components-and-api.md](components-and-api.md) |
| 10 | 组件不含外边距 | 间距是否由使用方决定 | [components-and-api.md](components-and-api.md) |

判断标准：一套规范若只能在某一个框架成立，它写的是框架用法，不是工程规范。跨栈后仍应保留大部分约束。

### 2. 六框架 × 五领域矩阵

以下矩阵只列差异，不重复各领域分册的完整规则。React 19、Vue 3.5+、Angular 19+、Svelte 5 为主线近似标注；Solid 与小程序按公开文档与社区实践归纳，涉及第三方库能力处标「未直验」。版本事实核验日期 2026-12-06。

#### 2.1 样式

| 维度 | React 19 | Vue 3.5+ | Angular 19+ | Svelte 5 | Solid | 小程序 |
|---|---|---|---|---|---|---|
| 默认隔离 | 无 | `<style scoped>` | `ViewEncapsulation.Emulated` | 编译期 scoped | 无 | 组件级隔离 |
| 穿透或全局 | 自选方案 | `:deep()` | `::ng-deep`（已废弃） | `:global()` | 自选方案 | `styleIsolation` |
| 全局入口 | 任意 import | `main.ts` import | `angular.json` styles | `app.css` | 任意 import | `app.wxss` |
| 主流方案 | Tailwind、CSS Modules、vanilla-extract | scoped 加 Tailwind | SCSS 加组件样式 | scoped 加 Tailwind | Tailwind、CSS Modules | WXSS 加少量预处理器 |
| 典型陷阱 | 无隔离导致全局污染 | scoped 选不中子组件根节点 | `::ng-deep` 破坏封装 | 未用选择器被编译器删除 | 同 React | 选择器与属性支持受限 |

#### 2.2 文案（i18n）

| 维度 | React | Vue | Angular | Svelte | Solid | 小程序 |
|---|---|---|---|---|---|---|
| 主流库 | i18next、next-intl | vue-i18n | 内置 i18n、ngx-translate | svelte-i18n、typesafe-i18n | i18next、`@solid-primitives/i18n` | 自研、miniprogram-i18n |
| 复数表达 | 键后缀（CLDR）或 ICU | 管道或 ICU | ICU（内置） | 键后缀或 ICU | 随库（未直验） | 视实现 |
| 插值语法 | 双花括号（i18next）或单花括号（ICU） | 单花括号 | 单花括号 | 单花括号（库相关） | 随库（未直验） | 视实现 |
| 运行时或编译时 | 运行时 | 运行时 | 内置为编译时 | 运行时 | 运行时 | 运行时 |
| 类型安全 | `CustomTypeOptions` | 声明合并 | 编译期检查 | 生成类型 | 随库 | 较弱 |
| 多端共用 | ICU 中间格式较稳 | ICU 中间格式较稳 | ICU | ICU | ICU | 受包体限制 |

插值语法不通用：把源文本键与占位符直接复制到另一栈，占位符会原样输出。多端共用时以 ICU 作为中间格式，或建立显式转换层。

#### 2.3 契约与数据

| 维度 | React | Vue | Angular | Svelte | Solid | 小程序 |
|---|---|---|---|---|---|---|
| 类型生成 | openapi-typescript、orval | 同 | 同（可生成 TS） | 同 | 同 | 较弱，常手写 |
| 请求与缓存 | TanStack Query、SWR | TanStack Query、VueQuery | HttpClient 加 RxJS | TanStack Query | TanStack Query（solid-query） | `wx.request` 封装 |
| 表单与校验 | react-hook-form 加 Zod | vee-validate 加 Zod | Reactive Forms | superforms 加 Zod | modular-forms 加 Zod（未直验） | 手写 |
| Mock | MSW | MSW | MSW | MSW | MSW（未直验） | 无 Service Worker，需请求层开关 |

小程序是例外：没有 Service Worker，MSW 不可用，Mock 只能靠请求层开关；因此更依赖契约生成的类型保证 Mock 与真实结构一致。

#### 2.4 组件

| 维度 | React | Vue | Angular | Svelte | Solid | 小程序 |
|---|---|---|---|---|---|---|
| 组件定义 | 函数 | SFC 或函数式 | 类或 standalone | `.svelte` | 函数，只运行一次 | 自定义组件 |
| Props | 解构加类型 | `defineProps<T>()` | `input()` signal | `$props()` | props 取值器 | `properties` |
| 事件 | `onX` 回调 | `defineEmits` 加 `@x` | `output()` | 回调 prop | 回调 prop | `triggerEvent` |
| 插槽或子内容 | `children` | `<slot>` 与具名插槽 | `<ng-content>` | `<slot>` 或 snippet | `children` 辅助函数 | `<slot>`，动态具名受限 |
| 双向绑定 | 受控 `value` 加 `onChange` | `v-model` | `[(ngModel)]` 或 model signal | `bind:value` | 信号加回调 | `model:value`（基础库相关） |
| 组合原语 | hooks | composables | services 与 signals | runes | signals 与 stores | behaviors |
| 复合组件 | Context 加子组件挂载 | `provide/inject` | DI 加 `ng-template` | `setContext` | Context 加子组件 | relations |

Solid 的组件函数只运行一次，props 需要保持取值器形式；解构会丢失响应性。Angular 的 signal 派生与 React 的每次渲染重新求值是两种心智模型，迁移时不要照搬依赖数组。

#### 2.5 动效

| 维度 | React | Vue | Angular | Svelte | Solid | 小程序 |
|---|---|---|---|---|---|---|
| 内置能力 | 无 | `<Transition>`、`<TransitionGroup>`（含 FLIP） | `@angular/animations` | `svelte/transition` 加 `animate`（含 FLIP） | 无 | 无 |
| 主流库 | Motion、GSAP | Motion Vue、GSAP | GSAP、原生 CSS | 内置为主 | solid-transition-group、Motion、GSAP（未直验） | CSS 为主 |
| View Transitions | 可用，注意 RSC 边界 | 可用 | 可用 | 可用 | 可用（浏览器 API） | 不支持 |
| 列表 FLIP | 需库或手写 | 内置 | 需手写 | 内置 `animate:flip` | 需库或手写 | 不支持 |
| 减少动效 | 手动 | 手动 | 手动 | 手动 | 手动 | 需自行判断媒体查询 |

若列表增删动画是核心体验，Vue 与 Svelte 的零成本 FLIP 是真实工作量差异；React 与 Solid 需要引入库或手写测量、反向变换与播放入口。

### 3. 组件库与 shadcn 三基底

#### 3.1 按定制深度分层

| 层 | 代表 | 分发方式 | 能改什么 | 代价 |
|---|---|---|---|---|
| 源码分发 | shadcn/ui | CLI 复制源码进仓库 | 全部 | 上游更新需手动合并 |
| 无样式原语 | Radix、Base UI、React Aria | npm 包 | 样式与有限结构 | 需自建全部视觉 |
| 完整组件加主题 | MUI、Ant Design、Element Plus、Vuetify | npm 包 | 主题变量与部分插槽 | 深度定制需对抗抽象 |
| 纯 CSS 框架 | Bootstrap、Bulma | npm 或 CSS | 覆盖样式 | 与现代组件模型脱节 |

#### 3.2 各栈对应物

| 栈 | 源码分发 | 无样式原语 | 完整库 |
|---|---|---|---|
| React | shadcn/ui | Radix、Base UI、React Aria | MUI、Ant Design、Mantine |
| Vue | shadcn-vue（社区移植） | Reka UI（Radix 的 Vue 移植） | Element Plus、Naive UI、Vuetify |
| Angular | 无成熟对应物 | Angular CDK（行为原语） | Angular Material、NG-ZORRO |
| Svelte | shadcn-svelte（社区移植） | Bits UI（Base UI 的 Svelte 移植） | Skeleton |
| 小程序 | 无 | 无 | TDesign、Vant Weapp |

`shadcn-vue` 与 `shadcn-svelte` 是社区移植，不是官方项目；基底、更新节奏与 React 版不同步，不能假设 API 一致。Angular 生态没有成熟的源码分发层，最接近的是只提供行为、不含样式的 Angular CDK。

#### 3.3 shadcn 的三种基底

| 基底 | 包名 | 成为基底的时间 |
|---|---|---|
| Base UI | `@base-ui/react` | 2025-12 加入，2026-07 起默认 |
| Radix | `radix-ui`（2026-02 起统一包） | 2023 起，未被废弃，存量无需迁移 |
| React Aria | `react-aria-components` | 2026-07，国际化与无障碍细节最强 |

基底对应的 `asChild`/`render` 写法、Base UI Button 的 `role` 约束与链接按钮用 `buttonVariants()` 的结论归 [components-and-api.md](components-and-api.md)；本册只记时间线、包名与跨栈选型，不重复组件 API 规则。

#### 3.4 选型树

```text
① 已有设计系统？
   有 → 无样式原语（Base UI / Radix / React Aria）加自建视觉
   无 → ②
② 需要深度品牌定制？
   需要 → shadcn/ui（源码归团队维护）
   不需要 → 完整库（MUI / Ant Design / Element Plus）加主题
③ 多语言、复杂日期数字、无障碍要求极高？
   是 → React Aria
④ 团队能接受维护组件源码？
   能 → shadcn/ui；不能 → 传统 npm 包
```

选型顺序不从“哪个好看”开始，而从设计系统、定制深度、无障碍与维护成本开始。

#### 3.5 跨栈一致性

- 令牌只有一份来源，各栈消费同一组 CSS 变量或生成的 token 文件。
- 文案键命名规则跨栈一致，即使复数与插值语法不同。
- 契约只有一份，各栈从同一来源生成类型；不在各栈手写镜像。
- 四层组件命名与动效令牌跨栈一致，便于人员流动与代码搜索；实现机制各用各的。
- 不要求四栈的样式隔离机制一致；要求边界表达方式一致，例如 `data-*` 状态、语义类名与单向依赖。

### 4. 迁移

#### 4.1 Vue 迁 React

| 项 | 处理 |
|---|---|
| `v-model` | 改为 `value` 加 `onChange`，补 `defaultValue` 支持非受控 |
| `<slot>` | 改为 `children` 或具名 props |
| `<style scoped>` | 改为 CSS Modules 或 Tailwind，不假设样式仍自动隔离 |
| `provide/inject` | 改为 Context |

#### 4.2 React 迁 Vue

| 项 | 处理 |
|---|---|
| `children` | 改为插槽 |
| `useEffect` | 改为 `watch`、`watchEffect` 或 `onMounted` |
| Context | 改为 `provide/inject`，注意原始值不响应，需 `ref` |
| `forwardRef` | 改为 `useTemplateRef` 或 `defineExpose` |

#### 4.3 Web 迁小程序

| 项 | 处理 |
|---|---|
| DOM API | 不可用，改用 `createSelectorQuery` |
| CSS 选择器 | 不支持 `*`、部分伪类与属性选择器 |
| MSW | 不可用，改为请求层 mock 开关 |
| View Transitions | 不支持，改用 CSS 动画 |
| 包体积 | 主包约 2MB 限制，组件库按需引入 |
| 文案 | 按分包加载，避免主包膨胀 |

#### 4.4 Radix 迁 Base UI

| 项 | 处理 |
|---|---|
| `asChild` | 改为 `render` prop，逐组件改写，无批量 CLI |
| 包引用 | `@radix-ui/react-*` 改为 `radix-ui` 统一包，或 `@base-ui/react` |
| 样式 | 八种命名样式替代旧 Default 与 New York |
| 行为差异 | 先迁一个完整组件，输出行为变更报告，再批量推进 |

迁移前先列出所有框架特有 API 的使用点；先迁一个完整 feature 作为样板，保留旧实现一个版本周期便于对照。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 跨栈规范基底 | 先落十条最小集，再谈各栈实现（必须） | 两个以上前端栈 | 各栈组件、令牌、键表 | 「最小集跨栈一致，实现各自最优」 |
| 组件库层级 | 按设计系统与定制深度选层（推荐） | 新项目或换库 | 设计系统、品牌要求 | 「有设计系统用无样式原语，否则按定制深度选」 |
| shadcn 基底 | 写入 README 并锁定（必须） | 使用 shadcn/ui | 依赖清单、初始化命令 | 「基底为 Base UI / Radix / React Aria，不混用示例」 |
| 元素替换 | 所选基底决定 `asChild` 或 `render`（必须） | 有触发元素替换 | 组件源码、基底 | 「按基底写替换 API，不复制另一基底示例」 |
| 链接按钮 | 不用 Base UI Button 渲染链接（必须） | 按钮样式链接 | 组件源码、可访问性检查 | 「`buttonVariants()` 套 `<a>`」 |
| 样式隔离 | 各栈保留自身机制，只统一边界表达（推荐） | 多栈并存 | 样式入口、构建配置 | 「不强制统一 CSS Modules」 |
| 文案中间格式 | 多端共用时选 ICU（推荐） | Web 与小程序或 App 共用 | 资源文件、库支持 | 「以 ICU 为中间格式，或建转换层」 |
| 契约类型 | 各栈从同一契约生成（必须） | 多栈消费同一 API | 契约文件、生成命令 | 「类型由契约生成，不手写镜像」 |
| 迁移顺序 | 先样板 feature，再批量（推荐） | 跨框架迁移 | 迁移计划、对照记录 | 「一个 feature 验收后再推广」 |
| 动效能力 | 先问浏览器原生能否实现（推荐） | 选动效库 | 目标浏览器、交互需求 | 「原生够用不引库，FLIP 按栈成本评估」 |

## 项目化示例

多栈团队：React 后台、Vue 运营页、微信小程序。令牌与契约各只有一份来源；文案键统一按 `{域}.{子域}.{语义}`，多端共用部分以 ICU 为中间格式；React 后台用 shadcn/ui 的 Base UI 基底，链接样式按钮用 `buttonVariants()` 套 `<a>`；Vue 运营页保留 `<style scoped>`，不强行改成 CSS Modules；小程序按分包加载文案与组件库，请求层保留 mock 开关。四层组件名称保持一致，各栈的样式隔离机制各自保留。

反例：把 React 的 `asChild` 示例复制到 Base UI 项目；把 i18next 的双花括号文案直接给 vue-i18n；要求 Vue 项目放弃 scoped 改用 CSS Modules；在小程序里依赖 MSW 与 View Transitions。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 把一套框架写法当跨栈规范 | 换栈即失效，规范不可移植 | 先写最小集，再写各栈实现 |
| 假设 shadcn-vue 与 shadcn/ui 同步 | API 与基底不一致，升级踩空 | 按社区移植的实际版本核对 |
| Radix 项目因新默认仓促迁 Base UI | 大量无收益改动 | 存量保留，新组件按基底选择 |
| 在 Base UI 上写 `asChild` | 不生效也不报错，行为静默丢失 | 改为 `render` |
| Base UI Button 渲染链接 | 屏幕阅读器不再播报链接 | `buttonVariants()` 套 `<a>` |
| 把 i18next 文案直接给 Vue | 占位符原样输出 | ICU 中间格式或转换层 |
| 迁移时只改语法不改心智模型 | 响应性、依赖与生命周期错误 | 先理解目标框架的响应模型 |

## 核对清单

- [ ] 十条最小集在各栈均有落地，且有单一令牌、键表与契约来源
- [ ] 已确认组件库层级与 shadcn 基底，并写入项目文档
- [ ] 元素替换 API 与基底一致，没有混用 `asChild` 与 `render`
- [ ] 链接样式按钮使用 `buttonVariants()` 套 `<a>`
- [ ] 多端文案以 ICU 或显式转换层共用，未直接复制占位符语法
- [ ] 各栈契约类型由同一来源生成，未手写镜像
- [ ] 跨栈组件命名与动效令牌一致，样式隔离机制各自保留

## 边界与指针

- 样式、token 与主题归 [styles-and-tokens.md](styles-and-tokens.md)，可访问性判定归 [accessibility-and-responsive.md](accessibility-and-responsive.md)；本册只比较隔离机制与方案差异。
- 组件层级、API、受控模式与组合归 [components-and-api.md](components-and-api.md)；本册只比较组件模型。
- 状态、请求、缓存、错误态与 URL 归 [state-and-data.md](state-and-data.md)；本册只比较数据层选型。
- 文案键、复数、插值与服务端文本归 [i18n-keys-and-resources.md](i18n-keys-and-resources.md)；格式化归 `i18n-formatting-and-locale.md`，回退归 `i18n-fallback-and-testing.md`，文档站多语言归 [../docs/index.md](../docs/index.md)。
- 契约、错误码、版本与鉴权归 [../backend/index.md](../backend/index.md)；目录与官方框架树归 [../structure/stack-js-ts.md](../structure/stack-js-ts.md)；JS/TS 语法归 `../../domains/code-style/languages/javascript-typescript.md`。

## 落地参考（核验日期 2026-12-06）

- shadcn/ui 基底时间线：Base UI 2025-12 加入、2026-07 起默认；React Aria 2026-07；Radix 未被废弃，存量无需迁移；`radix-ui` 统一包自 2026-02。来源为 shadcn 更新记录与 themes.dev 梳理，核验日期 2026-12-06。
- Base UI 的 `render` 与 Radix 的 `asChild` 语义不同；Base UI Button 始终设置 `role="button"`，链接样式按钮需另用 `<a>`。来源为两库组件文档与 themes.dev，核验日期 2026-12-06。
- Angular `::ng-deep` 标注为 deprecated；Vue `defineModel` 自 3.4+；Svelte 5 使用 `$props`、`$bindable` 与 snippet。来源为各框架官方文档，核验日期 2026-12-06。
- Solid 的组件只运行一次、props 取值器、`Show`/`For`、`children` 辅助函数来自 Solid 官方文档；其 i18n、表单、动效库能力按社区文档归纳，标「未直验」，核验日期 2026-12-06。
- 小程序选择器限制、`model:value` 的基础库依赖、主包约 2MB 限制来自微信开放文档；具体额度与基础库版本以官方发布页为准，核验日期 2026-12-06。
- 动效库体积与能力为第三方测量或社区归纳，标「未直验」；选型前以目标版本实测为准，核验日期 2026-12-06。
- 框架版本号用 React 19、Vue 3.5+、Angular 19+、Svelte 5 作主线近似标注，未逐一核验各补丁版本；具体约束以各框架发布页为准。
