# 后端红线与评审清单

读入时机：做设计评审、接口评审、代码评审或上线检查时；判断某条后端问题是否属红线时；为项目 Skill 摘取检查项时。

## 适用范围

覆盖后端专属的评审条目与红线：哪些行为一旦出现即不可接受，以及四张清单（设计、接口、代码、上线）各自查什么、判定依据是什么、规则归哪个分册。评审流程、严重级定义、阻断执行、豁免与合并权限归 [../review/index.md](../review/index.md)；发布执行、环境、产品审批与回滚操作归 [../operations/index.md](../operations/index.md)；测试实现归 [../testing/index.md](../testing/index.md) 与 [backend-verification.md](backend-verification.md)。本册是索引，不是规则全集；清单确认分册，不替代分册。

## 规范

### 1. 清单的用法

- 判定依据永远回指分册条款，清单只负责不遗漏（必须）；两处结论冲突时以分册为准。
- 每条检查项必须带规则来源；无来源的检查项不得进入清单（必须）。
- 判定栏写可核对的事实：响应样例、用例名、配置项、命令输出；不写「符合规范」「已注意」（必须）。
- 只有红线统一为阻断，其余项的严重级、豁免与合并权限归 `../review/index.md`（必须）。
- 新增项同时指定维护者与复核点，重复项合并，不再使用的删（推荐）。

### 2. 后端红线

八条红线对应安全或不可逆后果，出现即阻断，不看改动大小，不给例外期限；阻断的执行、豁免与合并权限归 `../review/index.md`。密钥硬编码与「上线无回滚方案」同属红线，但归 `../operations/index.md`，本册不重复维护。

| 编号 | 红线 | 阻断理由 | 规则来源 |
|---|---|---|---|
| B1 | 捕获异常后既不处理也不记录，或以默认值静默返回 | 失败被伪装成成功，缺数与错账事后无法定位 | errors-and-observability.md：错误分类 |
| B2 | 外部输入未在服务端校验即进入业务或存储 | 注入、越权与脏数据的入口；客户端校验可绕过 | api-request-and-validation.md：三层校验与数据库兜底 |
| B3 | 写接口既无幂等键也无业务唯一约束 | 重试与双击直接产生重复写，事后无法判定哪条为真 | api-idempotency-and-concurrency.md：`Idempotency-Key` 设计 |
| B4 | 数据库事务内调用远程服务或发送消息 | 事务被远程延迟拖长，回滚后消息已发出且无法撤回 | domain-model-and-transactions.md：事务内不做四件事 |
| B5 | 跨模块或跨服务直接读写对方内部数据与数据库表 | 边界失效，任一方改表即成双写故障，无法独立演进 | service-boundaries-and-data.md：数据所有权三档 |
| B6 | 错误响应或日志出现堆栈、SQL、Token、完整证件号 | 泄漏内部结构与凭据，且发出去无法收回 | security.md：数据保护 |
| B7 | 请求无可贯穿各层的 `trace_id`，或响应不回传 | 故障无法串起入口、下游与异步段，定位退化为翻日志 | errors-and-observability.md：追踪 |
| B8 | 同一主版本内删字段、改类型、改默认值或改语义 | 旧客户端立即失败，且发布方无法感知 | api-auth-and-versioning.md：版本与弃用 |

### 3. 设计评审清单

覆盖边界与依赖、事务与并发、失败语义、可运维性、验证范围。

| 检查项 | 判定 | 规则来源 |
|---|---|---|
| 模块边界与数据属主 | 模块清单与表属主一一对应；无跨模块 JOIN 与共享表 | service-boundaries-and-data.md：数据所有权三档 |
| 依赖方向与运行时调用 | 领域层无 ORM、HTTP、MQ 依赖；架构测试通过 | principles-and-layers.md：调用矩阵 |
| 事务边界与超时 | 事务落在应用层，一用例一本地事务，超时已设 | domain-model-and-transactions.md：事务边界画在哪 |
| 并发写控制手段 | 版本字段、条件更新或唯一约束至少一种，冲突返回 409 或 412 | api-idempotency-and-concurrency.md：并发控制 |
| 幂等键作用域与存储 | 键由调用方生成，与业务写同事务，重复返回首次结果 | api-idempotency-and-concurrency.md：`Idempotency-Key` 设计 |
| 授权模型与检查点 | 端点、角色、资源归属矩阵存在，默认拒绝 | api-auth-and-versioning.md：授权 |
| 租户上下文来源 | 租户取自令牌，全部查询路径带租户条件 | api-auth-and-versioning.md：授权 |
| 失败语义与错误码 | 错误码登记表含 403 与 404、409 与 412 的固定口径 | api-response-and-errors.md：错误码设计、易混状态码的固定口径 |
| trace 贯通方案 | 入口生成、出站透传、消息头携带、响应回传四处一致 | errors-and-observability.md：追踪 |
| 迁移双版本兼容 | expand 与 contract 步骤、回填可续跑已写明 | schema-change-and-compatibility.md：应用侧 expand/contract |
| 验证范围与证据 | 按验证矩阵标注必做行与裁剪行，裁剪有理由 | backend-verification.md：验证矩阵 |

