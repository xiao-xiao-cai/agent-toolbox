# JavaScript 与 TypeScript 生态布局（Next.js / Vite / Vue / Angular / React）

读入时机：新建前端项目、选路由机制、调整 Next.js 路由目录、配置 Vite 入口与产物、搭 Vue 或 Angular 目录、给 React 团队定结构规则时。

## 适用范围

覆盖 Next.js App Router 的顶层项、路由文件与四类目录语法、共置与组织策略；Vite 的根入口、静态资源、产物与库模式；create-vue 的典型目录；Angular 单 workspace 官方树；React 无官方结构时的团队规则；文件路由与配置路由的取舍。表现层架构归 `architecture-presentation.md`；多包 workspace 归 `monorepo.md`；通用命名归 `principles-and-naming.md`。

## 规范

### 1. Next.js：目录即路由

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 路由根 | App Router 用 `app/`；Pages Router 只留 `pages/`（必须） | 所有 Next.js 项目 | 目录树、`next.config.*` | 「路由只放 `app/`，不新增 `pages/`」 |
| 源码包裹 | 根配置拥挤时用 `src/app/`（可选） | 组件、测试与配置都在根 | `src/` 是否存在、`tsconfig` paths | 「应用代码统一放 `src/`，根只留配置」 |
| 公开资源 | `public/` 原样对外，文件名即 URL（推荐） | 有 favicon、robots、静态图片 | `public/` 清单与引用 | 「`public/` 只放不需构建的文件」 |
| 生成声明 | `next-env.d.ts` 不手改、不入库（推荐） | TypeScript 项目 | 文件头注释、`.gitignore` | 「生成文件由 `next dev` 重建」 |

官方顶层文件包括 `next.config.js`、`package.json`、`instrumentation.ts`、`proxy.ts`、`.env*`、`eslint.config.mjs`、`.gitignore`、`next-env.d.ts`、`tsconfig.json` 或 `jsconfig.json`；目录只有 `app/`、`pages/`、`public/` 与可选的 `src/`。

路由文件约定：`layout` 包裹子段且保留状态；`page` 是公开路由的必要条件；`route` 是 API 端点，与 `page` 二选一；`template` 每次导航重新渲染；`loading`、`error`、`global-error`、`not-found` 分别承担加载、错误、全局错误与 404 边界；`default` 是并行路由的回退页。

| 语法 | 示例 | 含义 |
|---|---|---|
| `(group)` | `app/(marketing)/page.tsx` | 分组，不影响 URL，组内可有独立 layout |
| `_folder` | `app/blog/_components/` | 私有目录，排除出路由 |
| `[slug]`、`[...slug]`、`[[...slug]]` | `app/blog/[slug]/page.tsx` | 动态段、catch-all、可选 catch-all |
| `@slot`、`(.)`、`(..)`、`(...)` | `app/@sidebar/`、`app/feed/(..)photo/` | 并行路由插槽、拦截路由 |

共置规则：文件夹定义 URL 段，但只有 `page.js` 或 `route.js` 使路由公开；即使公开，也只有 `page`/`route` 返回的内容发到客户端，其余文件可安全共置。`_folder` 只用于组织或避免未来命名冲突，不是必需。

三种合法组织策略（官方明确 unopinionated，可混用）：代码放 `app/` 外（`components/`、`lib/` 在根，适合大型应用）；代码放 `app/` 内顶层（`app/_components/`，适合同域共置）；按路由段拆分（`app/(shop)/cart/_components/`，适合按域隔离）。`components/`、`lib/`、`hooks/` 没有框架语义，换成 `ui/`、`utils/` 等价，团队一致即可。

推荐落地树（按官方策略一与策略三组合，推导）：

```text
<app>/
├── app/
│   ├── layout.tsx / page.tsx / globals.css
│   ├── (marketing)/{layout.tsx,page.tsx}
│   ├── (shop)/{cart/page.tsx,account/page.tsx}
│   ├── blog/{page.tsx,[slug]/page.tsx,_components/Post.tsx}
│   └── api/health/route.ts
├── components/  lib/
├── public/
├── next.config.ts / tsconfig.json / package.json
```

### 2. Vite：入口在根，产物在 dist

- `index.html` 放项目根（必须），它是开发期服务器与构建的入口，移进 `public/` 即失效。
- `public/` 的文件原样复制到产物根目录（推荐），适合 favicon、`robots.txt` 与不需哈希的下载文件。
- 参与构建的资源放 `src/assets/`（推荐），经 import 后获得哈希与压缩。
- 产物目录保持默认 `dist/`（推荐）；多页应用把每个 `.html` 写入 `rollupOptions.input`（可选）。

