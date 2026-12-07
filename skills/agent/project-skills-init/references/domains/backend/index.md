# 后端规范（模块入口）

读入时机：命中服务端入口、接口契约、事务、幂等、授权、事件、错误语义、后端安全或迁移兼容时。

本模块是后端规范全集，不是项目规则。先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条；目录形式的模块先读本页，再读命中分册。

## 先选分册（基础三册 = `principles-and-layers`、`api-response-and-errors`、`errors-and-observability`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有后端服务 | 基础三册 | `security`、`checklists-and-redlines` | 微服务、事件、迁移 |
| 对外 HTTP API | 基础三册 + `api-resource-and-methods`、`api-request-and-validation`、`api-collections-and-batch`、`api-idempotency-and-concurrency`、`api-auth-and-versioning` | `security` | 事件、微服务 |
| 有写业务与事务 | 基础三册 + `domain-model-and-transactions` | `schema-change-and-compatibility` | — |
| 消费者、定时任务、消息处理 | 基础三册 + `events-and-async` | `distributed-services` | 可跳过交互式 API 分册，保留错误与可观测基础册 |
| 多模块、多服务、模块化单体 | 基础三册 + `service-boundaries-and-data` + `distributed-services` | `events-and-async` | — |
| 事件驱动或异步为主 | 基础三册 + `events-and-async` + `distributed-services` | `service-boundaries-and-data` | 可跳过交互式 API 分册，保留错误与可观测基础册 |
| 存量库、迁移中或要改数据模型 | 基础三册 + `schema-change-and-compatibility` + `domain-model-and-transactions` | `checklists-and-redlines` | — |
| 强合规、多租户、对外开放平台 | 基础三册 + `api-auth-and-versioning` + `security` | `checklists-and-redlines` | — |
| 内部工具、原型、单人项目 | 基础三册 | `api-request-and-validation` | 微服务、事件、强安全 |
| 只有接口草案、尚无实现 | `principles-and-layers` + `api-resource-and-methods`、`api-response-and-errors` | `api-request-and-validation`、`api-idempotency-and-concurrency` | 实现细节 |
| 要做设计评审、接口评审或上线检查 | 基础三册 + `checklists-and-redlines` + `backend-verification` | `security` | — |

## 管什么、不管什么

管：请求入口与契约、资源与协议建模、集合、分页、批量与导出、分层职责与调用矩阵、三层校验、数据形状与转换、领域模型与聚合、事务边界与并发控制、幂等与限流、认证授权与版本演进、服务边界运行时、数据所有权、分布式一致性与可靠性、服务契约与超时、重试、熔断、扇出、事件与异步、错误分类与转换、日志字段与追踪、请求路径安全、请求路径之外的安全（上传、SSRF、数据保护、审计、ASVS）、迁移的应用侧兼容、后端验证矩阵与检查清单。

