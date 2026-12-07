# 样式分层、令牌与主题

读入时机：建立或调整 design token；确定主题、深色模式与首屏主题预设；选择样式方案与层序；接入第三方组件库；配置 Stylelint；做样式 PR 与发布检查时。

## 适用范围

覆盖层叠裁决链、六层样式链路与可映射规则、unlayered 与 `!important`、令牌三层与消费约束、主题映射与 FOUC、样式隔离方案矩阵、运行时 CSS-in-JS 与 RSC 边界、第三方样式覆盖、命名、Stylelint、PR 与发布检查。可访问性验收、对比度条款、焦点与键盘、缩放回流归 [accessibility-and-responsive.md](accessibility-and-responsive.md)；组件 API、变体与 props 归 [components-and-api.md](components-and-api.md)；主题偏好的状态归属与首屏水合归 [state-and-data.md](state-and-data.md)；样式文件、主题文件与 feature 的物理位置归 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)；视觉回归与截图基线归 [../testing/index.md](../testing/index.md)；CSS 产物、缓存与构建拆分归 [../operations/index.md](../operations/index.md)；文案与翻译键归前端 i18n 分册（[i18n-keys-and-resources.md](i18n-keys-and-resources.md)、[i18n-formatting-and-locale.md](i18n-formatting-and-locale.md)、[i18n-fallback-and-testing.md](i18n-fallback-and-testing.md)）。

## 规范

### 1. 层叠裁决链

CSS2 时代的“内联 > id > class > 标签”已不完整。当前裁决顺序如下，`@layer` 与 `@scope` 都排在选择器权重之前：

| 顺序 | 裁决因素 | 含义 |
|---|---|---|
| 1 | 来源与重要性 | 用户代理、用户、作者、动画，以及各自的 `!important` 反转 |
| 2 | 上下文 | shadow tree 与文档树分别裁决 |
| 3 | 内联样式 | `style` 属性优先于普通作者样式 |
| 4 | 层叠层 | `@layer` 的层序先于选择器权重 |
| 5 | 选择器权重 | 同层内才比较 id、class、元素 |
| 6 | 作用域邻近度 | `@scope` 的近距离规则优先 |
| 7 | 书写顺序 | 仍相同则后写者胜 |

写样式前先回答三个问题：作用域是文档级、组件级还是元素级；值来自令牌还是硬编码；这份样式是否需要被业务覆盖。答案决定它进哪个层、用哪种隔离机制，以及是否允许出现在全局样式里。

`@scope` 覆盖度尚未达到 Widely available，只能作为局部收敛的渐进增强，不能作为隔离主手段；不支持该 at-rule 的浏览器会整块丢弃其中的规则。层序与 `@scope` 的版本事实放在本册「落地参考」，不写进正文当永久结论。

### 2. 六层链路与可映射规则

所有项目在入口用一条语句声明层序，且位于所有 `@import` 之前：

```css
@layer reset, tokens, base, components, patterns, utilities;
```

| 层 | 职责 | 允许内容 | 禁止内容 |
|---|---|---|---|
| `reset` | 抹平浏览器差异 | `box-sizing`、margin 归零、减少动效兜底 | 任何品牌相关值 |
| `tokens` | 定义 CSS 变量 | `:root` 下的 primitive 与 semantic 变量、主题覆盖 | 选择器样式（`:root` 除外） |
| `base` | 元素默认样式 | 标题、链接、正文排版、字体栈 | 除 `:where()` 包裹外的类选择器 |
| `components` | 组件私有样式 | 组件类、CSS Modules 产物 | 布局容器的全局类 |
| `patterns` | 跨组件组合样式 | 页面级栅格、区块间距、表单行 | 具体组件内部样式 |
| `utilities` | 单用途工具类 | 间距、截断、视觉隐藏 | 多属性复合类 |

层的位置由名字首次出现的位置决定。多个文件各自声明 `@layer` 时，最终顺序取决于加载顺序；构建拆分或懒加载一变，样式结果就变。层序只在一处声明，其余文件只写 `@layer components { ... }` 这类内容块。

`vendor` 或 `overrides` 是第七层，只在接入无法修改的第三方库时启用，并写明启用理由与退出条件；它是显式记账的技术债，不是常规手段。

