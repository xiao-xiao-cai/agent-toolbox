# Python

读入时机：写或改 Python 服务、库或脚本，核对 `pyproject.toml`、锁文件、类型检查与 Ruff 配置；确定缩进、行宽与格式化入口，整理导入分组与文件命名，补公共接口 docstring，评审函数签名与不可变设计，或排查异步阻塞、任务取消、配置读取与测试收集问题时。

> 来源基线：PEP 8（L2，Python 官方风格指南）；Ruff、Black、mypy/pyright（L4，工具默认）。未直验：Ruff/Black 默认规则、mypy/pyright 具体版本。

## 适用范围

覆盖解释器版本与依赖锁定、工具链入口、格式与排版、包与模块可见性、命名、函数与类型设计、注释与文档、导入与文件组织、类型标注与运行时校验、序列化边界、异常链、asyncio 与 GIL、资源释放、配置、日志、pytest 与 FastAPI/Django 陷阱，只写语言与框架写法。

- 源码根 flat 与 src、FastAPI 与 Django 目录、pytest 发现规则归 [../../structure/stack-python.md](../../structure/stack-python.md)，本册不复制目录。
- 调用方可见的错误语义、日志字段与追踪归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)；服务分层与事务归 [../../backend/index.md](../../backend/index.md)。
- 通用命名、注释与工具基线归 [../index.md](../index.md)；测试分层与门禁归 [../../testing/index.md](../../testing/index.md)。
- 依赖治理、私服、审计与发布归 [../../operations/index.md](../../operations/index.md)；语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 解释器版本 | 3.11 及以上（推荐），新服务取 3.12 或 3.13 | 新项目 | `requires-python`、CI 矩阵、镜像标签 | 「源码按 Python 3.11 运行」 |
| 运行时 | 容器固定解释器小版本与发行版（推荐） | 部署 | Dockerfile、`python -V` | 「基础镜像锁定 Python 3.12」 |
| 包管理与锁 | uv 或 Poetry（推荐） | 所有项目 | `pyproject.toml`、`uv.lock` | 「包管理与锁文件由 uv 管理」 |
| formatter | Ruff format（推荐），Black 只用于存量项目 | 多人协作 | `[tool.ruff]`、pre-commit 配置 | 「ruff format 与 ruff check 共用配置」 |
| linter | Ruff，规则集显式选择（推荐） | 所有项目 | `[tool.ruff.lint] select` | 「规则按集启用，不靠默认全开」 |
| 类型检查 | mypy strict 或 pyright strict（推荐） | 公共库必须 | `[tool.mypy]`、`pyrightconfig.json` | 「公共模块 strict，无裸 `Any`」 |
| CI 入口 | 同步、lint、类型、测试四步（必须） | 有 CI | workflow 步骤与缓存 | 「安装依赖后依次跑四项检查」 |

- Ruff 默认行宽 88，PEP 8 对普通代码取 79，两个数字属于不同层次；项目在 `[tool.ruff] line-length` 显式配置后，以该键为唯一口径。
- 解释器版本决定可用语法：`X | None` 需 3.10，`TaskGroup`、`asyncio.timeout`、`except*` 需 3.11；CI 的最低版本要覆盖 `requires-python` 的下界，否则本地能跑而流水线失败。
- `from __future__ import annotations` 让注解在运行期是字符串，Pydantic 与 FastAPI 会解析；依赖运行时注解做反射的代码需复核，不需要前向引用时不加。
- 类型检查是静态契约而非运行时保证，外部输入仍要在边界校验；注解覆盖率高的模块缺陷暴露更早（经验值，非标准）。

## 格式与排版

PEP 8 是 Python 唯一的官方编码风格标准（L2），工具默认值与团队约定分属 L4 与经验值，三层不能混称。

| 项 | 口径（档位） | 落点 |
|---|---|---|
| 缩进 | 4 空格，禁 Tab，禁混用（L2 PEP 8） | `.editorconfig`、编辑器设置 |
| 行宽 | PEP 8 取 79；Ruff format 与 Black 默认 88；团队取 100 | `[tool.ruff] line-length` 或 `[tool.black] line-length` |
| 空行 | 顶层定义之间 2 个，类内方法之间 1 个（L2） | formatter 与评审 |
| 换行 | 括号内隐式续行，二元运算符置于行首（L2） | formatter |
| 文件 | UTF-8、无 BOM、LF、末尾换行、无尾随空白 | `.editorconfig` |

