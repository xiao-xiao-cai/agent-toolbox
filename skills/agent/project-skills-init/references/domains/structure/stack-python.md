# Python 生态布局（PyPA / FastAPI / Django / pytest）

读入时机：新建或调整 Python 项目的源码根、打包布局、FastAPI 或 Django 应用目录、pytest 测试位置时。

## 适用范围

覆盖 PyPA 的 flat 与 src 布局、可发布最小树与 `pyproject.toml` 元数据、目录名与导入名规则；FastAPI 官方树与社区四层；Django 的 project 与 app 两级结构；pytest 外置布局与发现规则；四者组合的冲突取舍。通用测试位置归 `cross-cutting-assets.md`；命名总则归 `principles-and-naming.md`；分层与架构风格归 `architecture-*`。

## 规范

### 1. 源码根：flat 与 src

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 发布型布局 | 源码放 `src/<package_name>/`（推荐） | 上包索引、被其他项目依赖、出 wheel | 构建后端、发布配置、下游依赖 | 「发布物源码在 `src/<package_name>/`，测试在根 `tests/`」 |
| 应用型布局 | 保持框架默认的 `app/` 或项目包（推荐） | 只部署、不发布 | Dockerfile、启动命令、脚手架产物 | 「应用代码保持 `app/`，不迁入 `src/`」 |
| 目录重复 | 不出现 `src/src/` 或 `src/<pkg>/<pkg>/`（必须） | 所有项目 | 目录树、导入语句 | 「源码根与包名各出现一次」 |

PyPA 官方原文树（占位符化，核验日期 2026-12-05）：

```text
<repo>/                    # flat
├── pyproject.toml
├── <package_name>/{__init__.py,<module>.py}
├── tests/
└── tools/
```

```text
<repo>/                    # src，同时是可发布最小树
├── LICENSE / README.md
├── pyproject.toml
├── src/
│   └── <package_name>/{__init__.py,<module>.py}
└── tests/
```

官方树另含 `noxfile.py`、`setup.py` 等可选文件；`dist/` 由构建生成，不入库。三点行为差异：

| 差异 | flat | src |
|---|---|---|
| 不安装能否直接运行 | 能 | 不能，需 editable 安装或 `PYTHONPATH=src` |
| 是否可能误用开发中的副本 | 可能，当前目录在 `sys.path` 首位，打包易漏文件 | 避免，导入包与项目根分离 |
| editable 安装的可见范围 | 把 `README.md`、`setup.py` 也放进导入路径 | 只暴露包内文件 |

`pyproject.toml` 最小元数据（PEP 621）：

```toml
[project]
name = "<distribution-name>"
version = "0.1.0"
description = "<one-line summary>"
requires-python = ">=3.11"
license = "MIT"
dependencies = []
```

命名规则（官方明确）：发行名用连字符，包目录名与导入名用下划线，二者逐字对应；`example-package` 对应 `src/example_package/`。目录名即导入名，不再加一层同名目录。

### 2. FastAPI 大型应用

FastAPI 官方原文树（核验日期 2026-12-05）：

```text
app/
├── __init__.py / main.py / dependencies.py
├── routers/
│   └── __init__.py / items.py / users.py
└── internal/
    └── __init__.py / admin.py
```

职责：`app/__init__.py` 与各子目录的 `__init__.py` 使目录成为包；`main.py` 创建 `FastAPI()` 并 `include_router()`，只做装配；`dependencies.py` 放跨 router 复用的鉴权、分页、会话；`routers/*.py` 每个业务域一个 `APIRouter`，只做 HTTP 适配；`internal/*.py` 放内部或共享 router，挂载时可覆盖前缀与标签。

两条官方细节：导入子模块而不是 `router` 变量（`from .routers import items, users`，再用 `items.router`），避免同名覆盖；`APIRouter(prefix=...)` 不能以 `/` 结尾，因为路径操作自身以 `/` 开头。入口用 `[tool.fastapi] entrypoint = "app.main:app"` 声明。