全局样式只允许以下内容：reset 与 normalize、`:root` 变量、元素级排版与字体声明、`::selection` 与滚动条、`color-scheme`、`:focus-visible` 基线、工具类。`.container`、`.btn`、`.card`、`.hidden` 与带具体像素值的布局类不得全局化；组件样式进组件层，布局参数由使用方通过间距或栅格控制。

### 3. unlayered 与 `!important`

普通声明中，**无层样式强于所有层**。这带来三条硬约束：

- 新代码必须进层；迁移期留在无层区的旧样式会赢过新层，正确做法是先把旧样式整体塞进最早的 `legacy` 层，再逐步收敛。
- 第三方库若以无层方式注入样式（多数运行时 CSS-in-JS 如此），它会覆盖项目所有层；要么用构建插件包裹到 `vendor` 层，要么接受只能靠权重覆盖，并把这条路径登记为技术债。
- `!important` 会反转层序：越早的层越强。它只允许用于 reset 的保护性声明、覆盖不可控第三方内联样式两类场景，并且必须在代码处写明原因与退出条件；不得用它解决日常层级冲突。

禁止用 `@import` 引入无层样式表；第三方样式必须带 `layer(vendor)` 或等价包裹。禁止在 `@layer` 之外新增样式；存量迁移期的无层样式需要登记文件、范围与清理期限。

### 4. 令牌三层与消费约束

| 层 | 内容 | 定义方 | 消费方 | 禁令 |
|---|---|---|---|---|
| primitive | 色板、间距刻度、字号、圆角、阴影、层级、动效时长与缓动 | 设计系统 | 只被 semantic 引用 | 页面与组件直接引用 |
| semantic | 角色与状态，如画布、主次文本、边框、危险动作、焦点环 | 设计系统按主题映射 | 组件消费 | 组件内重定义或另起近义名 |
| component | 单个组件的局部参数（可选） | 组件 owner | 组件自身 | 外泄给页面或跨组件共用 |

组件只消费 semantic 或 component 层；直接读 `--color-blue-500` 会把暗色模式变成逐组件改造。令牌命名按 `--{类别}-{语义}-{变体}` 组合，语义层不按色值命名：`--color-action-danger-bg` 能跨主题映射，`--red-600` 把主题锁死。CSS 变量负责主题与运行时切换；预处理器变量只承担编译期常量，两者不互相替代。

新增令牌前先检索同义项：值相同且用途相同应复用，值相同但用途独立才新建；同一用途出现两个近义名时合并。令牌值来自设计方，代码侧只维护映射与命名；品牌色板与具体色值不在本册给出。

动效的时长、缓动与步长也属于令牌，与样式令牌同层管理；组件不得写裸时长或裸缓动值。具体数值、编排与实现归 [motion-and-interaction.md](motion-and-interaction.md)，减少动效的判定与验收归 [accessibility-and-responsive.md](accessibility-and-responsive.md)，本册只定其层归属与消费约束。

### 5. 主题映射与 FOUC

| 关注点 | 规范 | 失败表现 |
|---|---|---|
| 映射方式 | 主题只重映射 semantic token，不复制整份样式表 | 主题间样式重复，改动漏一处 |
| 覆盖面 | 背景、文本、边框、阴影、焦点、错误、禁用与图表色都映射 | 深色下白底输入框、阴影发灰 |
| 切换入口 | 根元素 `data-theme` 属性，配合 `prefers-color-scheme` 作默认值 | 主题与系统不一致，或只能跟随系统 |
| 首屏预设 | 在 `<head>` 内用同步脚本写入 `data-theme` 与 `color-scheme` | 首屏闪烁，主题与本地偏好不一致 |
| 深色生成 | 按语义重新取色，不做简单反色或滤镜批量生成 | 对比度不足，图片与图标失真 |
| 主题数量 | 浅色与深色成对，高对比按需增加 | 主题组合失控，无人验收 |

主题切换不得只换背景；悬停、焦点、禁用与错误状态在每个主题下都要可区分。对比度、焦点可见性与深色验收归 [accessibility-and-responsive.md](accessibility-and-responsive.md)，本册只保证每个状态都有对应 token 映射。

FOUC 的唯一可靠做法是在首屏渲染前把主题写到根元素，不依赖框架挂载后再设置：

```html
<script>
  (function () {
    var saved = localStorage.getItem('theme');
    var dark = matchMedia('(prefers-color-scheme: dark)').matches;
    document.documentElement.dataset.theme = saved || (dark ? 'dark' : 'light');
    document.documentElement.style.colorScheme = document.documentElement.dataset.theme;
  })();
</script>
```

