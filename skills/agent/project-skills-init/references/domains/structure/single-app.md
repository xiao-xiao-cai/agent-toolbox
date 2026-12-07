# 单应用仓库结构

读入时机：定源码根、搭单应用骨架、放入口、划 `tests/`、`docs/`、`scripts/` 与部署清单、判断是否升级为多包时。

## 适用范围

覆盖一个部署单元的应用：源码根三变体与选择规则、语言无关通用模板、入口唯一、升级为多包的信号。不覆盖：测试位置与产物位置归 `cross-cutting-assets.md`；框架官方树归 `stack-*`；多包归 [monorepo.md](monorepo.md)；前后端两个产物归 [fullstack.md](fullstack.md)；库与 CLI 的发布内容归 `library-and-cli.md`。

## 规范

### 1. 源码根三变体

源码根决定导入边界：仓库里谁 import 谁。三种变体只选一种。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 形态唯一 | 全仓只用一种源码根形态（必须） | 所有有代码的单应用 | 根目录的可导入包、清单里的源码目录配置 | 「新代码进既有源码根，不新增第二套根」 |
| 平铺 flat | 只用于脚本、教程与一次性工具（可选） | 文件很少、无发布 | 根目录文件数、启动命令是否为 `python main.py` | 「脚本留在根或 `scripts/`，平铺不当应用模板」 |
| 应用包 | `app/`、`<project>/` 或框架固定目录（推荐） | 只部署不发布、脚手架已生成 | 入口导入路径、`startproject` 或脚手架产物 | 「应用包名与入口导入路径一致」 |
| src 布局 | `src/<package>/`（推荐） | 要发布、要被依赖、用 pytest | 构建后端配置、`pythonpath`/`testpaths`、editable 安装 | 「源码在 `src/<package>/`，测试从已安装包导入」 |
| 安装前提 | src 布局运行前必须安装，开发期用 editable（必须） | 任何 src 项目 | 本地启动是否设置 `PYTHONPATH`；CI 是否安装当前包 | 「本地 `uv sync` 或 `pip install -e .`，不靠工作目录」 |
| 工作区副本与可见范围 | flat 可能导入工作区文件，src 的 editable 只暴露包内文件（必须防范 flat 的误用） | flat 存量或 src 项目 | 根目录同名的包与模块、清单外的同层文件 | 「测试与入口只经包名导入」 |
| 选择规则 | 发布→src（必须）；只部署→应用包（推荐）；用 pytest→src（推荐） | 新建或迁移项目 | 发布配置、部署方式、测试运行器 | 「按交付方式选根形态，不按偏好」 |

三点行为差异可以直接对照，来源为 PyPA《src layout vs flat layout》，核验日期 2026-12-05：

| 行为 | flat | src |
|---|---|---|
| 运行前是否必须安装 | 否 | 是，开发期用 editable 安装 |
| 是否误用工作区副本 | 会，当前目录在 `sys.path` 首位 | 不会，源码与仓库根隔离 |
| editable 安装可见范围 | 可导入 `README.md`、`setup.py` 等同层文件 | 只能导入包内文件 |

pytest 官方 Good Practices 对 src 布局给出强建议；uv、poetry、hatch 生成的新项目默认即 src，不改回 flat。

### 2. 语言无关通用模板

下表即最小模板，只约束职责与位置；框架自带目录树见 `stack-*`。

| 条目 | 档位 | 职责 | 禁放 |
|---|---|---|---|
| `<源码根>/` | 必须 | 运行时装配与业务代码 | 脚本、文档、测试数据 |
| `tests/` | 必须 | 自动化测试与 fixture | 生产代码、大体积测试资产 |
| `docs/` | 推荐 | 架构、ADR、运维手册、API 说明 | 站点构建产物 |
| `scripts/` | 可选 | 迁移、备份、开发辅助 | 应用入口、被运行时导入 |
| `<部署清单>` | 推荐 | Dockerfile、compose、k8s、Procfile | 环境密钥与真实值 |

