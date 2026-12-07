# 组件分层与组件 API

读入时机：新增或调整页面、布局、业务组件与共享组件；设计组件 props、事件与插槽；判断共享准入、受控模式、元素替换、变体、文档与组件库选型时。

## 适用范围

覆盖四层组件的职责与允许依赖、跨框架命名、变体与尺寸枚举、受控与非受控、组合优于配置、props 与 render prop 阈值、`asChild` 与 `render` 替换、`className` 透传边界、ref 与类型、`data-*` 状态、复用三法则与提升路径、Storybook 状态覆盖、成熟度与 semver、组件库选型与 shadcn 三种基底。物理目录、feature 布局、导入方向与唯一出口归 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)；框架官方目录树与文件路由归 [../structure/stack-js-ts.md](../structure/stack-js-ts.md)；组件可访问性模式归 `accessibility-and-responsive.md`；样式分层、token、主题与 `className` 的视觉边界归 `styles-and-tokens.md`；状态归属、请求与缓存归 [state-and-data.md](state-and-data.md)；表单状态、校验与提交归 [forms-and-validation.md](forms-and-validation.md)；文案与翻译键归 `i18n-keys-and-resources.md`；契约类型、错误归一化与 Mock 归 `contract-and-mock.md`；多框架对照与迁移归 `frameworks-and-ecosystem.md`；API 契约与错误码归 [../backend/index.md](../backend/index.md)。

## 规范

### 1. 四层组件与依赖方向

层名可以随项目变化，职责与依赖方向不变。

| 层 | 职责 | 识别信号 | 允许依赖 |
|---|---|---|---|
| 页面 | 解析路由参数、组装区域、选择数据、承载页面级错误与权限入口 | 与一条路由对应 | 布局、业务、共享 |
| 布局 | 页头页脚、导航、区域划分、内容插槽与全局提示位 | 多个页面共用同一外壳 | 共享；业务内容由页面注入 |
| 业务 | 一个领域用例的界面组合，如订单列表、结算表单 | 名称或 props 含业务名词与字段 | 共享、领域模型与接口 |
| 共享 | 原语（`Button`、`Input`、`Dialog`）与模式（`SearchBar`、`DataTable`、`FormField`） | 换一个业务仍然成立 | 令牌、工具函数、更底层共享 |

共享层内部再分原语与模式：原语只负责交互与外观，模式由原语组合解决通用 UI 问题，两层都不含业务词汇。依赖只能向下：共享不得导入业务或页面，业务不得导入其他 feature 的内部组件，布局不得导入业务内部实现。物理层级与 lint 强制归 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)，本册只判断组件语义与 API。

### 2. 跨框架命名

| 对象 | React / Solid | Vue | Angular | Svelte |
|---|---|---|---|---|
| 文件 | `PascalCase.tsx` | `PascalCase.vue` | `kebab-case.component.ts` | `PascalCase.svelte` |
| 组件名 | `PascalCase` | `PascalCase`，模板可用 kebab | `PascalCase` 类名 | `PascalCase` |
| 目录 | 与组件同名 | 同 | 同 | 同 |
| 测试 | `Component.test.tsx` | `Component.spec.ts` | `component.component.spec.ts` | `Component.test.ts` |
| 故事 | `Component.stories.tsx` | `Component.stories.ts` | `component.stories.ts` | `Component.stories.svelte` |
| 样式 | `Component.module.css` | `<style scoped>` | `component.component.css` | `<style>` |

| 类别 | 规则 | 正例 | 反例 |
|---|---|---|---|
| 布尔 prop | 形容词或 `is/has/can` 前缀，全项目统一一种 | `disabled`、`isLoading` | 同一语义混用 `disabled` 与 `loading` |
| 事件回调 | React 用 `on` 加动词；Vue/Angular/Svelte 用 kebab 事件 | `onOpenChange`、`@open-change` | 把内部处理器 `handleClick` 当 prop 名 |
| 变体与尺寸 | 单一 `variant`、`size` 枚举 | `variant="danger"`、`size="sm"` | `primary`、`isPrimary`、`type="primary"` 并存 |
| 插槽 | 语义化 kebab 名称 | `#header`、`#empty` | `#slot1`、`#content2` |
| 复合组件 | `Parent.Child` | `Tabs.List`、`Select.Item` | 平铺 `TabsList`，失去归属 |
| 测试定位 | 优先角色、名称与标签 | `getByRole('button', { name: '提交' })` | 首选 `data-testid`，与 DOM 结构耦合 |