### 4. 接口评审清单

覆盖资源与方法、字段与校验、响应与错误、幂等与集合、安全与演进。

| 检查项 | 判定 | 规则来源 |
|---|---|---|
| 资源与方法语义 | GET 无副作用；创建返回 201 与 `Location` | api-resource-and-methods.md：方法语义与成功状态码 |
| 字段边界 | 每字段有类型、必填、范围与默认值，枚举标注可扩展 | api-request-and-validation.md：类型与格式、必填、默认值与三态 |
| 值语义 | 时间带时区，金额非浮点，对外标识按不透明字符串处理 | api-request-and-validation.md：类型与格式 |
| 校验失败可定位 | 返回字段路径与稳定错误码，批量错误逐条列出 | api-request-and-validation.md：校验错误定位 |
| 结构统一 | 集合字段名固定；错误体含 `code`、`trace_id` 与状态 | api-response-and-errors.md：错误响应：problem+json |
| 写入可重试 | 有幂等键或业务唯一约束，重复请求的行为写明 | api-idempotency-and-concurrency.md：`Idempotency-Key` 设计 |
| 集合首版分页 | 页大小有上限，结束信号唯一 | api-collections-and-batch.md：首版即分页 |
| 权限默认拒绝 | 每个端点声明所需权限，越权返回口径统一 | api-auth-and-versioning.md：授权 |
| 版本与兼容 | 载体唯一，同主版本只增不改，弃用有迁移说明 | api-auth-and-versioning.md：版本与弃用 |
| 限流与背压 | 关键接口独立限流，429 带 `Retry-After`，队列有界 | api-idempotency-and-concurrency.md：限流 |
| 契约有门禁 | 契约文件为事实源，两个读取方向各有用例 | backend-verification.md：契约验证 |

### 5. 代码评审清单

覆盖分层与数据形状、事务与并发、异常与日志、输入与注入、跨模块调用。

| 检查项 | 判定 | 规则来源 |
|---|---|---|
| 接口层职责 | 无业务分支、无仓储注入、无事务 | principles-and-layers.md：四层职责 |
| 数据形状 | 请求与响应 DTO 与实体分离，响应为字段白名单 | principles-and-layers.md：数据形状与转换 |
| 事务内无远程调用 | 事务内无 HTTP、RPC、MQ 与文件 IO | domain-model-and-transactions.md：事务内不做四件事 |
| 冲突语义 | 版本、条件更新或唯一约束兜底，冲突转 409 或 412 | api-idempotency-and-concurrency.md：并发控制 |
| 约束兜底 | 无先查后插代替唯一约束，约束异常已转换 | principles-and-layers.md：三层校验与数据库兜底 |
| 异常不吞 | 无空 catch，不以默认值掩盖失败，原因链保留 | errors-and-observability.md：错误分类、异常设计 |
| 日志唯一 | 异常只在边界记录一次，级别与字段符合约定 | errors-and-observability.md：只记一次、结构化日志 |
| 输入校验 | 服务端校验，请求模型拒绝未知字段 | api-request-and-validation.md：三层校验与数据库兜底、枚举演进与未知字段 |
| 注入面 | 无字符串拼接 SQL 与命令，动态列名走白名单 | security.md：注入 |
| 敏感信息 | 日志与错误响应无 PII、Token、堆栈与完整标识 | security.md：数据保护 |
| 跨模块调用 | 只走公开契约，无共享实体与表 | service-boundaries-and-data.md：模块公开面 |
| 用例证据 | 新增与修改逻辑有对应用例，含负例与失败路径 | backend-verification.md：验证矩阵 |

### 6. 上线检查清单

覆盖契约、迁移、验证证据、配置与回滚。本清单只列后端检查项；go/no-go、放行与豁免归 `../review/release-review.md`；执行与回滚操作归 `../operations/index.md`。

