# 响应结构与错误语义

读入时机：定成功响应形态、集合返回、错误体成员、状态码口径、错误码表与 5xx 信息边界时。

## 适用范围

覆盖单资源与集合的成功形态、202 与 204 的边界、problem+json 错误体、状态码矩阵与易混状态的固定口径、错误码设计与登记表、5xx 的信息边界。弃用、版本与兼容判定归 [api-auth-and-versioning.md](api-auth-and-versioning.md)；分页字段、过滤排序与批量部分成功归 [api-collections-and-batch.md](api-collections-and-batch.md)；幂等重放、条件请求、限流机制与 `Retry-After` 归 [api-idempotency-and-concurrency.md](api-idempotency-and-concurrency.md)；错误日志字段、级别与追踪归 [errors-and-observability.md](errors-and-observability.md)；错误文案与翻译键归 [../frontend/i18n-keys-and-resources.md](../frontend/i18n-keys-and-resources.md)；前端错误展示与重试交互归 [../frontend/state-and-data.md](../frontend/state-and-data.md)；接口文档中的错误说明归 [../docs/index.md](../docs/index.md)；请求侧字段与校验错误如何产生归 [api-request-and-validation.md](api-request-and-validation.md)。

## 规范

### 1. 成功响应形态

| 场景 | 状态码 | 响应体 | 关键头 |
|---|---|---|---|
| 读取单资源 | 200 | 资源对象 | `ETag` |
| 更新并回读 | 200 | 更新后的资源 | `ETag` |
| 创建完成 | 201 | 创建后的资源 | `Location`、`ETag` |
| 异步受理 | 202 | 任务对象 | `Location` |
| 成功但无响应体 | 204 | 空 | `ETag`（更新时） |
| 集合查询 | 200 | `items` 加分页字段 | — |

- 单资源直接返回对象；集合返回 `items` 与分页字段，数组字段名全 API 统一（`items` 或 `data` 择一），不混用 `list`、`records`、`rows`。
- 默认不加信封。`{code, message, data}` 与 HTTP 状态码形成双轨，网关、监控、重试策略与 SDK 生成都会退化；只有全项目既有约定且无法改动时保留。
- 保留信封须同时满足：成功一律 2xx、错误仍返回标准问题体、文档首屏写清映射规则、新增接口不扩散该写法。缺一条即视为技术债。
- 204 不返回响应体，也不带 `Content-Type`；客户端需要新状态时用 200 回读，避免再发一次查询。
- 查询结果为空返回 200 与空数组，不用 404；只有单资源不存在才用 404。
- 响应 DTO 是字段白名单，不直接序列化实体，避免暴露内部列、懒加载代理与敏感字段（跨层形状归 [principles-and-layers.md](principles-and-layers.md)）。

### 2. 错误响应：problem+json

推荐把 `application/problem+json` 作为默认错误体（RFC 9457，核验日期 2026-12-06）；项目已有统一错误体时保留，并说明与下表成员的映射。采用问题体时，在标准成员上扩展四个项目成员（`retryable` 可选）：

| 成员 | 来源 | 规则 |
|---|---|---|
| `type` | RFC 9457 | 稳定 URI，指向错误类型文档；无文档时用 `about:blank`，不编造不可达地址 |
| `title` | RFC 9457 | 简短、稳定、不随实例变化，可本地化；客户端不得依赖其分支 |
| `status` | RFC 9457 | 必须与 HTTP 状态码一致，不出现 200 包错误 |
| `detail` | RFC 9457 | 本次实例的说明，不含堆栈、SQL、内部主机名 |
| `instance` | RFC 9457 | 本次请求标识，可用请求路径或 trace |
| `code` | 项目扩展 | 机器可读业务码，客户端分支的唯一依据，与文案解耦 |
| `trace_id` | 项目扩展 | 每次错误都返回，5xx 必含，与日志、追踪同值 |
| `errors[]` | 项目扩展 | 字段级错误：`pointer`、`code`、`detail`，`rejected` 可选且敏感值不回显 |
| `retryable` | 项目扩展（可选） | 是否可原样重试，与错误码登记表一致 |