README、LICENSE、依赖清单与锁文件、`.gitignore`、`.gitattributes`、`.env.example` 的根目录位置、公开/私有要求与协作文件矩阵见 [root-and-metadata.md](root-and-metadata.md)；本表只保留单应用结构相关条目。

### 3. 入口唯一

入口是启动命令与部署描述的落点；唯一入口让构建、日志与排障只有一条路径。

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 入口数量 | 唯一；确有多角色时每角色一个薄壳（推荐） | 有部署描述或启动命令 | 启动命令数量、镜像 `ENTRYPOINT` | 「一个入口只承担一种启动方式」 |
| 入口职责 | 只做装配：读配置、连依赖、注册路由、启动（必须） | 所有应用 | 入口文件长度、是否出现业务分支 | 「业务逻辑进模块，入口不写规则」 |
| 多入口 | 薄壳共享核心，不复制装配（推荐） | 有 worker、scheduler、CLI | 入口之间的重复代码 | 「多入口复用同一装配函数」 |
| 位置与部署一致 | 沿用框架默认名与路径，部署清单的复制路径与启动路径一致（必须） | 有框架约定、容器或进程管理 | 框架配置、Dockerfile `COPY` 与 `CMD` | 「改源码根或入口时同步改部署清单」 |

`shared/`（`common/`、`utils/`）的三条约束与变更频率判据归 `principles-and-naming.md`，本册只要求新增共享代码前确认没有反向依赖。

### 4. 变体

| 变体 | 树特征 | 适用 | 注意 |
|---|---|---|---|
| 脚本型 | 单文件或 `scripts/` 加一个入口 | 运维、数据迁移、一次性任务 | 无测试与配置分层，长大先补清单与测试 |
| 全栈一体 | 后端源码根加 `templates/`、`static/` | 服务端渲染、内部系统 | 前端不能独立发布，模板与产物同仓 |
| FaaS | `functions/<name>/handler.*` 加共享层 | 事件驱动、按需扩容 | 冷启动、共享代码的打包边界 |
| 分层式 | 不在此展开 | 第一层按技术角色切分 | 见 `architecture-mvc-and-layers.md` |
| 按域式 | 不在此展开 | 第一层按业务域切分 | 见 `architecture-ddd-and-modularity.md` |
| 模块化单体 | 不在此展开 | 未来可能拆服务 | 见 `architecture-ddd-and-modularity.md` |

变体可以叠加，但第一层只能有一种组织逻辑；第一层混用会让「该放哪」重新变成问题。

### 5. 升级为多包的信号

信号来自部署、构建、协作与发布四类证据，不来自目录数量。

| 信号 | 判据 | 升级动作 | 不升级的替代 |
|---|---|---|---|
| 两个以上部署单元 | 部署描述里有两套进程、镜像或域名 | `apps/` 多包 | 同镜像多薄壳入口 |
| 构建变慢 | 增量构建失效，常用起点 5 分钟，经验值（非标准） | 多包加任务编排 | 构建缓存、分模块测试 |
| 代码复制 | 同一段工具或类型在两个位置各一份 | 抽 `packages/` | 共享层加依赖方向约束 |
| 独立发布 | 外部消费者要求语义化版本 | 独立包或独立仓 | 发布产物与变更日志 |
| 目录冲突 | 同一目录多人频繁改动 | 按包划分归属 | 按域分目录加 CODEOWNERS |

多包会引入版本、构建编排、依赖提升与 CI 缓存四类成本，收益只在信号真实出现时为正；信号未出现前留在单应用，不提前拆 monorepo，「看起来更专业」不是理由。判定归 `forms-and-selection.md`，组织方式见 [monorepo.md](monorepo.md)。

## 项目化示例

**S · 单人脚本与小服务**：应用包布局，规则量 4–6 条（源码根、入口、测试位置、配置模板、部署清单、锁文件）。

```text
billing-cli/
├── pyproject.toml
├── uv.lock
├── .env.example
├── app/
│   ├── main.py
│   └── jobs/
├── tests/
└── Dockerfile
```

**M · 团队 Web 服务（src 布局 + pytest）**：测试从已安装包导入，`shared/` 只放无业务语义的代码，规则量 7–9 条。