Vite 开发期是服务器，`index.html` 被视为源码并进入模块图，`<script type="module">` 会被解析；`public/` 的文件原样复制到产物根目录，不经过哈希与压缩；`src/assets/` 中的资源被 import 后才进入构建管线。多页应用把每个 HTML 作为独立入口登记，而不是复制多份 `index.html`。

Vite 应用树（推导）：

```text
<app>/
├── index.html / vite.config.ts / package.json
├── public/
└── src/{main.ts,App.vue,components/,features/,lib/,assets/}
```

库模式：`src/index.ts` 是公共 API，`dist/` 是产物，`vite.config.ts` 配 `build.lib`，`package.json` 的 `exports` 指向 `dist`。

```json
{
  "name": "<lib-name>",
  "type": "module",
  "files": ["dist"],
  "main": "./dist/<lib-name>.umd.cjs",
  "module": "./dist/<lib-name>.js",
  "exports": {
    ".": { "import": "./dist/<lib-name>.js", "require": "./dist/<lib-name>.umd.cjs" },
    "./style.css": "./dist/<lib-name>.css"
  }
}
```

`main`、`module`、`exports` 都指向 `dist`，不指向 `src/*.ts`；`files` 只含产物，避免把源码与测试发布出去。

### 3. Vue：create-vue 脚手架

Vue 官方 Quick Start 可确认：推荐 `npm create vue@latest`（create-vue），基于 Vite 与单文件组件；交互式选择 TypeScript、JSX、Vue Router、Pinia、Vitest、E2E、ESLint、Prettier；构建产物在 `./dist`；不需要 SSR 时直接用 Vite，不必上 Nuxt。

典型产物（脚手架约定，官方 Quick Start 未逐目录列出，未逐项直验；实际以生成结果为准）：

```text
<app>/
├── e2e/  public/
├── src/{assets/,components/,views/,router/,stores/,App.vue,main.ts}
├── index.html
├── vite.config.ts / tsconfig*.json / package.json
```

| 目录 | 判据 |
|---|---|
| `components/` | 无路由语义、可复用；页面级组件不放这里 |
| `views/`（或 `pages/`） | 一个路由一个文件，只做页面编排 |
| `router/` | 只放路由表与守卫，不放页面实现 |
| `stores/` | 按领域一个 store，不建「全局大 store」 |
| `assets/` | 被 import 的图片与字体；不需处理的文件放 `public/` |

Vue 官方风格指南建议组件名使用多词，避免与原生标签冲突；这也是 `views/` 与 `components/` 分离的动机之一。`views/` 与 `components/` 的边界靠团队自律，脚手架不会强制。

### 4. Angular：workspace 与目录一致

Angular 单应用 workspace 官方树（standalone 默认，核验日期 2026-12-05）：

```text
<workspace>/
├── angular.json / package.json / tsconfig*.json
├── public/
└── src/
    ├── app/{app.ts,app.html,app.css,app.config.ts,app.routes.ts,app.spec.ts}
    ├── index.html / main.ts / styles.css
```

`angular.json` 是所有项目的构建、服务与测试配置，其中的入口、资源、样式与 `outputPath` 必须与目录一致；改目录不改配置，CLI 直接找不到入口。standalone 已是默认，新项目通常没有 `AppModule`，根组件由 `app.ts` 承担，providers 在 `app.config.ts`，路由在 `app.routes.ts`。`--standalone false` 才会生成 `app-module.ts`。

多项目 workspace 用 `ng new <ws> --no-create-application`，再 `ng generate application` 与 `ng generate library`，项目落在 `projects/` 下；库有独立 `package.json` 与唯一公共入口 `public-api.ts`。包边界、发布与版本细节归 `monorepo.md`，本页只确认目录与 `angular.json` 对齐。

### 5. React：没有官方结构

React 官方文档讲组件、状态与路由库选择，不提供项目目录规范。结构由宿主决定：

宿主决定结构：Next.js 用 `app/` 文件路由；Vite + React 用根 `index.html` 加 `src/`；React Router 框架模式用 `app/routes/` 文件路由；组件库用 `src/index.ts` 加按组件分目录。

团队自定义时的四条最小规则（工程共识，无官方背书）：组件文件 PascalCase，hooks 用 `useXxx.ts`；页面或路由组件与可复用组件分目录；按 feature 共置时，feature 内自带 `api/`、`hooks/`、`components/`；`components/` 不得反向 import `pages/`。

