# 动效与交互反馈

读入时机：新增过渡、动效组件、页面转场或滚动驱动效果；统一动效令牌与封装；处理减少动效、性能预算或动效库迁移时。

## 适用范围

覆盖动效五层模型、时长与缓动令牌、原生到重型库的实现优先级、统一封装入口、触发与编排、View Transitions 三层与能力检测、滚动驱动的渐进增强、属性白名单与并发约束、`prefers-reduced-motion` 的 CSS 与 JS 实现、框架集成与库迁移。WCAG 条款、焦点、可访问名称与键盘操作的完整要求归 [accessibility-and-responsive.md](accessibility-and-responsive.md)；LCP、INP、CLS 与包预算归 [performance-and-loading.md](performance-and-loading.md)；组件职责与 API 归 [components-and-api.md](components-and-api.md)；动效视觉创意与视频资产不在本册。

## 规范

### 1. 五层模型

| 层 | 内容 | 载体 | 维护者 |
|---|---|---|---|
| L0 令牌 | 时长、缓动、延迟步长 | CSS 变量或 token 文件 | 设计系统 |
| L1 过渡 | 单一属性状态变化，hover、focus、颜色 | CSS `transition` | 组件作者 |
| L2 组件动效 | 进出场、展开收起、加载态 | CSS `@keyframes` 或轻量库 | 组件作者 |
| L3 页面转场 | 路由切换、共享元素 | View Transitions 或框架过渡 | 应用层 |
| L4 叙事动效 | 滚动驱动、时间线编排 | 滚动驱动 CSS 或编排库 | 专题页面 |

能从 L1 解决就不上 L2，能 L2 就不上 L4。层级越高，性能、包体与维护成本越大；答不出「传达层级、状态、空间还是反馈」的动效应删除。

### 2. 时长与缓动令牌

| 令牌 | 建议值 | 用途 |
|---|---:|---|
| `--duration-instant` | 0ms | 减少动效降级 |
| `--duration-fast` | 120ms | hover、focus、微反馈 |
| `--duration-base` | 200ms | tooltip、下拉、组件进出 |
| `--duration-slow` | 320ms | 模态、抽屉、整页区块 |
| `--duration-deliberate` | 560ms | 引导与叙事，慎用 |
| `--stagger-step` | 40ms | 列表依次进入 |

- 进入用 decelerate（快进慢停），退出用 accelerate（慢起快出）；退出时长约为进入的 70%。
- 不要所有场景都用浏览器默认 `ease`；长距离移动时曲线偏软。缓动与时长必须来自令牌，组件内不写裸值。
- 时长按元素尺寸与移动距离选择：小元素 120–150ms，中等 200–250ms，大面积 300–400ms；超过 400ms 需要说明。
- stagger 总时长（项数乘步长）不超过 400ms（经验值（非标准））；项数多时改分组淡入或取消编排。

### 3. 实现优先级

| 方案 | 包体 | 能力 | 何时用 |
|---|---|---|---|
| CSS `transition` | 0 | 状态间插值 | 默认首选：hover、focus、展开、颜色 |
| CSS `@keyframes` | 0 | 关键帧、循环、延迟 | 进场、脉冲、骨架屏 |
| CSS 滚动驱动 | 0 | 滚动进度绑定 | 进度条、进场淡入、视差 |
| View Transitions | 0 | 状态或页面快照过渡 | 路由切换、共享元素、主题切换 |
| WAAPI | 0 | 命令式播放、暂停、取消 | 需要 JS 控制进度或反向播放 |
| Motion | 小到中 | 弹簧、手势、布局动画 | React/Vue 交互组件、拖拽、列表动画 |
| GSAP | 中到大 | 时间线、SVG 变形、滚动编排 | 叙事页面、复杂序列 |
| Anime.js | 小 | SVG 路径、轻量时间线 | SVG 图标动画 |
| Lottie | 中加 JSON | 设计稿矢量动画 | 插画、空状态、引导 |

库选型先看原生能力能否满足；只有手势、弹簧、布局动画或复杂时间线才引入库。一个项目只保留一个主流动效库和一个统一封装层，不按页面各选一套。

### 4. 统一封装

- 项目只有一个动效入口组件或指令，业务组件不直接依赖具体动效库；内部实现可替换。
- 封装至少处理：卸载前播完退出、减少动效降级、首帧不播、快速切换时中断而非排队、只动合成属性、退出完成回调。
- 首帧跳过动画，避免 SSR 水合后闪一下；服务端与客户端首帧状态一致。
- 快速连续触发时取消上一个动画，以最后一次状态为准；不能让旧动画的完成回调覆盖新状态。
- 动画结束依赖事件或 `finished` Promise，不靠固定 `setTimeout` 猜测。
- 业务组件不写内联时长与缓动；统一入口暴露 `fast`、`base`、`slow` 等语义档位。