- 客户端必须忽略不认识的扩展成员；服务端新增扩展成员属兼容变更，不升主版本（AIP-180，核验日期 2026-12-06）。
- `errors[]` 的 `pointer` 用 JSON Pointer（RFC 6901），一次返回全部可独立判定的字段错误；产生规则见 [api-request-and-validation.md](api-request-and-validation.md)。
- 错误响应同样过内容协商，不用 HTML 错误页；框架默认错误页（Spring Whitelabel、Django 调试页、Express 默认栈）必须替换。
- 同一错误在 4xx 与 5xx 之间不得来回跳：可预期的业务失败不返回 5xx，未预期异常不返回 4xx。

### 3. 状态码矩阵

| 码 | 语义 | 何时用 | 何时不用 |
|---|---|---|---|
| 200 | OK | 查询、替换、动作完成并返回内容 | 创建用 201，异步用 202 |
| 201 | Created | 同步创建完成 | 异步创建，用 202 |
| 202 | Accepted | 已受理、稍后处理 | 已经同步完成 |
| 204 | No Content | 成功且无响应体：删除、无回读更新 | 需要返回资源或任务时 |
| 206 | Partial Content | 范围请求 | 分页不是 206 |
| 304 | Not Modified | 条件请求命中 | 没有 `ETag` 或 `Last-Modified` 时 |
| 400 | Bad Request | 无法解析、结构不合法、参数形态错误 | 业务规则不满足，用 409 或 422 |
| 401 | Unauthorized | 未认证、凭证无效或过期，带 `WWW-Authenticate` | 已认证但无权，用 403 |
| 403 | Forbidden | 已认证但无权，或无权知晓资源是否存在 | 未认证，用 401 |
| 404 | Not Found | 资源不存在且调用方有权知晓 | 集合为空，用 200 加空数组 |
| 405 | Method Not Allowed | 方法不支持，带 `Allow` | 路径不存在，用 404 |
| 406 | Not Acceptable | `Accept` 无法满足 | 请求体格式错，用 415 |
| 409 | Conflict | 状态冲突、唯一冲突、无条件版本冲突 | 语法错误，用 400 |
| 410 | Gone | 资源曾存在且永久删除 | 临时下线，用 503 |
| 412 | Precondition Failed | `If-Match` 等条件不满足 | 无条件的版本冲突，用 409 |
| 413 | Content Too Large | 请求体超限 | 单个字段过长，用 422 |
| 415 | Unsupported Media Type | `Content-Type` 不支持 | `Accept` 不满足，用 406 |
| 422 | Unprocessable Content | 语法正确但语义或校验失败 | 语法错误，用 400 |
| 429 | Too Many Requests | 调用方限流或配额用尽，带 `Retry-After` | 服务整体过载，用 503 |
| 500 | Internal Server Error | 未预期异常 | 可预期的业务失败 |
| 502 | Bad Gateway | 上游返回非法响应 | 上游超时，用 504 |
| 503 | Service Unavailable | 过载、维护或依赖不可用，带 `Retry-After` | 永久下线，用 410 |
| 504 | Gateway Timeout | 上游超时 | 上游拒绝连接，用 502 或 503 |

### 4. 易混状态码的固定口径

| 对比 | 判定规则 |
|---|---|
| 400 与 422 | 400 是请求本身不合法（坏 JSON、类型错、缺少必填字段）；422 是结构合法但字段校验或语义不成立（日期倒挂、取值组合非法）。同一 API 固定一种口径并写进契约 |
| 401 与 403 | 401 是身份不清楚（缺凭证、凭证无效），403 是身份清楚但不能做；401 必须带 `WWW-Authenticate` |
| 403 与 404 | 先判权限再判存在：无权访问的资源返回 403，即使对象不存在（AIP-193，核验日期 2026-12-06）；资源允许公开查询但确实不存在时返回 404。同一资源类型口径统一 |
| 409 与 412 | 412 只用于条件请求失败（`If-Match`、`If-Unmodified-Since` 不满足）；无条件的版本冲突或唯一冲突用 409 |
| 409 与 422 | 409 与资源状态冲突（已支付再支付、版本过期）；422 是输入本身不合业务规则，与资源状态无关 |
| 429 与 503 | 429 是调用方超限，降低频率或等待可解；503 是整体不可用，所有调用方受影响 |

这六组口径必须写入契约与接口文档；跨团队各自解释 400 与 422，会让客户端无法判断是「改请求」还是「改业务状态」。

### 5. 错误码设计