不管：目录与架构风格、依赖方向、模块公开面的物理布局归 `../structure/index.md`；配置取值、密钥、构建、环境、发布与回滚、迁移执行、日志平台、告警与 SLO 归 `../operations/index.md`；测试分层、命名、flaky 与 CI 策略归 `../testing/index.md`；依赖治理与覆盖率口径的方法分归 `../operations/index.md` 与 `../testing/index.md`，后端只写必须验证或必须遵守的切片；评审流程、分级与合并归 `../review/index.md`；读者文档与同步归 `../docs/index.md`；组件与页面展示归 `../frontend/index.md`；文案与翻译键归 `../frontend/i18n-keys-and-resources.md`；需求范围归 `../scope/index.md`；函数与类型写法、语言工具链归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`；提交、分支、tag 与仓库操作归 `../git/index.md`。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 入口与路由 | 协议、路径、方法、中间件顺序 | 路由表、控制器、网关配置 |
| 契约 | 契约源、版本、字段与默认值 | `openapi.*`、`*.proto`、schema、契约测试 |
| 失败语义 | 状态码、错误结构、错误码、trace_id | 错误处理器、错误码表、响应样例 |
| 事务 | 边界、传播、回滚条件、自调用 | 事务注解、Unit of Work、调用链 |
| 幂等与并发 | 幂等键、唯一约束、版本字段、锁 | 幂等表、迁移、条件更新、锁实现 |
| 授权 | 认证方式、主体、对象级检查、租户 | 中间件、策略、查询条件、测试 |
| 异步 | 事件结构、投递语义、消费者、重试 | 消息定义、消费者、死信、Outbox |
| 可观测 | 日志字段、级别、trace 传播、指标 | 日志配置、中间件、仪表盘 |
| 迁移 | 迁移序列、兼容窗口、回填 | 迁移目录、发布记录、旧数据 |
| 验证 | 测试入口、契约测试、隔离依赖 | 脚本、CI 步骤、fixtures |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 4 轮推进，每轮 1–3 个；答复写进选型表与决策记录。
1. 写画像：服务形态、接口协议、契约来源、数据所有权、一致性、合规等级、部署单元、存量状态、用户需求。
2. 按上表选分册；简单服务 2–3 个，对外 API 或多服务通常 6–9 个，分批读取。
3. 对选中条目找项目证据；有 E1/E2 才在项目 Skill 写 `[强制]`，模块档位用必须、推荐、可选；框架强约束按 E2 工具事实；经验阈值标「经验值（非标准）」。
4. 压缩成 5–12 条；同一决定只落一个模块；相邻模块用指针，不复制结论。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [principles-and-layers.md](principles-and-layers.md) | 定分层职责、调用矩阵、校验分工、数据形状时 |
| [domain-model-and-transactions.md](domain-model-and-transactions.md) | 写业务逻辑、划事务边界、处理并发与一致性时 |
| [api-resource-and-methods.md](api-resource-and-methods.md) | 设计资源、URL、方法、协议与动作时 |
| [api-request-and-validation.md](api-request-and-validation.md) | 定参数、校验、默认值、大小限制时 |
| [api-response-and-errors.md](api-response-and-errors.md) | 定成功/错误结构、状态码、错误码时 |
| [api-collections-and-batch.md](api-collections-and-batch.md) | 设计分页、过滤、排序、批量时 |
| [api-idempotency-and-concurrency.md](api-idempotency-and-concurrency.md) | 写接口幂等、重试、限流、防重放时 |
| [api-auth-and-versioning.md](api-auth-and-versioning.md) | 定认证、授权、对象级权限、版本与弃用时 |
| [service-boundaries-and-data.md](service-boundaries-and-data.md) | 划模块/服务边界、数据所有权、拆分时 |
| [distributed-services.md](distributed-services.md) | 多服务调用、超时重试熔断、跨服务一致性时 |
| [events-and-async.md](events-and-async.md) | 设计事件、消息、消费者、Outbox、死信时 |
| [errors-and-observability.md](errors-and-observability.md) | 定错误分类、日志字段、trace、指标时 |
| [security.md](security.md) | 处理注入、SSRF、上传、数据保护、审计时 |
| [schema-change-and-compatibility.md](schema-change-and-compatibility.md) | 改表、回填、双写、迁移期兼容时 |
| [backend-verification.md](backend-verification.md) | 定后端必须验证的行为与证据时 |
| [checklists-and-redlines.md](checklists-and-redlines.md) | 设计、接口、代码、上线检查时 |

## 建 Skill 判定

- 只有一两句「错误用 problem+json」「写接口带幂等键」：写进 AGENTS.md，不建 Skill。
- 有对外契约、跨服务调用、事务与幂等、迁移兼容、强合规，且误判代价高：建 Skill；把契约测试、重放测试与回滚检查写进完成条件。
- 只有技术选型、没有实现与契约：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把参考稿整册搬进项目 Skill | 入口膨胀，规则失真 | 按画像选 5–12 条 |
| 把配置、发布、测试方法抄进后端 | 与 operations/testing 双重维护 | 只写后端切片，其余用指针 |
| 把框架默认当项目决定 | 规则无法裁决 | 找配置或入口证据，否则标建议 |
| 把经验阈值当门槛 | 规则无依据 | 标经验值，默认建议 |
| 把官方示例当项目事实 | 规则与实现不符 | 只写项目实际路径、契约与例外 |
| 只为「看起来完整」增加分册 | 触发后难执行 | 按画像与证据选 |

## 来源与核验

整理自 Google AIP-136、AIP-158、AIP-180、AIP-193，RFC 9110、RFC 9457、RFC 8594、RFC 9700，OWASP API Security Top 10 2023 与 ASVS 5.0，Spring Framework 事务文档，Transactional Outbox 与 Saga 模式页，12-Factor，OpenTelemetry HTTP 语义约定与 W3C Trace Context，以及 2026-12-06 版后端开发规范调研稿。社区惯例（REST 复数命名、POST 返回 201、JSON Merge Patch、五位错误码、一服务一库、80% 覆盖率、三层等于三个部署单元）不称官方强制；RateLimit 头字段仍是草案，`Retry-After` 作为基线；经验阈值标「经验值（非标准）」；框架与工具版本以分册「落地参考」标注的核验日期为准，生成前复核当前文档。