服务端渲染时，首屏主题属性由服务端写入 HTML；客户端只读取并接管切换。主题偏好的持久化、跨标签同步与首次读取归 [state-and-data.md](state-and-data.md)，本册只定映射与首屏预设。

### 6. 样式隔离方案矩阵

| 方案 | 隔离原理 | 运行时成本 | 动态能力 | 适用 |
|---|---|---|---|---|
| CSS Modules | 构建期哈希类名 | 无 | 弱，需多类切换 | 组件与复杂组件的默认方案 |
| SFC scoped | 构建期加属性选择器 | 无 | 弱 | Vue、Svelte 单文件组件 |
| Angular ViewEncapsulation | 属性选择器、Shadow DOM 或无隔离 | 无 | 中 | Angular 组件 |
| 预处理器 | 编译期展开，无运行时隔离 | 无 | 弱 | 遗留项目与既有约定；不用于新项目基础令牌 |
| `@scope` | 浏览器原生作用域 | 无 | 中 | 渐进增强，不作主手段 |
| Shadow DOM | 真隔离，样式不外泄不内渗 | 低 | 强 | 跨框架嵌入、第三方挂件 |
| 原子类 | 无隔离，靠命名空间与层序 | 无 | 强 | 业务页面与快速迭代 |
| 零运行时 CSS-in-JS | 构建期提取静态 CSS | 无 | 强，通过 CSS 变量 | 设计系统、类型安全要求高 |
| 运行时 CSS-in-JS | 运行期注入 `<style>` | 高 | 最强 | 纯 CSR 存量项目；RSC 不兼容 |

新项目且使用 RSC 或 App Router 时，不选运行时 CSS-in-JS：运行期注入需要客户端边界，会把组件树切碎，并让首屏样式依赖脚本执行。需要类型安全、零运行时与主题可编程时，选构建期提取方案；需要防样式泄漏且规模很大时，选原子化加冲突消解的方案；业务页面迭代速度优先时，选原子类加少量组件层类。

一个项目最多两种样式方案，并在入口说明各自管辖范围；同一元素同时被原子类、组件类和运行时注入命中时，层序与产物顺序会变得不可预测。项目已有方案时保持一致，不在同一组件混用多套。

组件样式只管自己的内边距、边框与内部布局，不管外部的 margin 与定位；外部间距由父级 `gap`、栅格或 `utilities` 层承担。`className` 的 API 边界（只接受布局类、重复三次以上补语义变体、未知属性透传）归 [components-and-api.md](components-and-api.md)；本册只要求视觉覆盖不触碰组件内部颜色、内边距与字号。组件状态用 `data-state`、`data-loading` 这类属性表达，不用 `.is-open` 组合类。

### 7. 加载顺序与第三方覆盖

| 顺序 | 内容 | 位置 | 约束 |
|---|---|---|---|
| 1 | reset 与基础排版 | 应用入口 | 不写业务类名 |
| 2 | 基础与语义令牌 | 令牌文件 | 只定义变量，不写组件规则 |
| 3 | 主题映射 | 主题文件 | 按主题成组映射 semantic |
| 4 | 组件样式 | 组件或模块样式 | 只消费 semantic/component |
| 5 | 组合与工具类 | patterns、utilities 层 | 覆盖范围最小 |
| 6 | 第三方覆盖 | vendor/overrides 层 | 注明组件版本与退出条件 |

顺序不稳定时，同权重样式由后加载者胜出；代码拆分、懒加载与服务端注入都会改变实际顺序。用一条 `@layer` 声明加单一入口固定顺序；CSS-in-JS 在服务端提取时，保证服务端与客户端的注入顺序一致。服务端渲染时关键样式先内联，避免首屏无样式闪烁。

第三方覆盖从真实 DOM 定位选择器，包在明确容器内，集中在适配文件并注明组件版本。优先使用库提供的主题变量、插槽或 parts 接口；内部类名与深层选择器在升级时最易失效。覆盖只改必要属性，不靠 `!important` 堆叠；库样式可被 `@import ... layer(vendor)` 引入时优先降层，运行时注入时用构建插件包裹或接受权重覆盖，内联样式只能用 `!important`、`revert` 或换库。

### 8. 命名与静态检查