- 稳定：发布后含义不变，文案可改、码不可改。
- 唯一：一码对应一种可判定的原因，不同原因不复用同一码。
- 不复用：废弃的码标记 `deprecated` 并永久保留，不回收给新含义。
- 可分类：前缀体现域与类别（`ORDER_`、`PAYMENT_`、`AUTH_`），便于客户端兜底与告警聚合。
- 与 HTTP 解耦但不矛盾：一个码原则上对应固定状态码；必须一对多时在登记表写明。
- 不暴露实现：`DB_UNIQUE_VIOLATION`、`NULL_POINTER`、`SQL_ERROR` 一类实现细节不得作为对外码。
- 五位数字码（如 `10001`）是部分组织的惯例，没有标准依据；采用时必须配映射表，且不降低可检索性。

错误码登记表至少包含：

| 列 | 内容 | 用途 |
|---|---|---|
| `code` | 字符串常量，大写下划线 | 客户端分支 |
| 状态码 | 对应的 HTTP 状态 | 网关与监控聚合 |
| 含义与触发条件 | 何时出现、由哪条规则判定 | 排障与接口文档 |
| `retryable` | 是否可原样重试 | 客户端退避 |
| 负责团队与引入版本 | 归属与演进记录 | 变更评审 |

大写下划线字符串是惯例，不是标准；登记表与稳定、唯一、分类的要求才是必须项。

### 6. 5xx 与信息边界

- 5xx 只返回通用错误码（如 `INTERNAL_ERROR`）与 `trace_id`；响应体不含堆栈、异常类名、SQL 语句、表名与列名、内部主机、IP、端口、依赖服务名。
- 框架的调试模式与详细错误页在生产环境必须关闭，改为统一错误处理器。
- 5xx 记 ERROR 日志并计入服务端错误指标；4xx 不计入服务端错误率，可单列客户端错误率观察。
- 可预期的下游故障返回 503 与 `Retry-After`，不用 500；业务校验失败不得包装成 500，也不得把 500 包装成 200。
- `trace_id` 在入口生成并透传，错误体、日志、响应头三处一致，便于按一个标识串起整条链路。

### 7. 弃用与版本

删除字段、改类型、改语义、改默认值、删除枚举值都属破坏性变更（AIP-180，核验日期 2026-12-06）；`Deprecation` 与 `Sunset`（RFC 8594，核验日期 2026-12-06）的并行期与下线流程归 [api-auth-and-versioning.md](api-auth-and-versioning.md)。本册只保留两条边界：错误码废弃后永久保留，不随接口下线回收；版本切换不得让同一 `code` 在旧版与新版表示不同含义。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 成功形态 | 单资源裸对象、集合 `items` 加分页字段（推荐） | 有对外接口 | 响应样例、契约 schema | 「集合字段名全 API 统一，空集合返回 200」 |
| 信封 | 默认不用；既有约定保留时须有映射规则（推荐） | 存量系统 | 响应样例、历史约定 | 「新增接口不加信封」 |
| 错误体 | 默认 `application/problem+json`，含 `code` 与 `trace_id`（推荐）；既有统一错误体时保留并说明映射 | 所有对外接口 | 错误处理器、契约 | 「错误默认问题体，客户端按 `code` 分支」 |
| 状态一致性 | `status` 与 HTTP 状态码一致（必须） | 所有接口 | 错误处理器、网关日志 | 「不出现 200 包错误」 |
| 易混口径 | 六组易混口径固定并写进契约（必须） | 对外开放 | 契约、测试用例 | 「口径写进契约，按资源类型统一」 |
| 错误码 | 稳定、唯一、可分类、不复用（必须） | 有对外错误 | 错误码表、代码常量 | 「错误码进登记表，废弃码不回收」 |
| 5xx 信息 | 通用码加 `trace_id`，无内部细节（必须） | 生产环境 | 错误处理器、日志样例 | 「5xx 只回通用码，细节进日志」 |
| 429 与 503 的响应 | 统一问题体，带 `Retry-After`（推荐） | 有限流或依赖故障 | 限流配置、响应样例 | 「429 与 503 用同一错误体，给出等待时间」 |
| 弃用 | 走版本分册的并行期与下线流程（推荐） | 有版本演进 | 发布记录、契约 | 「弃用按版本分册，不临时下线」 |

## 项目化示例