社区四层（社区惯例，非官方；官方只给到包、routers、internal）：`api/` 做 HTTP 适配与版本聚合，`core/` 放配置、安全与日志，`models/` 放 ORM 实体，`schemas/` 放 Pydantic 输入输出，`services/` 放业务规则，`repositories/` 放数据访问，`db/` 放会话与迁移入口。

依赖方向固定为 `api → services → repositories → models`；`schemas` 可被 api 与 services 共同引用，`models` 不得 import `api`。`api/v1/` 的版本目录同属社区惯例，`router.py` 只做挂载。

### 3. Django：project 与 app

Django 官方生成树（`startproject` 与 `startapp`，Django 6.1，核验日期 2026-12-05）：

```text
<repo>/
├── manage.py
└── <project>/{__init__,settings,urls,asgi,wsgi}.py

<app>/
├── {__init__,admin,apps,models,tests,views}.py
└── migrations/__init__.py
```

职责：`manage.py` 是命令行入口；`<project>/` 是项目包，同时是导入路径前缀；`settings.py` 是全站配置；`urls.py` 是根 URLconf；`asgi.py`、`wsgi.py` 是服务器入口；`apps.py` 声明 `AppConfig`；`models.py`、`views.py`、`admin.py` 分别承载模型、请求处理与后台注册；`migrations/` 归 app；`tests.py` 可改为 `tests/` 包。

Django 天然是「一个 project 包 + N 个 app 包」，不借 monorepo 工具也有模块边界。app 数量超过 5 个（经验值，非标准）时，可把 app 收进 `apps/<app>/`，并把 `<project>/settings.py` 拆成 `config/settings/{base,dev,prod}.py`；两项均为社区惯例，官方教程保持平铺，`manage.py` 仍在根。

采用 `apps/` 收纳或 settings 拆分时必须同步三处：`INSTALLED_APPS` 写 `apps.<app>`；每个 app 的 `AppConfig.name` 写 `apps.<app>`；`DJANGO_SETTINGS_MODULE` 指向实际模块，如 `config.settings.prod`。少改一处，启动即报模块找不到。

路由由 `urls.py` 的 `path()` 与 `include()` 决定，物理目录不构成 URL；引用其他 URLconf 一律用 `include()`，唯一例外是 `admin.site.urls`。app 因此可挂到任意前缀下，目录移动不等于 URL 变化。

### 4. pytest 外置测试

pytest 官方推荐外置布局（核验日期 2026-12-05）：

```text
<repo>/
├── pyproject.toml
├── src/<package_name>/
└── tests/{test_<module>.py,conftest.py}
```