| 对象 | 规则 | 正例 | 反例 |
|---|---|---|---|
| 样式文件 | kebab-case，与组件同名 | `data-table.css`、`DataTable.module.css` | `DataTableStyle.css` |
| CSS Module 类 | camelCase，便于 `styles.xxx` | `styles.headerCell` | `styles['header-cell']` |
| 全局类 | BEM 场景用 `block__element--modifier` | `.card__title--muted` | `.cardTitleMuted` |
| 工具类 | 与设计属性对齐 | `.mt-4`、`.truncate` | `.spacing4` |
| CSS 变量 | `--{类别}-{语义}-{变体}` | `--color-bg-surface`、`--space-inline-md` | `--blue`、`--c1` |
| 层名 | 固定六层，不自创 | `components` | `my-components` |
| 状态 | 用 `data-*` | `[data-state="open"]` | `.is-open` |

Stylelint 至少覆盖：禁止无理由 `!important`、禁止 id 选择器、限制单条选择器权重、限制复合选择器与嵌套深度、校验自定义属性命名。具体规则名与插件按项目 Stylelint 版本核对；规则值写在配置里，不抄进规则正文。

用 `data-*` 表达状态、用 `data-slot` 标记结构位置属社区惯例，不是 CSS 规范要求；采用前与项目既有约定对齐。

其余硬约束：禁止用 id 选择器写样式；禁止 `*` 通配符做非 reset 用途；禁止选择器嵌套超过 3 层；禁止在组件内硬编码颜色、间距、圆角、时长；禁止组件直接引用 primitive；禁止新增无层样式。

### 9. PR 与发布检查

项目初始化时确认：入口有且仅有一条六层 `@layer` 声明；第三方样式带 `layer(vendor)`；令牌分 primitive 与 semantic；存在首屏主题预设；Stylelint 覆盖上述规则；所选隔离机制与管辖范围写入说明。

每次样式 PR 确认：新增样式落在某个层内；无新增无理由 `!important`；颜色、间距、圆角、时长均引用令牌；组件引用 semantic 而非 primitive；选择器嵌套不超过 3 层；状态用 `data-*`；新增 `@keyframes` 已考虑减少动效。

发布前确认：深色主题逐页走查，无白底黑字残留与白底输入框；`forced-colors: active` 下关键控件仍可辨识；CSS 产物体积对比上一版本，增长超过 10% 需说明原因（经验值（非标准））；使用 `@scope` 的局部样式在未支持浏览器做视觉回归；缩放、回流与焦点可见性按 [accessibility-and-responsive.md](accessibility-and-responsive.md) 核对。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 层序声明 | 六层用一条 `@layer` 语句声明，位于所有 `@import` 之前（必须） | 所有项目 | 入口样式、构建产物 | 「层序只写一次，其余文件只写层内容」 |
| 第三方样式 | 用 `layer(vendor)` 或构建包裹降层（必须） | 引入组件库、地图、富文本 | `@import`、构建配置 | 「第三方不落无层区」 |
| 无层新增 | 禁止在 `@layer` 外新增样式（必须） | 所有新增样式 | diff、Stylelint | 「新样式必须有层归属」 |
| `!important` | 只用于 reset 保护与不可控内联覆盖，并注明原因（必须） | 确需覆盖 | 代码注释、评审记录 | 「例外写明原因与退出条件」 |
| 令牌分层 | primitive、semantic、component 三层，组件只消费 semantic 或 component（必须） | 有主题或设计系统 | 变量文件、组件引用 | 「组件不读 primitive」 |
| 新增令牌 | 先检索同义，值同用途同则复用（必须） | 需要新变量 | 变量清单、使用点 | 「一用途一令牌」 |
| 令牌命名 | 按类别、语义、变体命名，不按色值（推荐） | 新增或重构令牌 | 变量清单 | 「语义名描述用途」 |
| 主题映射 | 主题只重映射 semantic，不复制样式（必须） | 两个以上主题 | 主题文件 | 「主题文件只含映射」 |
| 主题预设 | 首屏前用同步脚本写入 `data-theme` 与 `color-scheme`（必须） | 有主题且 SSR 或首屏可见 | HTML、入口脚本 | 「主题在挂载前确定」 |
| 样式方案 | 项目内统一，最多两种并划清管辖（推荐） | 新建或迁移 | 构建配置、入口说明 | 「方案与边界写进入门说明」 |
| RSC 与 CSS-in-JS | 使用 RSC 时不选运行时 CSS-in-JS（推荐） | React 19、App Router | 依赖、组件边界 | 「样式在服务端可静态化」 |
| 组件外边距 | 组件只写内边距，外部间距由使用方承担（必须） | 所有可复用组件 | 组件样式、调用点 | 「margin 不进组件根」 |
| `className` 边界 | 只改布局与外部间距，不覆盖组件内部视觉（推荐） | 组件库与共享组件 | 调用点、样式 | 「覆盖只做布局微调，API 边界归组件分册」 |
| 状态表达 | 状态用 `data-*`，不用 `.is-*` 组合类（推荐） | 有展开、加载、禁用状态 | 组件源码、样式 | 「状态属性单一来源」 |
| 命名 | 文件 kebab-case、变量按语义、层名固定（必须） | 所有样式 | 文件清单、变量 | 「命名规则写进 Stylelint」 |
| Stylelint | 至少覆盖 `!important`、id、权重、嵌套与变量命名（推荐） | 有样式 CI | 配置、CI 步骤 | 「规则进配置，不靠口头」 |
| 发布检查 | 深色逐页、强制色彩、产物增长与 `@scope` 回归（推荐） | 有主题或第三方 | 走查记录、构建报告 | 「发布前按清单核对」 |