框架组件模型、双向绑定与插槽的差异归 `frameworks-and-ecosystem.md`；本册只要求命名与 API 语义在框架之间保持一致。

### 3. 变体、布尔与组合

| 信号 | 处理 | 反例 |
|---|---|---|
| 一个视觉维度有三个及以上互斥取值 | 用 `variant` 或 `size` 枚举，让非法组合不可表达 | `primary`、`danger`、`ghost` 三个布尔并存 |
| 只存在真二元开关 | 才用布尔，如 `disabled`、`loading` | 把外观差异也做成布尔 |
| 尺寸、色调、密度各自独立 | 拆成正交枚举 | `largeDanger` 这类组合值 |
| 两个布尔互斥 | 合并为一个枚举 | `isOpen` 与 `isClosed` 同时出现 |
| 布局或内容结构不同 | 用 `children`、具名插槽或复合组件 | `renderHeader` 与 `headerTitle` 并存 |
| 只有一处使用的定制 | 留在调用方组合，组件不加 prop | 为单个页面加 `showOrderHint` |
| 变体数量超过五个 | 评估拆分组件或改用组合（经验值（非标准）） | 一个按钮支持十余种外观 |

配置项持续增长通常说明组件承担了两个层级。props 超过十二个、出现三个以上 `renderX`、或某个 `mode` 的每个分支渲染完全不同结构时，优先拆分组件或改用复合组件，不继续加参数。变体按语义命名，不按颜色或实现命名：`danger` 能跨主题映射，`red` 把实现锁死。

### 4. 受控与非受控

| 模式 | API | 适用 |
|---|---|---|
| 受控 | `value` 加变更回调 | 需要外部校验、联动、持久化或重置 |
| 非受控 | `defaultValue` 加内部状态 | 简单输入、一次性表单 |
| 双模式 | `value?`、`defaultValue?` 加变更回调 | 组件库或共享输入 |

业务组件只提供一种模式，并在组件说明首屏写清；共享输入或组件库允许双模式，但内部状态只能在不传 `value` 时生效，受控时不得再存一份内部副本。同时暴露 `value` 与 `defaultValue` 却未实现双模式语义，会让调用方无法判断哪一个是事实源。需要外部重置时用 `key` 重挂载或显式重置 API，不用把 props 同步进 state；props 变化后派生状态属于常见不同步来源。

### 5. 元素替换、透传与类型

| 原语库 | 机制 | 用法 | 陷阱 |
|---|---|---|---|
| Radix UI | `asChild` | `<Trigger asChild><a href="...">链接</a></Trigger>` | 子元素必须是单一元素且能接收 ref |
| Base UI | `render` prop | `<Trigger render={<a href="..." />}>链接</Trigger>` | 从 Radix 迁移时 `asChild` 不生效，需逐个改写 |
| React Aria | `render` prop 或 `as` | `<Button render={(props) => <a {...props} />}>` | 类型推导更复杂，需按库版本核对 |

- 必须：`className` 只接受布局类（外边距、定位、栅格位置）与一次性页面级微调；不得用它覆盖组件内部颜色、内边距与字号。同一个覆盖在三个以上调用点重复出现时，补 `variant` 而不是继续透传（经验值（非标准））。
- 必须：未知 props 透传到根元素，合并 `className` 与 `style`，不吞掉 `aria-*`、`data-*` 与 `ref`。
- 必须：props 类型导出，禁止 `any`；事件使用框架原生类型；React 19 起 `ref` 可直接作为 prop，不再需要 `forwardRef`。
- 推荐：状态用 `data-*` 暴露，如 `data-state`、`data-disabled`、`data-slot`，供样式与测试稳定匹配，不用类名拼接表达状态。
- 组件库基底必须与项目一致：shadcn/ui 自 2026-07 起默认 Base UI，Radix 与 React Aria 仍是一等基底，示例中的 `asChild` 贴到 Base UI 组件上不会生效；Base UI 的 `Button` 始终设置 `role="button"`，不要用 `render` 把按钮渲染成链接，链接样式应把 `buttonVariants()` 套在 `<a>` 上。版本事实归 `frameworks-and-ecosystem.md` 并在生成前复核。