- 79、88 与 100 分属三个层次：79 出自 PEP 8 正文（L2），88 是 Ruff format 与 Black 的默认值（L4），100 是团队约定（非标准）；三者只选一个写进配置，`E501` 与 formatter 指向同一个键，否则 lint 与 format 互相打回。
- docstring 与块注释按 PEP 8 取 72 列，放宽代码行宽不改变注释口径。
- Python 没有花括号，块由缩进决定；字典、集合与参数列表的换行和尾随逗号交给 formatter，不手写对齐。
- 只保留一个格式化器：新项目用 Ruff format，Black 只用于存量项目；`ruff check` 负责规则与导入排序，pre-commit 与 CI 用 `--check` 阻断。
- `if`、`for`、`while` 写成单行只在极短分支上使用（惯例），复合语句不压成一行。
- 模块文件名 `snake_case.py`，包目录全小写；测试放 `tests/` 并镜像源码，或与被测模块同目录，文件名为 `test_<模块>.py`（pytest 惯例）；目录与发现规则归 [../../structure/stack-python.md](../../structure/stack-python.md)。
- 缩进与空行的取舍、工具冲突的处理顺序归 [../formatting-and-layout.md](../formatting-and-layout.md)。

## 项目与模块

- 模块是 `.py` 文件，包是带 `__init__.py` 的目录；导入路径由目录结构决定，不靠隐式命名空间约定，包树归 stack-python。
- `__all__` 声明公开面，单前导下划线是惯例而非访问控制，双下划线只做名称改写；真正的边界靠包拆分，跨包依赖方向可用 import-linter 校验（可选）。
- 源码布局的 flat 与 src 选择、框架默认目录与源码根重复层归 [../../structure/stack-python.md](../../structure/stack-python.md)。
- 公开 API 在 `__init__.py` 显式 re-export 并列入 `__all__`；公共库带 `py.typed` 标记内联类型，供类型检查器读取。
- 破坏性改动走弃用周期，`warnings.warn(..., DeprecationWarning, stacklevel=2)` 保留至少一个大版本；弃用节奏归 `../../operations/index.md`。
- 一个模块一个职责，`utils`、`common`、`helpers` 不得作为唯一模块名，包名与目录名逐字一致。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 模块 | 短、全小写，可含下划线 | `order_service.py` |
| 包 | 全小写，不鼓励下划线 | `billing` |
| 类与异常 | `CapWords`，异常以 `Error` 结尾 | `OrderService`、`OrderStateError` |
| 函数与变量 | `snake_case` | `place_order()`、`order_id` |
| 常量 | `UPPER_SNAKE_CASE` | `MAX_PAGE_SIZE` |
| 非公开 | 单前导下划线 | `_internal_helper` |
| 测试 | `test_<行为>` 或 `test_<条件>_<预期>` | `test_rejects_zero_qty` |

- `mixedCase` 只在对接既有 API 时保留；避免单字符 `l`、`O`、`I`，需要时用 `L` 替代。
- 跨包调用前先看 `__all__` 与模块是否以 `_` 开头，两者都表示内部；公开面收敛到包的 `__init__.py`，不鼓励调用方深入子模块。
- 公共函数写 docstring，说明参数、返回、抛出的异常与副作用；docstring 与类型标注冲突时以标注为准并修正文档。

## 函数与类型设计

- 函数只做一件事，保持一个抽象层级；长度、参数个数与嵌套深度按经验值（非标准）判断，超限时在评审中写明不拆的理由。
- 参数超过 4 个改用 dataclass、关键字参数或 `*` 分隔的仅关键字参数；布尔参数超过两个（经验值，非标准）改枚举或选项对象，调用点不出现 `create(True, False, True)`。
- 禁止可变默认参数（`def f(items=[])`），默认值在 `def` 执行时只求值一次，被所有调用共享；改为 `None` 加函数内初始化，Pydantic 字段用 `Field(default_factory=...)`。
- 同一函数要么都有返回值、要么都不返回（PEP 8）；`lambda` 不赋给标识符，需要名字时用 `def`。
- 返回 `X | None` 显式表达缺失，不用 `-1`、空字符串或哨兵值；集合与映射返回空容器，不返回 `None`。
- 优先不可变：`dataclass(frozen=True)`、`tuple`、`frozenset`；不就地修改入参，模块级不放可变状态。
- 公开函数与方法标注参数与返回值；`Protocol` 定义端口，`TypedDict` 描述 JSON 形状；裸 `Any` 只在边界出现并写原因。
- 类优先组合而非继承，继承层级控制在 2 层以内（经验值，非标准）；不建空壳抽象基类。
- 空值与序列化的具体写法见下一章；类型与设计的通用判断归 [../types-and-design.md](../types-and-design.md)。