## 项目化示例

订单列表的删除操作与日期筛选（示意）：

- 基础色板定义色阶与间距刻度；语义令牌把“危险动作背景”在浅色映射到深色阶、在深色映射到浅色阶，并配套前景色；主题文件只重映射 semantic，不复制按钮样式。
- 共享按钮只消费 `--color-action-danger-bg` 与 `--color-action-danger-fg`，页面与业务组件不写十六进制色值；确认框复用语义的遮罩与危险动作令牌。
- 入口用一条 `@layer reset, tokens, base, components, patterns, utilities;` 固定层序；日期选择器的第三方样式通过 `@import ... layer(vendor)` 引入，覆盖集中在适配文件并注明组件版本。
- 首屏在 `<head>` 内写入 `data-theme` 与 `color-scheme`，避免深色用户先看到白底；客户端只接管切换，主题偏好的持久化归状态分册。
- 日期选择器的第三方按钮覆盖只改尺寸与危险色，优先使用库的主题变量；升级后按真实 DOM 复核选择器。
- 同一 `className` 覆盖在三个页面重复出现时，不再继续透传，而是补一个语义变体。

反例：页面直接写 `#d92d20` 与 `margin: 13px`；深色主题用滤镜反色；两个文件各自声明 `@layer`；第三方样式直接 `@import` 落在无层区。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 多个文件各自声明层序 | 顺序随加载变化，构建一变样式就变 | 入口一条 `@layer`，其余只写层内容 |
| 第三方样式直接 `@import` | 落在无层区，覆盖所有层 | 带 `layer(vendor)` 或构建包裹 |
| 用 `!important` 解决层级冲突 | 权重战争，后续覆盖继续加码 | 用层序解决；例外注明原因 |
| 页面写死色值与间距 | 主题切换失效，视觉不一致 | 改用语义令牌 |
| 组件直接读 primitive | 暗色模式逐组件改造 | 只消费 semantic 或 component |
| 主题文件复制整套组件样式 | 两处维护，改动漏一处 | 只重映射 semantic |
| 深色用反色或滤镜生成 | 对比度不足，图片失真 | 按语义重新取色并逐主题验收 |
| 运行时 CSS-in-JS 用在 RSC | 组件树被切碎，首屏依赖脚本 | 改用构建期提取方案 |
| 组件根写外部 margin | 组件无法在任意位置复用 | 外部间距交给父级或 utilities |
| `className` 覆盖组件内部颜色 | 组件 API 失控，升级即冲突 | 补语义变体，覆盖只做布局 |
| 全局 `.btn`、`.container` | 与组件库冲突，作用域失控 | 进组件层或 layout 原语 |
| 选择器嵌套超过三层 | 权重与可读性失控 | 扁平化，必要时用 `:where()` |

## 核对清单