| 检查项 | 判定 | 规则来源 |
|---|---|---|
| 契约无破坏性变更 | diff 为空，或已升主版本并有迁移说明 | backend-verification.md：契约验证 |
| 迁移兼容上一版本 | expand 与 contract 顺序正确，旧代码在新库上可运行 | schema-change-and-compatibility.md：应用侧 expand/contract |
| 新旧数据双读 | 旧行样本在新代码下可读，旧代码对新行可读 | backend-verification.md：验证矩阵 |
| 幂等与并发用例 | 并发重放与冲突用例在预发布通过 | backend-verification.md：验证矩阵 |
| 越权与租户隔离 | 主体矩阵与租户矩阵结果齐全 | backend-verification.md：验证矩阵 |
| trace 可对齐 | 响应、日志与消息头能串成同一条链路 | backend-verification.md：验证矩阵 |
| 错误码与响应 | 未复用、未删除、未改语义；5xx 无内部信息 | api-response-and-errors.md：错误码设计、5xx 与信息边界 |
| 限流与降级 | 对外接口限流阈值与降级开关已核对 | api-idempotency-and-concurrency.md：限流 |
| 日志级别 | 发布环境为 INFO 与 WARN，调试开关关闭 | ../operations/config-and-secrets.md：构建、发布与运行分离 |
| 回滚可执行 | 回滚路径与判定条件演练过，执行与操作人归 operations | ../operations/release-and-rollback.md：回滚 |

### 7. 选哪张清单

| 场景 | 用哪张 | 频率 |
|---|---|---|
| 新服务或大改版 | 设计评审（11 项） | 每个项目一次 |
| 新增或修改接口 | 接口评审（11 项） | 每个接口 |
| 每个改动 | 代码评审（12 项） | 每次评审 |
| 每次发布 | 上线检查（10 项） | 每次发布 |

单张清单超过 12 项后执行率明显下降，该上限属经验值（非标准）；四张清单因此都控制在 10 至 12 项，超出的条目留在分册，不进清单。承载形式（PR 模板、发布单、评审记录）可选，不影响判定。

## 项目化示例

以 `POST /v1/orders` 的接口评审为例（示意）：接口评审清单第 6 项判定不通过，请求没有 `Idempotency-Key`，订单号唯一约束只覆盖订单这一条写，重试会二次扣减库存。记录写「不通过，缺幂等键」，来源指 api-idempotency-and-concurrency.md 的 `Idempotency-Key` 设计一节；同一次评审中 trace 与错误码两项判定通过，证据是响应样例与错误码登记表。处置与是否阻断由 `../review/index.md` 记录，评审记录因此能直接跳到规则原文，不必复述规则。

反例：评审意见只写「接口有问题，改一下」，没有来源与证据，作者无法判断该改哪条规则，也无法在复审时确认已改。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 用清单替代规则 | 规则原文无人维护，判定随清单漂移 | 每项带来源，争议回指分册 |
| 每项都标阻断 | 阻断失去区分度，评审变成拉锯 | 只有红线统一阻断，其余按 `../review/index.md` 分级 |
| 检查项无证据 | 勾选无法复核，等于没查 | 判定栏写可核对事实 |
| 清单只增不删 | 项数膨胀，执行率下降 | 合并重复项，指定维护者与复核点 |
| 每个小改动都走设计评审 | 评审成本高于收益 | 按第 7 节选清单 |
| 勾选代替验证证据 | 「已勾选」被当成已验证 | 验证类判定指向验证矩阵的行与用例名 |

## 核对清单

- [ ] 每个检查项有规则来源，且来源文件可打开
- [ ] 判定栏可核对，未出现「符合规范」「已注意」一类表述
- [ ] 红线仍为八条，密钥与回滚仍归 `../operations/index.md`
- [ ] 新增项已指定维护者，与既有项重复的已合并
- [ ] 清单未复述规则原文，只保留指针与判定
- [ ] 各清单项数与第 7 节标注一致

## 边界与指针

- 评审流程、时机、参与者、严重级定义、阻断执行、豁免与合并权限归 `../review/index.md`；本册只给后端可判定的条目。
- 发布执行、环境、审批、回滚操作与运行配置归 `../operations/index.md`。
- 测试实现、分层、fixture 与 CI 命令归 `../testing/index.md`；必须验证的行为与证据形态归 [backend-verification.md](backend-verification.md)。
- 规则原文归各分册：分层见 [principles-and-layers.md](principles-and-layers.md)，一致性见 [domain-model-and-transactions.md](domain-model-and-transactions.md)，边界与数据所有权见 [service-boundaries-and-data.md](service-boundaries-and-data.md)，事件见 [events-and-async.md](events-and-async.md)，迁移见 [schema-change-and-compatibility.md](schema-change-and-compatibility.md)，安全见 [security.md](security.md)。
- 本册不新增规则：清单项与红线都由分册条款压缩而来，分册改则清单跟着改。

## 落地参考（核验日期 2026-12-06）

- 八条红线与四张清单由后端规范的红线与检查项压缩而来，密钥、回滚两条按所有权移交 `../operations/index.md`。
- 授权、注入与敏感信息的判定参考 OWASP API Security Top 10 2023 与 ASVS 5.0。
- 契约兼容与迁移兼容的判定参考 OpenAPI 3.1、RFC 9110、RFC 9457 与 expand/contract 迁移实践。
- 条目数量按单次评审可执行的口径裁剪，不是分册条款的完整映射；分册更新后复核清单来源。