### 5. 触发与编排

| 触发源 | 典型场景 | 时长 | 缓动 | 注意 |
|---|---|---|---|---|
| hover / focus | 按钮变色、卡片抬升 | fast | standard | 抬升不超过 4px |
| 点击反馈 | 按下缩放、涟漪 | instant–fast | standard | 缩放不低于 0.96 |
| 进入视口 | 区块淡入上移 | base–slow | decelerate | 只播一次 |
| 挂载/卸载 | 下拉、Toast、模态 | base / 70% | 进 decelerate，出 accelerate | 支持快速连续触发 |
| 路由切换 | 页面转场 | slow | standard | 见 View Transitions |
| 数据变化 | 数字滚动、列表增删 | base | standard | 列表增删用布局动画或 FLIP |
| 滚动进度 | 进度条、视差 | 由滚动位置驱动 | linear | 渐进增强 |
| 加载态 | 骨架屏、Spinner | 循环 1–1.5s | linear / ease-in-out | 可被减少动效关闭 |

编排只用于有层级或顺序含义的内容。列表项依次进入时用 `animation-delay` 与索引变量；项数多、内容长或用户快速滚动时不编排。弹窗与抽屉的进入与退出要能被中断，关闭后焦点归还触发元素。

### 6. View Transitions 三层

| 层级 | API | 可用性（2026-12-06） | 生产用法 |
|---|---|---|---|
| 同文档 | `document.startViewTransition(cb)` | Baseline Newly available（2025-10-14） | 能力检测，不支持时直接更新 |
| 跨文档 | `@view-transition { navigation: auto; }` | 未 Baseline；Firefox 不支持 | 只作渐进增强，跳转必须正常 |
| React 组件 | `<ViewTransition>` | 实验性 | 不进生产 |

```ts
function navigate(update: () => void) {
  if (!document.startViewTransition) {
    update();
    return;
  }
  document.startViewTransition(update);
}
```

- 回调内只做 DOM 替换；数据预取、图片解码与重计算在回调外完成，否则画面冻结并拖累 INP。
- `view-transition-name` 只给屏幕内关键元素；列表每项都命名会生成大量纹理，造成内存与捕获时间上升。
- 跨文档转场要求同源；不支持时整条规则被忽略，页面按普通导航跳转。
- 大阴影、模糊与大范围墨迹会扩大快照区域，导致降采样与画质损失。
- 减少动效时用 `::view-transition-group(*) { animation: none; }` 关闭，不移除内容。

### 7. 滚动驱动

- 默认状态内容可见，动画只是叠加；不得把内容初始设为 `opacity: 0` 等待滚动显示。
- 用 `@supports (animation-timeline: view())` 做能力检测，不支持时保持静态可见。
- `animation-range` 按进入与覆盖范围选择；进度条用 `scroll()`，区块进场用 `view()`。
- 滚动驱动只用于与滚动位置强相关的效果；一次性进场用 `IntersectionObserver` 或 CSS 动画即可。
- 减少动效时关闭动画，内容仍可见；滚动容器与页面滚动都要验证。

### 8. 性能约束

| 约束 | 规范 | 原因 |
|---|---|---|
| 属性白名单 | 只动 `transform`、`opacity`、`clip-path`、谨慎的 `filter` | 走合成线程，避免布局与重绘 |
| 禁止属性 | 不动 `width`、`height`、`top`、`left`、`margin`、`padding`、`border-width`、`font-size` | 每帧触发布局 |
| 同屏并发 | 不超过 8 个（经验值（非标准）） | 合成线程与内存压力 |
| 单动画时长 | 非叙事不超过 700ms | 更长会被感知为卡顿 |
| `will-change` | 动画前加、结束后移除；同屏不超过 3 个元素 | 长期持有会强制提升图层 |
| 无限循环 | 必须有暂停机制或随卸载停止 | 持续占用 GPU 与电量 |
| 首屏 LCP | LCP 元素不得从 `opacity: 0` 淡入 | 会按动画时长顺延 LCP |
| 长任务 | 超过 50ms 的动画准备与布局计算拆分 | 与交互竞争主线程，恶化 INP |