- [ ] 入口有且仅有一条六层 `@layer` 声明，位于所有 `@import` 之前
- [ ] 第三方样式全部带 `layer(vendor)` 或等价包裹，无无层引入
- [ ] 新增样式都在某个层内，无层区只保留已登记的存量
- [ ] 无新增无理由 `!important`；例外有原因与退出条件
- [ ] 令牌分 primitive、semantic、component 三层
- [ ] 组件只消费 semantic 或 component，未直接引用 primitive
- [ ] 新令牌已检索同义项，值同用途同则复用
- [ ] 主题只重映射 semantic，覆盖背景、文本、边框、焦点、错误与禁用
- [ ] 首屏前已写入 `data-theme` 与 `color-scheme`，无主题闪烁
- [ ] 样式方案统一且不超过两种，管辖范围写入说明
- [ ] 使用 RSC 时未引入运行时 CSS-in-JS
- [ ] 组件根未写外部 margin，外部间距由使用方承担
- [ ] `className` 只透传布局类，重复覆盖已收敛为变体
- [ ] 状态用 `data-*` 表达，未使用 `.is-*` 组合类
- [ ] Stylelint 覆盖 `!important`、id、权重、嵌套与变量命名
- [ ] 发布前完成深色逐页、强制色彩、产物增长与 `@scope` 回归检查

## 边界与指针

- 可访问性验收、WCAG 条款、对比度、焦点、键盘、目标尺寸、缩放回流与减少动效归 [accessibility-and-responsive.md](accessibility-and-responsive.md)；本册只保证令牌、主题与层序为这些验收提供稳定基础。
- 组件 API、变体、props、插槽与服务端边界归 [components-and-api.md](components-and-api.md)；本册只定组件的样式接口与视觉覆盖边界，`className` 的 API 语义以组件分册为准。
- 动效的时长、缓动、编排与实现归 [motion-and-interaction.md](motion-and-interaction.md)；本册只定动效令牌的层归属与“组件不写裸值”的消费约束。
- 主题偏好的持有、首屏注水、跨标签同步与持久化归 [state-and-data.md](state-and-data.md)；本册只定映射与首屏预设。
- 样式文件、主题文件、令牌文件与 feature 的物理位置归 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)；框架官方目录树归 [../structure/stack-js-ts.md](../structure/stack-js-ts.md)。
- 视觉回归、截图基线、键盘走查与读屏验收归 [../testing/index.md](../testing/index.md)；本册不写测试实现。
- CSS 产物、缓存头、构建拆分与公开变量注入归 [../operations/index.md](../operations/index.md)；本册不写构建配置。
- 文案、翻译键、插值与格式化归前端 i18n 分册（[i18n-keys-and-resources.md](i18n-keys-and-resources.md)、[i18n-formatting-and-locale.md](i18n-formatting-and-locale.md)、[i18n-fallback-and-testing.md](i18n-fallback-and-testing.md)）；本册不写具体文案。
- 样式命名之外的文件与符号命名总则归 [../code-style/index.md](../code-style/index.md)。

## 落地参考（核验日期 2026-12-06）

- MDN《CSS cascading and inheritance》《@layer》《@scope》：层叠顺序、层序、作用域与 `!important` 反转，https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Cascade 、https://developer.mozilla.org/en-US/docs/Web/CSS/@layer 、https://developer.mozilla.org/en-US/docs/Web/CSS/@scope 。
- `@layer` 自 2022-03 起 Widely available（Chrome 99、Firefox 97、Safari 15.4）；`@scope` 自 2026-03-24 起 Newly available（Chrome 143、Firefox 146、Safari 26.4），预期 2028-09 才 Widely available。版本与 Baseline 状态按 2026-12-06 的 MDN 与 webstatus.dev 核对。
- W3C Design Tokens Community Group 稳定版 2025.10（2025-10-28）使用 `$value`、`$type`、`$description`；文档自述不是 W3C Standard，也不在 Standards Track 上。工具链支持仍在迁移，采用前先用小样本跑通管线。
- Tailwind CSS v4 的产物以 `@layer theme, base, components, utilities` 开头，工具类天然胜过组件类；`@theme` 在 CSS 中配置令牌。
- 零运行时 CSS-in-JS 以 vanilla-extract、Panda、StyleX 为代表；运行时 CSS-in-JS 的首屏开销数字来自第三方实测，未直验，接入前按目标框架与构建链复核。
- RSC 与运行时 CSS-in-JS 的冲突结论来自 2026 年社区分析，框架官方未直接表态；接入前按所用框架版本文档核对。
- shadcn/ui 的 `data-slot` 约定用于标记结构位置；组件库版本与基底（Radix、Base UI、React Aria）以接入时的官方文档为准。