发现规则是硬性的：文件名只认 `test_*.py` 与 `*_test.py`；函数与方法以 `test` 开头；测试类以 `Test` 开头且不能有 `__init__`。测试放在包内会被打进 wheel，安装后还与同名 `tests` 冲突，应外置。

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = "--import-mode=importlib"
```

新项目用 `--import-mode=importlib`；使用默认 `prepend` 时官方强烈建议 src 布局。不用 editable 安装时，用 `pythonpath = ["src"]` 或 `PYTHONPATH=src pytest` 让导入指向源码根，而不是把测试目录加入路径。

### 5. 四者组合的冲突与取舍

| 场景 | 冲突 | 取舍 |
|---|---|---|
| FastAPI 应用要发布 | 官方 `app/` 在根，PyPA 推荐 `src/` | 对外发布改为 `src/<pkg>/app/`；只内部部署保持 `app/` |
| Django 与 pytest | app 内 `tests.py`，pytest 推荐外置 | 单 app 保留 app 内 `tests/` 包；跨 app 集成测试放根 `tests/` |
| Django 与 src 布局 | `manage.py` 在根，包进 `src/` 需改 `sys.path` | 不建议；Django 项目通常不发布，保持官方布局 |
| 单体 API 后期拆包 | `app/` 已含全部业务 | 先把 `services/` 抽成顶层包，再迁 workspace |

判据只有一条：要发布到包索引就用 src，只部署到服务器就用框架应用布局；不为了「统一」把 Django 塞进 `src/`。

## 项目化示例

- **S 单人内部 FastAPI 服务**：`app/{main.py,routers/,services/,schemas/}`，根 `tests/` 放接口测试，`pyproject.toml` 只留运行依赖。规则 5–7 条，重点在入口只装配、测试外置、配置走环境变量。
- **M 可发布 Python 库**：`src/<pkg>/`、根 `tests/`、`py.typed`、`docs/`；构建后端与元数据集中在 `pyproject.toml`；CI 跑 editable 安装、构建与 `pytest`。规则 8–10 条，重点在包名与导入名一致、无 `src/src`、`dist/` 不入库。
- **L Django 多 app 站点**：`config/settings/{base,dev,prod}.py`、`apps/` 收纳 6–10 个 app、根 `tests/` 放跨 app 集成测试；三处配置同步。规则 10–12 条，重点在 app 边界、迁移归属与路由 `include()`。

## 核对

```bash
python -c "import <package_name>"
python -m build
python -m pytest --collect-only
python manage.py check
```

构建后核对 wheel 内容是否含测试与多余目录；`--collect-only` 确认测试真被发现，而不是静默收集到 0 个。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `src/src/` 或 `src/<pkg>/<pkg>/` | 导入路径错位，打包内容重复 | 源码根与包名各保留一层 |
| 缺 `__init__.py` | 目录不是包，`import app.routers` 失败 | 每个包目录补 `__init__.py` |
| `main.py` 写业务逻辑 | 入口膨胀，无法单测 | 逻辑进 `services/`，入口只装配 |
| `from .routers.items import router` | 多个 router 同名覆盖 | 导入子模块，用 `items.router` |
| `APIRouter(prefix="/items/")` | 路径出现双斜杠或匹配异常 | 前缀末尾不带 `/` |
| 用 `apps/` 收纳但未改 `AppConfig.name` | app 加载失败或迁移找不到 | 三处配置同步 |
| 测试放在包内 | 测试进 wheel，安装后命名冲突 | 外置到根 `tests/` |
| flat 布局配默认 `prepend` | 导入到工作区副本，CI 结果失真 | 改 src，或配 `pythonpath` 与 importlib |
| `setup.py` 与 `pyproject.toml` 双份元数据 | 版本与依赖不一致 | 以 `pyproject.toml` 为唯一来源 |

## 边界与指针

- 跨语言的测试目录、fixtures 与覆盖率产物位置归 `cross-cutting-assets.md`；本页只管 pytest 的发现与导入配置。
- 包名、模块名与文件名的通用规则归 `principles-and-naming.md`；本页只写「目录名 = 导入名」这条生态硬约束。
- 分层、整洁、六边形、DDD 等风格归 `architecture-*`；FastAPI 社区四层只作目录映射，不替代风格选型。
- 依赖管理与虚拟环境工具的取舍归 `../operations/index.md` 与语言分册。

## 落地参考（核验日期 2026-12-05）

- PyPA《src layout vs flat layout》与《Packaging Python Projects》：行为差异、最小树、PEP 621 元数据。https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/
- FastAPI《Bigger Applications》：官方树、子模块导入、`prefix` 不以 `/` 结尾、`[tool.fastapi]` 入口。https://fastapi.tiangolo.com/tutorial/bigger-applications/
- Django 6.1 教程：`startproject` 与 `startapp` 生成树、project/app 定义、`include()` 路由。https://docs.djangoproject.com/en/stable/intro/tutorial01/
- pytest《Good Integration Practices》：外置布局、发现规则、`--import-mode=importlib`、`pythonpath`。https://docs.pytest.org/en/stable/explanation/goodpractices.html
- 版本变化：Django 6.x 生成器仍以单文件 `settings.py` 为默认；PEP 639 的 `license` 写法在旧构建后端上可能不被接受，生成前按项目构建后端复核。