- 用 `transform` 与 `opacity` 实现位移、缩放与淡入；需要高度变化时用 `clip-path` 或 `scale` 配合布局占位，不逐帧改高度。
- 动画开始前读取布局，写入集中到下一帧；不在动画帧里交替读写布局。
- 主线程动画库的初始化与首帧计算可能形成长任务；能在 CSS 完成的不要交给 JS。
- 用 Performance 面板确认无 Layout 与 Paint 抖动；中端移动设备验证帧率与输入延迟。

### 9. 减少动效

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

- 用 `0.01ms` 而非 `0s`，保留 `transitionend` 与 `animationend`，避免依赖完成事件的卸载逻辑卡死。
- JS 侧同步检查 `matchMedia('(prefers-reduced-motion: reduce)')`，为真时直接切状态，不播动画；监听 `change` 事件，用户中途切换也能生效。
- 加载指示器、拖拽预览、进度条可保留但减弱（旋转改缓慢脉冲、缩短位移），不完全移除，避免用户误以为卡死。
- 服务端渲染首帧不依赖媒体查询结果；减少动效由 CSS 与客户端状态共同保证，不出现先播后停的闪烁。

### 10. 框架集成与迁移

| 框架 | 推荐 | 注意 |
|---|---|---|
| React 19 / Next.js App Router | CSS 过渡加同文档 View Transitions；复杂交互用 Motion | 运行时库需客户端边界，会切碎服务端组件树 |
| Vue 3 | `<Transition>` 与 `<TransitionGroup>` 加 CSS | 内置 enter/leave 与列表 FLIP，无需额外库 |
| Angular | CSS 过渡；复杂场景用 `@angular/animations` | 动画包体较大，简单场景优先 CSS 与 `@defer` |
| Svelte 5 | `svelte/transition` 与 `svelte/animate` | 内置 FLIP 与 crossfade |
| 小程序 | CSS 动画加平台动画 API | 无 View Transitions，`transform` 支持有限 |

迁移时先替换入口封装，再逐组件替换实现；不要在同一次改动里同时换库与改视觉。Framer Motion 迁 Motion 主要是包名与入口变化；CSS 迁滚动驱动要保留无动画的可见状态；JS 时间线迁 View Transitions 要把逐属性补间改为前后快照；GSAP 迁原生只适合简单补间，`ScrollTrigger` 的 scrub 与 `animation-range` 不完全等价。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 是否需要动效 | 必须能说明传达的信息 | 新增任何动效 | 交互说明、设计稿 | 「答不出层级/状态/空间/反馈就不加」 |
| 层级选择 | 推荐从 L1 开始 | 状态过渡 | 交互类型 | 「能 CSS 过渡就不上动画库」 |
| 时长与缓动 | 必须来自令牌 | 所有动效 | token 文件 | 「只引用 duration/ease 变量」 |
| 封装入口 | 必须统一 | 多处使用动效 | 入口组件、import 规则 | 「业务组件只用统一入口」 |
| 退出与中断 | 必须支持 | 弹窗、Toast、下拉 | 入口实现、测试 | 「退出播完再卸载，快速切换中断」 |
| View Transitions | 推荐同文档并能力检测 | 路由或共享元素 | 浏览器支持、降级 | 「不支持时直接更新」 |
| 跨文档转场 | 可选，仅渐进增强 | 多页应用 | 浏览器矩阵 | 「Firefox 正常跳转」 |
| 滚动驱动 | 推荐渐进增强 | 进度、进场 | `@supports`、内容可见 | 「默认可见，支持时叠加」 |
| 属性选择 | 必须只动合成属性 | 所有动效 | CSS、Performance | 「transform/opacity，不改宽高」 |
| 并发与时长 | 推荐同屏 ≤8、≤700ms | 复杂页面 | 动效清单 | 「超出时合并或删减」 |
| 减少动效 | 必须实现 CSS 与 JS | 所有动效 | 媒体查询、matchMedia | 「0.01ms，JS 直接切状态」 |
| 框架集成 | 推荐优先内置过渡 | Vue、Svelte、Angular | 框架版本 | 「内置能力优先，库只补缺口」 |

## 项目化示例

下拉菜单用 L1 过渡：`transform: translateY(-4px)` 加 `opacity`，进入 `fast` 加 decelerate，退出 70% 时长加 accelerate；快速连续点击时取消上一个动画，以展开状态为准。模态用 L2 关键帧，打开时焦点进入对话框，关闭时先归还焦点再播退出。列表首次进入用 `stagger`，步长 40ms，八项总时长 320ms；超过十项时改为整组淡入。路由切换用同文档 View Transitions：预取数据与图片解码在回调外，回调内只替换 DOM；不支持时直接更新。滚动进度条用 `animation-timeline: scroll()`，默认宽度可见，支持时绑定滚动；减少动效下宽度直接跟随滚动。