## 类型、空值与序列化

- 公共函数与方法标注参数与返回值，mypy strict 或 pyright strict 通过；裸 `Any` 只在边界出现，并写 `# type: ignore[code]` 与原因。
- 用 `Protocol` 定义端口，减少继承耦合；用 `TypedDict` 描述 JSON 形状，`dataclass(frozen=True)` 或 Pydantic 模型承载领域数据，禁止 `dict[str, Any]` 充当领域对象。
- 可空性用 `X | None` 表达；可变默认值改为 `None` 加函数内初始化，Pydantic 字段用 `Field(default_factory=...)`。
- 运行时校验只在边界做：Pydantic v2 的 `Field(ge=, le=, max_length=, pattern=)`，`extra="forbid"` 拒未知字段，跨字段规则用 `model_validator(mode="after")`，内部层次不重复校验。
- 金额用 `Decimal` 并显式 `quantize`，禁止 `float`；时间用带时区的 `datetime`，存储与传输统一 UTC 或固定偏移，不用裸 `datetime.now()`。
- 序列化用 `model_dump(mode="json")`；`Decimal` 与 `datetime` 的输出形态在契约里固定，枚举用 `Literal` 或混入 `str` 的 `Enum`；不把 ORM 对象直接当响应体。

## 注释与文档

- 公开模块、函数、类与方法写 docstring（PEP 257，L2）；首行用祈使句摘要，空一行写细节；多行 docstring 的结束引号独占一行，单行 docstring 的引号与内容同行。
- Google、NumPy 与 Sphinx 三种风格都合法，全库择一并统一，文档生成工具通常只解析其中一种。
- docstring 的内容范围与类型标注冲突时的取舍见上文「命名与可见性」；公开面由包入口的 `__all__` 决定。
- 公共函数附最小示例（推荐），示例最好纳入测试或文档构建；`py.typed` 标记内联类型，供类型检查器读取。
- 注释解释为什么，不复述代码；块注释与代码同级缩进，行内注释与代码至少隔两个空格。
- 废弃项在 docstring 注明替代方案与计划移除的版本，警告方式与保留一个大版本的周期见上文「项目与模块」；弃用节奏归 [../../operations/index.md](../../operations/index.md)。
- 待办与临时标记带负责人或追踪号，并写清暂缓原因（惯例），无主标记按技术债清理。
- 注释、废弃与待办标记的通用写法归 [../comments-and-markers.md](../comments-and-markers.md)。

## 导入与文件组织

- 导入分三组：标准库 → 第三方 → 本项目，组间空一行，组内按字母序交给 Ruff 的 isort 规则（`I`）；导入放在模块 docstring 与 `__future__` 导入之后。
- 禁止 `from x import *`，`__init__.py` 的 re-export 也逐个列名；通配符导入让依赖不可追溯，并会覆盖同名符号。
- 优先绝对导入，相对导入只用于同包内部且层级简单；一行一个导入，`from x import a, b` 形式允许。
- 循环依赖靠下沉共享类型解耦，典型做法是把公共类型与协议移到独立模块；不用函数内导入掩盖环，必须延迟导入时写明原因。
- 跨包依赖方向用 import-linter 校验（可选），包边界与源码根归 [../../structure/stack-python.md](../../structure/stack-python.md)。
- 一个模块聚焦一个职责，相关小类可同文件（惯例）；Python 不要求一文件一类型，按职责拆模块即可，文件碎片化同样是坏味道。
- 生成代码放独立目录（如 `generated/`），文件头加 `# @generated`，排除格式检查与评审，只经生成器更新。
- 测试文件的位置与命名见上文「格式与排版」；导入与文件布局的通用规则归 [../modules-and-files.md](../modules-and-files.md)。

## 错误与异常