对外订单 API：单资源返回裸对象，集合返回 `items` 与 `next_page_token`；错误统一 problem+json，`code` 用 `ORDER_` 前缀，`trace_id` 每次返回；创建返回 201 加 `Location`；无读回的删除返回 204，空集合返回 200 与空数组；已取消订单再支付返回 409 与 `ORDER_STATE_INVALID`；无权查看他人订单返回 403 而非 404；未预期异常统一 500 加 `INTERNAL_ERROR`，堆栈只进日志。规则量 6–8 条：成功形态、错误体、状态口径、错误码登记、5xx 边界、弃用指针。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `HTTP 200` 加 `{"code": 500}` | 网关、监控与重试策略全部失效 | 错误用 4xx 或 5xx |
| 错误体只给一句话 | 客户端解析文案，改文案即破坏兼容 | `code` 加 `errors[]` |
| 用 404 表示无权 | 可通过状态差异枚举资源 | 先判权限，无权返回 403 |
| 400 与 422 混用 | 客户端无法判断修正方式 | 固定口径并写入契约 |
| 5xx 返回堆栈或 SQL | 泄露实现、表结构与路径 | 通用码加 `trace_id` |
| 错误码复用 | 老客户端把新原因当旧原因处理 | 废弃码永久保留 |
| 把业务校验失败包成 500 | 监控噪声、客户端重试风暴 | 422 或 409 |
| 错误体带内部表名 | 信息泄露 | 去掉，细节只进日志 |
| 集合为空返回 404 | 客户端误判资源缺失 | 200 加空数组 |
| 错误码没有登记表 | 改动无人核对，含义漂移 | 建表并随契约评审 |

## 核对清单

- [ ] 成功形态统一；集合字段名统一；空集合返回 200 与空数组
- [ ] 错误体默认 `application/problem+json`，或既有统一错误体附映射说明；`status` 与 HTTP 状态码一致
- [ ] 每次错误都有 `code` 与 `trace_id`
- [ ] `errors[]` 用 JSON Pointer，敏感值不回显
- [ ] 400/422、401/403、403/404、409/412、429/503 口径固定并写入契约
- [ ] 错误码有登记表，稳定、唯一、可分类、不复用，与文案解耦
- [ ] 5xx 无堆栈、SQL、内部地址；下游故障用 503 加 `Retry-After`
- [ ] 信封只在既有约定下保留，新增接口不扩散
- [ ] 弃用与版本流程指向版本分册

## 边界与指针

- 错误文案、翻译键与本地化归 [../frontend/i18n-keys-and-resources.md](../frontend/i18n-keys-and-resources.md)；本册只定成员与语义。
- 错误日志字段、级别、trace 传播、指标与告警归 [errors-and-observability.md](errors-and-observability.md)。
- 前端错误展示、重试交互与表单回填归 [../frontend/index.md](../frontend/index.md)。
- 接口文档中的错误码表、示例与读者结构归 [../docs/index.md](../docs/index.md)。
- 分页字段、过滤排序与批量部分成功归 [api-collections-and-batch.md](api-collections-and-batch.md)。
- 幂等重放、条件请求、限流与 `Retry-After` 机制归 [api-idempotency-and-concurrency.md](api-idempotency-and-concurrency.md)。
- 认证挑战、授权模型、版本与弃用流程归 [api-auth-and-versioning.md](api-auth-and-versioning.md)。
- 请求侧字段、校验与错误指针的产生归 [api-request-and-validation.md](api-request-and-validation.md)。

## 落地参考（核验日期 2026-12-06）

- RFC 9457：problem+json 的成员定义、扩展成员兼容，`status` 仅作参考、以 HTTP 状态码为准；`application/problem+json` 作为错误媒体类型。
- AIP-158：集合从首版起分页与分页字段的语义，形状归 [api-collections-and-batch.md](api-collections-and-batch.md)。
- RFC 9110：状态码语义、202 与 204、条件请求与 412、401 的 `WWW-Authenticate`、`Retry-After`；429 由 RFC 6585 定义，不在 RFC 9110 正文。
- AIP-193：错误结构与「先判权限再判存在」；AIP-180：字段增删、类型与默认值变更的兼容判定。
- RFC 8594：`Sunset` 弃用通告；具体并行期与下线流程归 [api-auth-and-versioning.md](api-auth-and-versioning.md)；认证与令牌错误的安全要求依据 RFC 9700，同样归该分册。
- 五位数字码、信封式 `{code, message, data}`、`items` 字段名与大写下划线码均属惯例，不称标准；生成规则时按项目证据定档。