### 6. 服务端与客户端边界

| 关注点 | 规范 | 失败表现 |
|---|---|---|
| 边界位置 | 默认在服务端执行，只有交互、浏览器 API 与客户端状态的叶子组件标客户端（推荐） | 整页进入客户端包，首屏依赖变大 |
| 可序列化 props | 只传字符串、数字、布尔、`null`、数组与普通对象；日期等类型按框架支持确认 | 传函数、类实例或 DOM 引用时报错或静默丢失 |
| 敏感数据 | 密钥、内部标识与未脱敏字段不进入客户端组件 props | 内部结构随产物公开 |
| 数据获取 | 首屏在服务端取，交互后的增量请求在客户端发起，同一资源不在两层各取一次 | 首屏渲染两次请求，缓存互相覆盖 |
| 缓存边界 | 服务端请求缓存与客户端查询缓存分别定义失效 | 一侧失效，另一侧仍显示旧值 |
| 水合 | 首屏输出与客户端首次渲染一致，易变来源延迟到挂载后读取 | 水合警告与界面闪回 |

可序列化的准确范围由框架版本决定，跨边界前按官方文档核对，不把闭包、Promise 与类实例当作普通值传递。构建期注入且以公开前缀暴露的变量会进入客户端产物，密钥治理归 [../operations/config-and-secrets.md](../operations/config-and-secrets.md)，本册只管它是否进入 props。首屏读取本机时间、随机数、语言或视口宽度是水合不一致的常见来源，确需展示时先输出稳定占位，再在挂载后替换。客户端叶子的范围尽量小，交互状态与浏览器 API 留在叶子内部，不把整个页面标记为客户端组件。

### 7. 复用边界与提升路径

| 规则 | 内容 |
|---|---|
| 三次法则 | 同一 UI 片段在三处出现且语义相同才抽取；两处先复制并观察形状 |
| 语义同源 | 只有「看起来像」不算，必须「含义相同」；商品卡片与文章卡片不是同一组件 |
| 变更同向 | 抽取前判断未来是否一起改；不会一起改就保持独立 |

以下情况不抽：只有两处使用；语义不同但视觉相似；其中一处是临时需求；抽取需要八个以上 props 才能覆盖差异；跨 feature 但领域模型不同，此时只抽展示层，不抽业务层。提升路径为：feature 私有 → `shared/ui` → 独立包 → 公开组件库。每次提升都要补文档与用例：进共享层补 story、props 文档与单测；进独立包再加 semver、CHANGELOG 与导出清单；进公开库再加弃用策略、迁移指南与无障碍审计。只提升代码不提升文档，是最常见的提升失败。共享组件还要有 owner、独立用例与可访问性基线，否则会退化为无主杂物间。

### 8. 文档、成熟度与版本

| Story 状态 | 要求 | 说明 |
|---|---|---|
| Default | 必须 | 最常用形态 |
| variant × size | 必须 | 可用 controls 覆盖组合，但每种至少一个静态 story |
| Loading | 有异步时必须 | 验证骨架与禁用态 |
| Empty | 列表类必须 | 空状态是最高频遗漏 |
| Error | 有请求时必须 | 错误提示与重试入口 |
| Disabled | 推荐 | 验证不可点击与视觉可辨识 |
| 长内容与溢出 | 推荐 | 换行、截断与文本膨胀 |
| RTL | 支持 RTL 时可选 | 方向与镜像 |
| 键盘焦点 | 推荐 | 用 play 函数验证 Tab 顺序与焦点环 |