- 业务异常继承统一基类，携带 `code`、`http_status`、`retryable`；领域错误只在领域层抛，基础设施异常在边界翻译成上层类型。
- 原因链用 `raise ... from e`，日志用 `logger.exception(...)`；禁止裸 `except:`，它会把 `KeyboardInterrupt` 与 `SystemExit` 一并吞掉。
- `CancelledError` 自 3.8 起继承 `BaseException`，捕获后必须重抛或完成清理，不能当作普通失败返回默认值。
- `assert` 只用于内部不变量，`python -O` 会移除断言；外部输入用显式校验与异常，不靠断言兜底。
- 库代码不 `sys.exit()`、不 `print()`；命令入口返回退出码，由 `raise SystemExit(main())` 收口。
- 并发多失败用 `ExceptionGroup` 与 `except*`（3.11 及以上）；`TaskGroup` 抛出的也是 `ExceptionGroup`，需展开后按类型处理。
- 只在边界把异常转为响应或重试决策，业务代码不构造 HTTP 响应；调用方可见语义归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)。

## 并发、异步与资源

| 陷阱 | 后果 | 做法 |
|---|---|---|
| `async def` 内调用同步库 | 阻塞事件循环，同进程协程全部停摆 | 改异步客户端，或 `await asyncio.to_thread(...)` |
| CPU 密集任务放协程 | 串行化，延迟抖动 | `ProcessPoolExecutor` 或独立 worker |
| 忘记 `await` | 协程未执行，失败静默 | 类型检查与 lint 规则兜底 |
| 创建任务不保存引用 | 任务可能被回收 | 用 `TaskGroup`，或保存引用并在退出前等待 |
| 无超时 | 协程悬挂，连接与内存不释放 | `asyncio.timeout(...)` 加客户端 timeout |
| 吞掉取消 | 上层无法终止任务 | 重抛 `CancelledError`，`finally` 只做清理 |
| 协程里用阻塞锁或 `time.sleep` | 阻塞事件循环 | `asyncio.Lock`、`asyncio.sleep` |

- `TaskGroup`（3.11 及以上）在任一子任务失败时取消其余并抛 `ExceptionGroup`；`asyncio.gather(return_exceptions=True)` 会吞掉失败，不用于需要失败传播的场景。
- CPython 的 free-threading（PEP 703）仍是可选构建，不假设生产解释器默认无 GIL；需要真并行时用多进程，不靠线程数堆叠。
- 同步 `def` 的 FastAPI 路由由线程池执行，容量有限（Starlette 默认 40，按锁定版本复核），阻塞调用占满后新请求排队；I/O 尽量走异步路由。
- 资源用 `with` 或 `async with`；连接池与 `httpx.AsyncClient` 的生命周期对齐应用 lifespan，不用模块级懒创建单例。
- 借入资源（调用方传入的文件、会话、流）是否关闭由接口契约决定，不替调用方关闭；动态打开的资源用 `contextlib.AsyncExitStack` 管理。

## 依赖与配置

- 元数据与依赖只写在 `pyproject.toml` 的 `[project]`（PEP 621），可选依赖分组放 `[project.optional-dependencies]`；不散落 `setup.py` 与手写 `requirements.txt`，后者只作导出物。
- 锁文件为 `uv.lock`；直接依赖写兼容区间（如 `>=1.4,<2`）。
- 私服索引写在 `[[tool.uv.index]]` 或 `PIP_INDEX_URL`；版本策略、锁定、私服与审计归 [../../operations/dependencies-and-supply-chain.md](../../operations/dependencies-and-supply-chain.md)。
- 配置用 `pydantic-settings` 从环境变量与前缀读取，启动时校验并 fail-fast；settings 模块不在导入期做 IO、连库或访问远端。
- Django 的 settings 按环境拆 `config/settings/{base,dev,prod}.py`，`DJANGO_SETTINGS_MODULE` 指向实际模块；`SECRET_KEY`、`DEBUG`、`ALLOWED_HOSTS` 从环境读取，生产禁用 `DEBUG`。
- 测试替身用依赖覆盖（FastAPI 的 `app.dependency_overrides`、pytest fixture）而非改环境变量；库代码不读环境变量，配置由入口注入。

## 日志

