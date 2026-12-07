# 前后端分离项目结构

读入时机：判断前后端是否分离、选仓库形态、放契约层、校验生成物、定配置注入位置与部署拓扑时。

## 适用范围

覆盖代码、构建、部署三层分离的差别，Polyrepo、monorepo、后端内嵌三种仓库形态，契约层的方案与三条结构规则，目录职责与命名，配置注入位置，构建与部署产物。不覆盖：前端 feature 布局、状态层与组件边界归 `architecture-presentation.md`；Next、Vite、Vue、Angular 的官方树归 `stack-js-ts.md`；后端框架树归 `stack-python.md`、`stack-jvm.md`、`stack-go-rust.md`；CI、部署流水线与配置取值归 `../operations/index.md`；契约内容与版本兼容归 `../backend/api-*`；单应用源码根归 [single-app.md](single-app.md)；多包工作区归 [monorepo.md](monorepo.md)。

## 规范

### 1. 三层分离

「分离」常指三件不同的事，混用会让结构决策失焦。

| 层次 | 含义 | 结构影响 | 判定证据 |
|---|---|---|---|
| 代码分离 | 两套源码、两套依赖 | 两个源码根或两个包 | 根目录是否同时有 `package.json` 与后端清单 |
| 构建分离 | 各自构建，产物形态不同 | 两套构建配置与产物目录 | 构建脚本数量、产物目录 |
| 部署分离 | 不同域名、服务器或 CDN | CORS、网关、Cookie、环境注入 | 部署描述、网关配置、域名 |

部署分离与仓库形态无关：一个仓库完全可以产出两个独立部署的产物。先定部署边界，再选仓库形态；把「部署分离」直接等同于「两个仓库」是常见的结构误判。

### 2. 三种仓库形态

**Polyrepo + 契约**：两个仓库，跨仓只通过已发布的契约耦合；适合外包、多团队与合规隔离。

```text
repo-web/            repo-api/
├── src/             ├── src/
├── public/          ├── migrations/
├── package.json     ├── pyproject.toml
├── vite.config.ts   ├── openapi.json     # CI 导出
└── Dockerfile       └── Dockerfile
```

后端在 CI 导出 `openapi.json` 并发布为版本化制品，前端据此生成类型或客户端；破坏性变更升版本前缀，不删旧字段。优点是权限与发布独立；代价是跨端改动两个 PR，契约容易漂移。

**Monorepo**：契约与实现同 PR 修改，一次 clone 完成全链路联调；适合同团队且契约频繁变动的产品线。

```text
product/
├── apps/
│   ├── web/            # 路由、features、public/
│   └── api/            # api、domain、infra、tests/
├── packages/
│   ├── contracts/      # openapi.yaml + 生成类型
│   └── ui/
├── infra/              # compose、nginx、k8s
├── package.json
├── pnpm-workspace.yaml
└── .env.example
```

优点是契约同 PR、联调一次 clone；代价是工作区工具与两套工具链并存，权限也退到仓库级。

**后端内嵌前端**：前端产物由后端静态托管，一套部署、一个域名。

```text
service/
├── backend/           # app/ + pyproject.toml
├── frontend/          # src/ + package.json + vite.config.ts
├── static/            # 前端构建产物复制目标
├── Dockerfile         # 多阶段构建
└── compose.yaml
```

适合管理后台、内部工具与演示项目；优点是部署与本地启动最简单，代价是前端不能独立发布，也通常没有边缘缓存。

### 3. 契约层

分离之后，唯一必须严格管理的共享物是契约。OpenAPI 为源时按下列决策点落地，其中位置、生成物与变更流程是结构侧的硬规则；契约内容与版本兼容规则归 `../backend/api-*`：

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 契约位置 | 放 `packages/contracts/openapi.yaml`（monorepo）或独立契约仓，不放前端目录与后端静态资源目录（必须） | 有跨端调用 | 契约文件位置、生成配置 | 「契约只放一处，前端目录不放第二份」 |
| 契约来源 | REST 用 OpenAPI 为源；全 TS 或 BFF 可用 schema 为源（推荐） | 新增或改造 API | API 风格、生成配置 | 「从实现或 schema 生成，不手写镜像」 |
| 生成物 | 入库或构建时生成二选一；入库时文件头写禁止手改，CI 重新生成后无 diff（必须） | 生成类型或客户端 | CI 配置、生成命令 | 「生成物入库就必须有校验」 |
| 版本路径 | URL 前缀 `/api/v1` 与契约文件路径、生成物目录一致；兼容与弃用规则归后端（必须） | 对外或多个客户端 | 路由前缀、契约路径 | 「路径前缀与契约版本一一对应」 |
| 变更流程 | 契约与后端实现同一 PR，前端生成物随契约更新（必须） | 有跨端调用 | PR 记录、评审清单 | 「契约 diff 与实现同 PR 评审」 |