```text
billing-service/
├── pyproject.toml
├── uv.lock
├── src/acme_billing/
│   ├── main.py
│   ├── api/
│   ├── domain/
│   ├── infra/
│   └── shared/
├── tests/
└── infra/Dockerfile
```

**L · 多角色模块化单体**：同一镜像、两个命令，仍按一个发布单元处理；业务包在 `internal/`，命令在 `cmd/`，规则量 10–12 条。

```text
platform/
├── go.mod
├── cmd/
│   ├── api/main.go
│   └── worker/main.go
├── internal/
│   ├── orders/
│   ├── billing/
│   └── platform/
├── tests/
└── deploy/
```

## 核对

- `git ls-files | awk -F/ '{print $1}' | sort -u` 确认顶层只有一套源码根。
- 在未设置 `PYTHONPATH` 的干净环境执行 `python -c "import <package>"`，失败说明安装前提未满足。
- `pytest --collect-only -q` 的收集数与 `tests/` 一致，根目录测试未被漏扫。
- `rg -n "COPY|CMD|ENTRYPOINT" <部署清单>` 的路径与入口一致。
- 新增文件前先答它属于源码根、`tests/`、`docs/`、`scripts/`、部署清单中的哪一个；答不出就先定位置。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| flat 布局根目录堆同名模块 | 本地命中工作区副本，CI 与本地行为不一致 | 迁 src，或显式配置导入路径并删同名文件 |
| src 项目靠 `PYTHONPATH=src` 启动 | 安装前提未验证，打包后导入失败 | 用 editable 安装，CI 安装当前包 |
| 入口里写路由与业务分支 | 入口膨胀，多角色入口各改一遍 | 入口只装配，逻辑进模块 |
| `shared/` 收纳第二个业务概念 | 共享层反向依赖领域，改动互相牵连 | 提升为独立模块，准入归 `principles-and-naming.md` |
| 测试目录与运行器默认路径不一致 | 用例收集为 0，CI 仍显示通过 | 对齐 `testpaths`/`include`，核对收集数 |
| 部署清单复制了源码根但启动路径未改 | 镜像启动失败或跑旧代码 | 改根或入口时同步改 Dockerfile |

## 边界与指针

- 测试位置、fixtures 与运行器扫描归 `cross-cutting-assets.md`。
- 构建产物、生成代码与缓存目录归 `cross-cutting-assets.md`。
- 框架官方树（Next、Vite、Vue、Angular、Django、Spring Boot、Go、Cargo、Tauri）归 `stack-*`，本册只写共性、偏离与例外。
- 共享层准入、目录深度与命名归 `principles-and-naming.md`。
- 根目录清单与协作文件位置归 `root-and-metadata.md`。
- 多包组织、包边界与发布单元目录归 [monorepo.md](monorepo.md)。
- 前后端两个产物的形态与契约归 [fullstack.md](fullstack.md)。
- 库、SDK、CLI 的发布内容边界归 `library-and-cli.md`；形态判定与迁移归 `forms-and-selection.md`、`anti-patterns-and-migration.md`。

## 落地参考（核验日期 2026-12-05）

- PyPA《src layout vs flat layout》列出三点差异：是否必须安装、是否误用工作区副本、editable 可见范围；结论支持发布型项目用 src。
- pytest 官方 Good Practices 建议 src 布局；收集范围由 `testpaths` 与 `python_files` 决定。
- FastAPI 大型应用官方树只有 `app/`、`main.py`、`dependencies.py`、`routers/`、`internal/`；Django `startproject` 生成外层项目包与 `manage.py`，`apps/` 收纳与 `settings/` 拆分是社区惯例。
- Spring Boot 声明不要求特定代码布局，但禁用默认包，主类放在根包。
- Go 官方服务端布局把业务包放 `internal/`、命令放 `cmd/`，未出现 `pkg/`；Next.js 只有含 `page`/`route` 的目录段构成路由。
- 上述行为随框架版本演进，生成规则前复核当前官方文档。