Story 格式用 CSF 3；自动文档通过 `tags: ['autodocs']` 启用；交互测试用 play 函数。每个导出组件标注成熟度：`experimental` 无兼容承诺，`stable` 破坏性变更需 major，`deprecated` 提供替代与移除时间。独立包按 semver：删除或重命名 prop 升 major，新增可选 prop 升 minor，修样式 bug 升 patch；禁止静默改变行为，视觉变更也要进 CHANGELOG；弃用至少保留一个 minor 版本并给迁移写法。

### 9. 组件库选型

先排除明显不适用，再比较剩余两三种：是否需要深度品牌定制；是否多语言且日期数字密集；团队是否接受组件源码归自己维护；是否已有设计系统。完整组件库适合中后台快速交付，无样式原语适合自建设计系统，源码分发适合深度定制但要把上游更新与本地改动的合并成本算进去。

| 库 | 模型 | 可定制性 | 无障碍 | 适用 |
|---|---|---|---|---|
| shadcn/ui | 源码分发 | 最高，代码归项目 | 取决于基底 | 深度品牌定制、Tailwind 项目 |
| Radix UI | 无样式原语加 `asChild` | 高 | 强 | 自建设计系统 |
| Base UI | 无样式原语加 `render` | 高 | 强 | shadcn 默认基底、活跃开发 |
| React Aria | 无样式原语与 hooks | 高 | 最强 | 多语言、复杂日期数字、无障碍要求高 |
| MUI、Ant Design | 完整组件加主题 | 中 | 强到中上 | 中后台、表单表格密集 |
| Element Plus、Vuetify | 完整组件 | 中 | 中 | Vue 中后台 |

shadcn/ui 的三种基底是 Base UI、Radix 与 React Aria；复制示例前先确认示例使用哪套基底，不能把不同基底的 API 混写。组件源码进入项目后，上游更新需要重新拉取并合并本地改动，这项维护成本要计入选型，不把源码分发当成免费组件库。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 层级划分 | 页面、布局、业务、共享四层，职责按语义定（必须） | 有页面与复用组件 | 组件职责、使用点 | 「四层职责各归其位」 |
| 共享准入 | 两处以上实际调用、API 稳定、有 owner 与用例（必须） | 准备进共享层 | 调用点、props 变更记录 | 「两项准入写进组件说明」 |
| 抽取时机 | 第三处重复且语义相同再提取（可选） | 第二处调用出现 | 重复代码、使用点差异 | 「先复制观察，形状收敛再提取」 |
| 变体策略 | 三个以上互斥取值用枚举，布尔只留真二元开关（必须） | 组件外观分支增多 | props 定义、调用点 | 「外观用 variant，不用布尔堆叠」 |
| 组合优先 | 布局差异用插槽与复合组件，不加布局布尔（推荐） | 需要容纳不同内容结构 | 组件源码、调用点 | 「内容由调用方组合」 |
| props 阈值 | 超过十二个或三个以上 render prop 时拆分（推荐） | 组件参数持续增长 | props 清单 | 「拆分或改复合组件」 |
| 受控模式 | 业务组件一种模式；共享输入可双模式但写明语义（必须） | 有输入控件 | props、调用点 | 「受控组件不存内部副本」 |
| 客户端边界 | 客户端指令下移到交互叶子（推荐） | 有 SSR 或 RSC | 组件树、构建产物 | 「只有交互叶子标客户端」 |
| 序列化 props | 只传可序列化值，不传函数、类实例与 DOM 引用（必须） | 跨服务端与客户端边界 | 组件 props、框架报错 | 「跨边界 props 保持数据形状」 |
| 敏感数据 | 密钥与内部标识不进客户端 props（必须） | 有服务端数据与密钥 | 环境变量、props 清单 | 「客户端只接收已脱敏字段」 |
| 水合一致 | 首屏不读本机时间、随机数与视口宽度（必须） | 有服务端渲染 | 组件源码、控制台警告 | 「易变值挂载后再读」 |
| 元素替换 | 按原语库选 `asChild` 或 `render`，基底一致（必须） | 需要换根元素 | 组件库、示例来源 | 「先确认基底再复制」 |
| className | 只放布局类与一次性微调，重复三次补 variant（推荐） | 调用方需要微调 | 调用点、样式 | 「className 不覆盖内部视觉」 |
| 类型与 ref | props 类型导出，无 `any`，转发 ref（必须） | 有对外组件 | 类型定义 | 「类型与 ref 进公开 API」 |
| data 状态 | 状态用 `data-*` 暴露，供样式与测试匹配（推荐） | 有开闭、选中、禁用等状态 | 组件 DOM、样式 | 「状态不进类名拼接」 |
| Story 覆盖 | Default、变体、Loading、Empty、Error 必覆盖（必须） | 组件进入共享层 | story 文件 | 「缺失状态补 story」 |
| 成熟度 | 每个导出组件标 experimental、stable 或 deprecated（必须） | 有组件导出 | 组件注释、story 标签 | 「成熟度进文档与 CHANGELOG」 |
| 组件库基底 | shadcn 三种基底择一并全项目统一（必须） | 使用 shadcn 或原语库 | 依赖、组件源码 | 「基底写进组件说明」 |