- `logging.getLogger(__name__)`，库代码不加 handler；入口用 `dictConfig` 或 structlog 配置一次，避免重复 handler 与重复输出。
- 结构化字段用 `extra=` 传入，不把键值拼进 message；字段口径、级别与记录点归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)。
- 用 `%s` 惰性格式化，不用 f-string 预拼；异常用 `logger.exception` 输出堆栈。
- 异步任务用 `contextvars` 传递上下文，不用全局变量。

## 测试

- pytest 用 `testpaths` 与 `python_files` 控制收集范围；测试位置与导入模式归 [../../structure/stack-python.md](../../structure/stack-python.md)。
- `conftest.py` 共享 fixture，`scope` 明确，`session` 只用于昂贵资源；工厂 fixture 优于模块级全局数据。
- 参数化覆盖边界与非法输入，负例与正例同等重要；断言校验状态码、错误码与字段路径，不比较整段文案。
- 异步用例用 `pytest-asyncio` 的 `asyncio_mode=auto`，每个用例独立事件循环，不跨用例共享 loop 与连接。
- HTTP 用 `httpx.AsyncClient` 配 `ASGITransport` 或 `TestClient`，Django 用 `Client`；外部依赖用 fake 或容器，不连真实第三方。
- 时间用注入的 clock 或 `freezegun`，随机数固定种子；用例不依赖执行顺序与真实网络。
- 集成测试用 Testcontainers；覆盖率口径、flaky 治理与 CI 门禁归 [../../testing/index.md](../../testing/index.md)。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| `async def` 路由里调用同步 ORM 或 HTTP | 事件循环被阻塞，所有请求排队 | 改异步驱动，或 `run_in_threadpool` 与 `to_thread` |
| 同步 `def` 路由被当成并发无限 | 线程池容量有限，阻塞调用占满后排队 | 控制阻塞时长，I/O 改异步，CPU 任务交进程池 |
| Pydantic v1 与 v2 接口混用 | `Config`、`validator` 与 `model_config`、`model_validator` 不兼容 | 统一 v2 并锁版本，`pydantic.v1` 只作迁移过渡 |
| 缺 `response_model` 或直接返回 ORM 对象 | 字段过度暴露，序列化到运行期才失败 | 显式响应模型，`from_attributes` 读取 |
| Django async view 直接调同步 ORM | 抛 `SynchronousOnlyOperation` | `sync_to_async` 包裹，注意连接与事务边界 |
| settings 在导入期读环境或连库 | 多环境与测试互相污染 | 延迟到启动，按环境拆 settings 模块 |
| 类属性或可变默认参数共享状态 | 跨请求污染 | `Field(default_factory=...)`，依赖保持无状态 |
| `Depends` 默认缓存 | 同一请求内多次依赖复用同一实例 | 明确 `use_cache=False`，或拆开依赖 |

## 项目化示例

场景（示意）：`order_service.py` 的 `async def create_order` 直接调用同步驱动 `psycopg` 写库，等待 IO 时事件循环停摆。

修正形状：
- 改为同步 `def create_order`，交给 Starlette 线程池执行，或换 `asyncpg` 并 `await` 驱动方法，路由内不做阻塞调用。
- 取消路径重抛 `CancelledError`，`finally` 只做连接归位，不返回默认值。
- 测试用 `httpx.AsyncClient` 配 `ASGITransport`，注入 fake 连接与 clock，断言取消后无残留写入。