业务组件只引用 `shared/ui/motion` 的 `Fade`、`Collapse`、`Stagger`；底层从 CSS 换成 Motion 时只改入口。测试覆盖快速开关、退出后卸载、减少动效、键盘焦点与 View Transitions 降级。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 业务组件直接 import 动效库并写内联时长 | 统一调整时全项目搜索替换 | 只经统一入口，时长用令牌 |
| 动画 `height`、`top`、`width` | 每帧布局，掉帧 | 改 `transform`、`opacity` 或 `clip-path` |
| 常驻 `will-change` | 图层常驻，显存上涨 | 动画前加，结束后移除 |
| 内容初始 `opacity: 0` 等动画显示 | 不支持或减少动效时内容不可见 | 默认可见，动画只叠加 |
| LCP 元素从透明淡入 | LCP 按动画时长顺延 | 从 0.6 起或改用位移 |
| 用 `0s` 关闭动效 | `transitionend` 不触发，卸载逻辑卡死 | 用 `0.01ms` |
| 只在 CSS 处理减少动效 | JS 动画仍播放 | JS 同步 matchMedia 并监听变化 |
| 跨文档 View Transition 当默认能力 | Firefox 无效果或行为异常 | 只作渐进增强，保证普通跳转 |
| `startViewTransition` 回调里请求数据 | 画面冻结，INP 恶化 | 预取与解码放回调外 |
| 快速切换时排队播放 | 状态与画面不一致 | 中断旧动画，以最后一次为准 |
| 无限循环动画无暂停 | 持续耗电，无法停止 | 提供暂停或随卸载停止 |

## 核对清单

- [ ] 每个动效都能说明传达的信息，装饰性动效已删除
- [ ] 使用最低可行层级，未过度引入动画库
- [ ] 时长、缓动与 stagger 来自令牌，无裸值
- [ ] 业务组件只经统一动效入口，未直接依赖库
- [ ] 退出动画播完再卸载，快速切换可中断
- [ ] 只动画 `transform`、`opacity`、`clip-path` 或谨慎的 `filter`
- [ ] 同屏并发、单动画时长与 `will-change` 在约束内
- [ ] LCP 元素不从 `opacity: 0` 淡入
- [ ] 无限循环动画可暂停或随卸载停止
- [ ] 减少动效用 `0.01ms`，JS 侧同步检查并监听变化
- [ ] 内容默认可见，不依赖动画显示
- [ ] View Transitions 有能力检测与降级，回调内不做重活
- [ ] 滚动驱动有 `@supports` 与默认可见状态
- [ ] 跨文档转场在 Firefox 下正常跳转
- [ ] 框架集成优先内置过渡，库迁移有回归用例

## 边界与指针

- WCAG 条款、焦点管理、可访问名称、键盘操作与响应式的完整要求归 [accessibility-and-responsive.md](accessibility-and-responsive.md)；本册只写与动效直接相关的实现。
- LCP、INP、CLS、包预算与 RUM 归 [performance-and-loading.md](performance-and-loading.md)；本册只写动效对指标的影响与约束。
- 动效组件的职责、props 与组合归 [components-and-api.md](components-and-api.md)；动效资产目录与 feature 布局归 [../structure/architecture-presentation.md](../structure/architecture-presentation.md)。
- 动画相关的浏览器测试、减少动效与键盘回归归 [../testing/index.md](../testing/index.md)；构建产物与 CDN 缓存归 [../operations/index.md](../operations/index.md)。

## 落地参考（核验日期 2026-12-06）

- View Transitions 同文档为 Baseline Newly available（2025-10-14）；跨文档未 Baseline，Firefox 不支持；React `<ViewTransition>` 仍为实验性。
- 滚动驱动动画 `animation-timeline: scroll()`/`view()` 为 Baseline Newly available（2026-10-27），按渐进增强使用。
- `prefers-reduced-motion` 与 `0.01ms` 是实践约定；WCAG 2.3.3 属 AAA，业界普遍作为基线执行，具体条款以可访问性分册为准。
- Motion、GSAP、Anime.js、Lottie 的包体与能力为公开资料与经验值（非标准）；第三方跑分与榜单未直验，只作参考；GSAP 插件免费状态按 2025 年公开信息，商业使用前复核许可。
- 同屏 8 个、700ms、`will-change` 3 个、stagger 400ms 为经验值（非标准）；框架版本与浏览器支持在生成前复核。