## 项目化示例

订单详情页的删除操作（示意）：

- 页面只解析路由参数并组装布局与 `OrderActions`，不拼接按钮样式，也不把订单对象整体传给共享层。
- `OrderActions` 属于订单业务层，读取删除 mutation，组合共享 `Button` 的 `variant="danger"` 与共享 `Dialog` 的确认流程，文案由业务层传入。
- 共享 `Button` 只接收 `variant`、`size`、`loading`、`onClick` 与 `children`，不知道订单、权限与路由；危险色来自语义 token，取值归样式分册。
- 确认对话框用复合组件组织标题、正文与操作区；打开后焦点进入对话框，关闭后回到触发按钮，键盘可完成整条主链。
- 共享 `Button` 的状态用 `data-state` 与 `data-disabled` 暴露，story 覆盖 Default、danger、loading、disabled 与长文案。
- 首屏不显示「几分钟前」一类相对时间，改为挂载后计算，避免服务端与客户端输出不一致。
- 服务端负责首屏取订单，把可序列化字段交给页面；删除请求在客户端发起，成功后失效订单查询，失败保留弹窗并给出可重试提示。

反例：页面直接 import 业务 feature 的内部组件，布局也复用了该组件；共享按钮为支持订单状态新增 `orderStatus` 与 `canRefund` 两个 props；为了把按钮渲染成链接，在 Base UI 上写 `asChild`。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 单页组件提前进共享层 | 为一次性需求维护共享 API | 先留 feature，第三处重复再提取 |
| 用布尔堆叠表达外观 | 组合数指数增长，非法组合可表达 | 合并为语义变体，正交轴分开 |
| 同时暴露受控与非受控值 | 状态不同步，调用方猜语义 | 只保留一种模式或实现双模式语义 |
| `className` 覆盖内部视觉 | 样式分层失效，主题切不动 | 只放布局类，重复需求补 variant |
| 跨边界传函数或类实例 | 序列化失败或行为丢失 | 传数据，交互留在客户端侧回调 |
| 首屏读取本机时间或随机数 | 水合警告，界面闪回 | 先渲染占位，挂载后替换 |
| 在 Base UI 上使用 `asChild` | 替换不生效，DOM 结构错误 | 确认基底，改用 `render` |
| 把按钮 `render` 成链接 | 读屏不再播报为链接 | 链接样式用 `buttonVariants()` 套在 `<a>` |
| 组件库示例直接复制 | 基底与项目不一致，行为异常 | 先确认项目基底再复制 |
| 只提升代码不提升文档 | 下一个人不知道组件存在 | 同步 story、props 文档与 CHANGELOG |

## 核对清单