可观察结果（示意）：并发请求的 `latency_ms` 不再被单个慢查询整体拉高；取消的请求不产生半条订单；用例不依赖真实网络与系统时间。分层与错误语义见 [../../backend/index.md](../../backend/index.md)，测试分层见 [../../testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 无类型注解 | 重构即事故，错误推迟到运行期 | mypy 或 pyright strict |
| `dict` 当领域对象 | 字段拼写错误到运行期暴露 | dataclass 或 Pydantic 模型 |
| `except Exception: pass` | 静默失败 | 记录并重抛或转业务异常 |
| 同步库进 async 路由 | 事件循环阻塞 | 异步客户端或 `to_thread` |
| `float` 存金额 | 精度丢失 | `Decimal` 加显式舍入 |
| 测试打真实第三方 | 不稳定、慢 | fake 与契约测试 |
| 全局可变单例 | 并发污染 | 依赖注入 |
| 反斜杠续行或手写对齐 | formatter 反复改写，diff 里全是空格噪音 | 括号内隐式续行，交给 formatter |
| 用函数内导入掩盖循环依赖 | 依赖方向不可见，初始化顺序与单例状态出错 | 下沉公共类型到独立模块，必须延迟导入时写原因 |

## 核对清单

- [ ] 依赖只经 `pyproject.toml` 的 `[project]` 声明，锁文件为 `uv.lock`
- [ ] mypy 或 pyright strict 通过，无裸 `Any`
- [ ] 业务异常有基类与错误码，`raise ... from` 保留原因
- [ ] 无裸 `except`、无 `print`，库代码无 `sys.exit`
- [ ] FastAPI 有 `response_model`，请求模型 `extra="forbid"`
- [ ] async 路由无阻塞调用，超时与取消显式
- [ ] 金额用 `Decimal`，时间带时区
- [ ] 单测不连网，外部依赖用 fake，集成测试用容器化依赖
- [ ] 配置启动即校验，密钥不落仓库
- [ ] 行宽与 `[tool.ruff] line-length` 一致，docstring 与块注释不超 72 列，只启用一个格式化器
- [ ] 导入按标准库、第三方、本项目分组，无 `from x import *`，循环依赖已下沉处理
- [ ] 公开模块与函数有 docstring，废弃项写明替代方案，待办标记带负责人

## 边界与指针

- 源码根、FastAPI 与 Django 目录、pytest 位置归 [../../structure/stack-python.md](../../structure/stack-python.md)；本册只写导入分组、可见性与包边界。
- 错误分类、日志字段、追踪与指标归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)；事务、幂等与 API 契约归 [../../backend/index.md](../../backend/index.md)。
- 测试分层、覆盖率与 flaky 归 [../../testing/index.md](../../testing/index.md)；依赖治理、私服、审计与发布归 [../../operations/index.md](../../operations/index.md)。
- 通用命名、注释与工具基线归 [../index.md](../index.md)；语言对照与选读顺序见 [index.md](index.md)。
- 格式与排版口径、工具冲突与例外归 [../formatting-and-layout.md](../formatting-and-layout.md)；命名与可见性的通用判断归 [../naming-and-visibility.md](../naming-and-visibility.md)；类型、空值与函数设计归 [../types-and-design.md](../types-and-design.md)。
- 注释、废弃与待办标记归 [../comments-and-markers.md](../comments-and-markers.md)；导入与文件组织归 [../modules-and-files.md](../modules-and-files.md)。

## 落地参考（核验日期 2026-12-06）

- Python 3.11 语言参考：`with` 与 `async with`、异常处理与 `except*`。https://docs.python.org/3.11/reference/compound_stmts.html
- Python 3.11 `asyncio`：`TaskGroup`、`timeout` 与任务取消语义。https://docs.python.org/3.11/library/asyncio-task.html
- PEP 8 命名与行宽约定。https://peps.python.org/pep-0008/
- PEP 257 docstring 约定：摘要句、空行与结束引号位置。https://peps.python.org/pep-0257/
- Black 默认行宽 88，Ruff format 与其保持一致；PEP 8 允许团队把行宽协商放宽至 99，100 属团队约定（非标准）。https://black.readthedocs.io/en/stable/the_black_code_style/current_style.html
- 工具取舍：参考对比稿对新项目建议 Black 加 Ruff，本册按既有写法取 Ruff format 为唯一格式化器、Black 只用于存量，两者不同时启用，格式化与 lint 只保留一个口径。
- PEP 621 `pyproject.toml` 元数据；PEP 561 类型标记；PEP 703 free-threading 可选构建。https://peps.python.org/pep-0621/ · https://peps.python.org/pep-0561/ · https://peps.python.org/pep-0703/
- Ruff 配置页：默认 `line-length` 与规则集选择。https://docs.astral.sh/ruff/configuration/
- Pydantic v2 模型配置、字段约束与校验器。https://docs.pydantic.dev/latest/concepts/models/
- FastAPI 依赖、异常处理器与 `response_model`。https://fastapi.tiangolo.com/tutorial/response-model/
- pytest 集成实践：外置布局、发现规则与 import mode。https://docs.pytest.org/en/stable/explanation/goodpractices.html
- 版本变化：3.11 引入 `TaskGroup`、`asyncio.timeout` 与 `except*`；3.13 起 free-threading 仍为可选构建，生成前按锁定解释器复核。