### 6. 文件路由与配置路由

| 维度 | 文件路由（Next.js、React Router 框架模式） | 配置路由（Vue Router、Angular Router、React Router 声明式） |
|---|---|---|
| 路由真相 | 目录结构 | 路由表文件，如 `router/index.ts`、`app.routes.ts` |
| 新增页面 | 建目录与 `page` | 建组件并改路由表 |
| 目录自由度 | 低，目录即 URL | 高，目录可任意 |
| 重构风险 | 移动目录即改 URL | 移动文件不影响 URL |
| 共置 | 天然支持 | 需自行约定 |

文件路由把结构约束变成功能，适合内容站、营销页与需要共置的页面；配置路由把结构与 URL 解耦，适合结构频繁调整的后台系统。选型后目录规则随路由机制走，不把两套混在同一应用里。

## 项目化示例

- **S Vite + Vue 后台**：根 `index.html`、`src/{views,components,router,stores,assets}`、`public/` 只放 favicon；路由表集中 `router/index.ts`。规则 6–8 条，重点在入口位置、views 与 components 分界、资源走 import。
- **M Next.js 内容站 + 商城**：`app/(marketing)` 与 `app/(shop)` 分组、路由段内 `_components/`、跨域 UI 放根 `components/`、`lib/` 放数据访问；`app/api/*/route.ts` 做端点。规则 8–10 条，重点在只有 `page`/`route` 公开、私有目录用 `_`、`public/` 边界。
- **L Angular workspace**：`projects/<app>` 两个应用 + `projects/<lib>` 共享库；`angular.json` 与目录同步，库以 `public-api.ts` 导出。规则 10–12 条，重点在 workspace 成员、库入口与构建目标；包发布细节归 `monorepo.md`。

## 核对

```bash
npm run build
npx tsc --noEmit
npx vite build
npx ng build
npx next build
```

`next build` 输出的路由表可核对公开路由数量；`vite build` 后检查 `dist` 是否只含预期入口；`ng build` 失败时先对照 `angular.json` 的路径。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 把 `index.html` 放进 `public/` | Vite 入口失效 | 移到项目根 |
| 在 `public/` 放需哈希的图片 | 不参与构建，缓存策略不可控 | 移到 `src/assets/` 并用 import |
| Next.js 用 `index.tsx` 当路由 | App Router 不认，页面 404 | 改为 `page.tsx` |
| 在 `app/` 放辅助文件却期望不打包 | 文件被发送到客户端 | 放 `_folder` 或移到 `app/` 外 |
| `components/` 反向 import `pages/` | 依赖成环，复用层耦合路由 | 页面依赖组件，单向 |
| 改 Angular 目录不改 `angular.json` | CLI 找不到入口 | 同步构建目标 |
| 库的 `main` 指向 `src/*.ts` | 消费者无法直接运行 | 指向 `dist` 并维护 `exports` |

## 边界与指针

- 前端表现层模式、feature 布局、状态放哪归 `architecture-presentation.md`；本页只写框架目录约束。
- 多包 workspace、包边界与发布单元归 `monorepo.md`；Angular 多项目只保留目录与配置一致性。
- 组件与文件命名总则归 `principles-and-naming.md`；PascalCase 与 hooks 前缀只作生态默认。
- 构建产物、生成代码与测试目录的跨语言规则归 `cross-cutting-assets.md`。

## 落地参考（核验日期 2026-12-05）

- Next.js《Project structure》与路由文件约定（文档更新于 2026-07）：顶层项、四类目录语法、共置规则、三种策略。https://nextjs.org/docs/app/getting-started/project-structure
- Vite《Project Structure》《Building for Production》《Library Mode》：根 `index.html`、`public/`、`src/assets/`、`dist/`、多页入口与 `exports`。https://vite.dev/guide/
- Vue《Quick Start》：create-vue、Vite、SFC、特性选项与 `dist` 产物。https://vuejs.org/guide/quick-start.html
- Angular《Workspace and project file structure》《Standalone components》：`angular.json`、`src/` 与 `projects/`、standalone 默认。https://angular.dev/reference/configs/workspace-config
- React 官方文档无项目结构章节；宿主导向的判断来自 react.dev 的路由与框架说明。https://react.dev/learn
- 版本变化：Next.js 的 `proxy.ts` 与路由约定随版本调整；Angular 默认 standalone、`app.config.ts` 为当前生成器形态；Vite 的 Rolldown 选项在部分版本取代 `rollupOptions`，生成前按项目版本核对字段。