- [ ] 四层职责按语义划分，依赖只向下，无共享导入业务、业务导入其他 feature 内部实现
- [ ] 跨框架命名与 props、事件、插槽命名一致，未把内部处理器名当 prop
- [ ] 外观差异走语义枚举，布尔只用于真二元开关，未形成组合爆炸
- [ ] 布局差异由插槽或复合组件承担，props 未超过阈值
- [ ] 受控或非受控语义明确，受控模式没有内部副本
- [ ] 元素替换按原语库机制实现，基底全项目一致
- [ ] `className` 只放布局类，未知 props 与 `aria-*`、`data-*`、`ref` 正常透传
- [ ] props 类型已导出，无 `any`，ref 已转发
- [ ] 组件状态用 `data-*` 暴露，未用类名拼接表达状态
- [ ] 共享组件满足复用、API 稳定、owner 与用例三项准入
- [ ] Story 覆盖 Default、变体、Loading、Empty、Error 与键盘焦点
- [ ] 成熟度与 semver 已标注，弃用有替代与迁移说明

## 边界与指针

- 物理目录、feature 布局、导入方向、唯一出口与 lint 强制归 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)；框架官方目录树与文件路由归 [../structure/stack-js-ts.md](../structure/stack-js-ts.md)。
- 组件可访问性模式、焦点陷阱、键盘导航与名称规则归 `accessibility-and-responsive.md`；本册只在 API 处要求不破坏语义与名称。
- 样式分层、token、主题映射、层序与第三方覆盖归 `styles-and-tokens.md`；本册只管 `className` 的 API 边界，不定义视觉值。
- 状态归属、请求、缓存与错误态归 [state-and-data.md](state-and-data.md)；本册只管组件是否持有状态与 props 形状。
- 表单状态、校验、错误映射、提交与文件上传归 [forms-and-validation.md](forms-and-validation.md)；本册只管控件 API 与受控模式。
- 文案、翻译键、插值与无障碍名称文本归 `i18n-keys-and-resources.md`；本册不写具体文案。
- 契约类型、错误归一化、Mock 与弃用采用归 `contract-and-mock.md`；API 契约、错误码与版本语义归 [../backend/index.md](../backend/index.md)。
- 多框架组件模型、双向绑定与迁移归 `frameworks-and-ecosystem.md`；交互测试与浏览器主链归 [../testing/index.md](../testing/index.md)；构建变量与密钥注入归 [../operations/config-and-secrets.md](../operations/config-and-secrets.md)。

## 落地参考（核验日期 2026-12-06）

- React《Server Components》《'use client' 指令》《hydrateRoot》：默认服务端执行、客户端边界、可序列化 props 与水合一致性，https://react.dev/reference/rsc/server-components 、https://react.dev/reference/rsc/use-client 、https://react.dev/reference/react-dom/client/hydrateRoot 。
- Vue《Props》《Events》《Slots》：props 单向数据流、事件向上与插槽组合，https://vuejs.org/guide/components/props.html 、https://vuejs.org/guide/components/events.html 、https://vuejs.org/guide/components/slots.html 。
- WAI-ARIA Authoring Practices 与 WCAG 2.2 提供角色、名称与键盘模式；本册只在 API 层引用，细则归可访问性分册，https://www.w3.org/WAI/ARIA/apg/ 、https://www.w3.org/TR/WCAG22/ 。
- Storybook 10.x 文档说明 CSF 3、autodocs 与 play 函数；具体版本与 addon 状态在生成前按项目锁定版本复核，https://storybook.js.org/docs 。
- shadcn/ui、Base UI、Radix UI 与 React Aria 文档说明三种基底、`asChild` 与 `render` 的差异；基底默认值与迁移说明按版本复核，https://ui.shadcn.com/docs 、https://base-ui.com/react/overview/quick-start 、https://www.radix-ui.com/primitives/docs/overview/introduction 、https://react-spectrum.adobe.com/react-aria/ 。
- 两处复用、两次迭代、三个布尔、五个变体、十二个 props 等阈值为经验值（非标准）；第三处重复再抽取属社区惯例。React 文档版本为 19.3；服务端组件、客户端指令与组件库基底随框架、构建工具与宿主变化，接入前按所用版本文档核对。