Schema 为源（tRPC、GraphQL）只在全 TS 或 BFF 可用；手写共享类型只适合极小项目，且容易与实现漂移；无契约只用于原型，字段改名即运行时崩。

生成物入库策略的通用规则归 `cross-cutting-assets.md`，本册只定契约位置与校验。契约字段、错误码、分页、幂等、版本兼容与弃用归 `../backend/api-*`；本册只定位置、生成与 PR 流程。

### 4. 目录职责与命名

| 目录或对象 | 命名与约定 | 职责 | 禁放 |
|---|---|---|---|
| `apps/web` 或 `admin`、`mobile` | 端名，不用 `frontend` | 路由、feature、组件、API client 装配 | 后端逻辑、跨域复用的 UI |
| `apps/api` 或 `worker`、`gateway` | 角色名 | HTTP 适配、领域、基础设施 | 前端构建产物 |
| `packages/contracts` | 不叫 `types`、`shared` | OpenAPI 与生成类型 | 手写业务逻辑 |
| `infra/` | 不叫 `deploy`、`ops` | 网关、证书、IaC、compose | 应用代码 |
| 前端公开变量 | `VITE_`、`NEXT_PUBLIC_` 等公开前缀 | 构建时注入 | 密钥、内部地址 |
| 后端变量 | 全大写蛇形，无公开前缀 | 运行时读取 | 前端可见 |
| 环境文件 | `.env.example` 入库，`.env*` 忽略 | 模板与本地覆盖 | 真实值 |

### 5. 配置与环境

配置的位置是结构决策，取值归运维。12-Factor 的三条相关要求：III 配置存环境变量，`.env.example` 入库、`.env*` 忽略；V 构建与运行分离、产物不可变，一次构建多环境注入或每环境构建一次；X 开发与生产尽量一致，同一镜像晋级而不用生产专用分支。

前端变量在构建期被静态替换，因此「一次构建、多环境部署」需要运行时配置：

| 策略 | 做法 | 适用 | 代价 |
|---|---|---|---|
| 构建时注入 | 变量在构建期内联 | 单环境或每环境单独构建 | 一次构建不能多环境复用 |
| 运行时配置 | `public/config.json` 加启动时加载校验 | 一次构建多环境部署 | 多一次请求与校验逻辑 |
| 服务端注入 | SSR 渲染时读取环境 | Next、Nuxt 等同构 | 依赖服务端运行时 |

运行时配置放 `apps/web/public/config.json`，读取与校验放 `src/lib/config.ts`。后端 profile 只定位置：Spring 用 `application-{profile}.yml`，Django 用 `settings/{base,dev,prod}.py`，FastAPI 与 Go 用配置模块读环境；密钥一律走环境变量，取值与密钥管理归 `../operations/index.md`。

### 6. 构建与部署产物

| 单元 | 构建命令 | 产物 | 去向 |
|---|---|---|---|
| 前端（Vite） | `vite build` | `dist/` | CDN、Nginx 或对象存储 |
| 前端（Next SSR） | `next build` | `.next/` | Node 服务 |
| 前端（Next 静态导出） | `next build` 加导出配置 | `out/` | 静态托管 |
| 后端（Python） | `uv build` 或镜像 | `dist/*.whl` 或镜像 | 应用服务器或 K8s |
| 后端（JVM） | `mvn package` 或 `gradle build` | `target/*.jar` 或 `build/libs/*.jar` | 应用服务器或 K8s |

| 拓扑 | URL 形态 | CORS 与 Cookie | 缓存 |
|---|---|---|---|
| 同域不同路径（推荐） | `app.example.com/` 与 `/api` | 反代下无跨域，Cookie 同站 | 静态资源可缓存 |
| 不同子域 | `app.example.com` 加 `api.example.com` | 需 CORS 与凭证策略 | 可分别缓存 |
| 同一进程 | `/` 与 `/api` 同一服务 | 无跨域 | 通常无边缘缓存 |

同域反代可以绕开 CORS 与 Cookie SameSite，这是结构影响运维复杂度的典型例子。

### 7. 变体

| 变体 | 结构特征 | 适用 | 注意 |
|---|---|---|---|
| BFF | 前端专属后端，聚合下游服务 | 多端复用同一后端 | 属于前端团队，不含业务规则 |
| SSR 或同构 | 前端服务端同时渲染与代理 API | SEO、首屏 | 部署从静态变为 Node 服务，缓存策略改变 |
| 微前端 | 多个前端应用组合为一个站点 | 多团队独立发布 | 需要壳应用、路由与样式隔离、共享依赖约定 |
| 独立契约仓 | `api-contracts` 仓只放 OpenAPI 与生成产物 | 多消费方（Web、App、第三方） | 需版本发布与兼容性检查 |

## 项目化示例

**S · 内部管理后台（内嵌）**：`service/{backend,frontend,static}` 加多阶段 `Dockerfile`，前端产物复制进 `static/`，契约由同仓 `openapi.json` 生成类型，同域部署。规则量 4–6 条：形态选择、产物目录、构建顺序、同域部署、环境模板。

**M · 前后端 monorepo**：`product/apps/{web,api}` 加 `packages/contracts`、`infra/`，pnpm 与 Python 各一个锁文件，契约与实现同 PR，CI 校验生成无 diff，部署走同域反代。规则量 8–10 条：在 S 之上加契约位置、生成物校验、版本前缀、工作区边界、部署拓扑。

**L · 多端加 BFF 与独立契约仓**：`apps/{web,admin,mobile}` 加 `apps/bff`，契约独立成 `api-contracts` 仓并按兼容性检查发布；Web 静态托管，BFF 与 API 分域部署。规则量 12–14 条：在 M 之上加契约版本与弃用流程、BFF 归属、多端构建矩阵、缓存策略、跨域与凭证。

## 核对

- `rg -l "openapi"` 找契约引用，确认只有一处源文件，前端目录没有第二份；重跑生成命令后 `git status --short` 无 diff。
- `git check-ignore -v apps/web/dist .next out` 确认产物未入库，路径按项目实际替换。
- `rg "VITE_|NEXT_PUBLIC_|PUBLIC_" apps/web` 查公开变量，命中密钥名即前缀用错。
- `rg "location /api|proxy_pass" infra` 核对反代路由与契约版本前缀一致。
- 用一条命令启动全链路（compose 或 workspace script），确认本地联调不依赖手工起两个服务。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 契约放在前端目录 | 前端成了事实源，后端被反向驱动 | 移到 `packages/contracts` 或独立契约仓 |
| 手改生成类型 | 下次生成被覆盖，改动丢失 | 改契约后重新生成，生成物加禁止手改头 |
| 同一版本删旧字段 | 老客户端与缓存中的页面运行时崩 | 只增不删，破坏性变更升版本前缀 |
| 契约与实现分两个 PR | 上线中间态前后端不一致 | 同一 PR 提交契约、实现与前端生成物 |
| 前端读后端密钥变量 | 密钥被打进静态产物 | 公开前缀只放公开值，密钥留在服务端 |
| `infra/` 混进 `apps/` | 部署描述与应用代码耦合 | 部署描述统一进 `infra/` |
| 用通配符应付 CORS | 凭证与安全策略失效 | 明确来源，配合同域反代或凭证策略 |

## 边界与指针

- 前端 feature 布局、状态层与组件边界归 `architecture-presentation.md`。
- Next、Vite、Vue、Angular 官方树归 `stack-js-ts.md`；Django、FastAPI 归 `stack-python.md`；Spring 归 `stack-jvm.md`；Go 归 `stack-go-rust.md`。
- CI、部署流水线、环境与密钥取值归 `../operations/index.md`。
- 契约生成工具与兼容性检查的命令写在本册，但不抄上游 README。
- 生成物入库策略与产物目录归 `cross-cutting-assets.md`。
- 形态判定与前后端是否分离归 `forms-and-selection.md`；单应用源码根与通用模板归 [single-app.md](single-app.md)；多包工作区、包边界与发布单元目录归 [monorepo.md](monorepo.md)。
- 库与 SDK 的发布内容边界归 `library-and-cli.md`。

## 落地参考（核验日期 2026-12-05）

- Vite 默认产物为 `dist/`，入口 `index.html` 在应用根；Next.js SSR 产物为 `.next/`，静态导出为 `out/`；Angular 产物为 `dist/` 并有 `.angular/` 缓存。
- OpenAPI 生成常用 `openapi-typescript` 与 `openapi-generator`，兼容性检查常用 `oasdiff`；tRPC 与 GraphQL 的 schema 为源方案依赖后端同为 TS 或由 schema 服务端统一导出，后端异构时不适用。
- 12-Factor 的 V 要求构建、发布、运行严格分离，构建产物不可变。
- Spring Boot 的 profile 文件为 `application-{profile}.yml`，密钥仍走环境变量。
- 前端公开前缀（`VITE_`、`NEXT_PUBLIC_`）在构建期内联进产物，改名或调整前缀需要重建；框架版本与产物目录随版本演进，生成规则前复核当前官方文档。
