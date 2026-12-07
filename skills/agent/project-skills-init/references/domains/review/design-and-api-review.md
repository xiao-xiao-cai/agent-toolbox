# 设计评审与接口评审

读入时机：做方案评审、架构变更评审、对外契约定稿评审，判断是否进入编码，写评审结论与决策记录时。

## 适用范围

覆盖设计评审的时机与入场条件、输入、检查面与规则来源、接口评审的对象与冻结条件、结论与决策记录。架构风格选型与迁移步骤归 [architecture-selection-and-migration.md](../structure/architecture-selection-and-migration.md)；分层职责的运行时含义归 [principles-and-layers.md](../backend/principles-and-layers.md)；接口规则与错误码细节归 `../backend/api-*` 与 [checklists-and-redlines.md](../backend/checklists-and-redlines.md)；发布与回滚操作归 [../operations/index.md](../operations/index.md)；证据要求与严重度归 [evidence-and-severity.md](evidence-and-severity.md)。

本册只写评审怎么组织、每个检查面该看哪本分册，不重述规则。

## 规范

### 1. 时机与入场条件

设计评审要赶在编码之前；错过这个时点，评审只能评价既成事实。

| 触发 | 评审 | 说明 |
|---|---|---|
| 新增服务或模块、数据属主变化 | 必须 | 边界定错，后续改动都带着它 |
| 新增或修改对外接口、事件契约 | 必须 | 契约是承诺，改起来比代码贵 |
| 跨模块调用、共享表或共享缓存 | 必须 | 双写与越权多从这里开始 |
| 鉴权、计费、支付、个人数据 | 必须 | 出错代价不可逆 |
| 单模块内部重构、行为不变 | 可选 | 走代码评审即可 |
| 文案、样式、内部脚本 | 可选 | 按项目约定处理 |

入场条件缺一项就延后，不用「边写边定」推进：

- 需求已批准，验收标准可判定（必须）。
- 约束写明：期限、人力、既有系统、合规要求（必须）。
- 至少一个备选方案，含不做的方案（推荐）。
- 失败模式已列：依赖不可用、数据不一致、流量突增（必须）。
- 数据归属清楚：谁写、谁读、保留多久（必须）。
- 上线路径清楚：怎么发布、怎么撤回、怎么观测（必须）。

### 2. 输入

| 输入 | 用来判定 | 缺失时 |
|---|---|---|
| 需求与验收标准 | 边界是否覆盖真实场景 | 不进评审，先补需求 |
| 现状与约束 | 方案可行性与迁移代价 | 标待确认并写明假设 |
| 备选方案与取舍 | 是否只看了最省事的一种 | 要求补一段对比 |
| 数据模型与属主 | 边界、一致性与迁移 | 要求补表与读写路径 |
| 接口或事件契约草案 | 资源、错误、兼容性 | 要求补草案 |
| 失败模式与降级 | 可用性与容量 | 要求补失败清单 |
| 发布与回滚预案 | 可逆性 | 要求补上线路径 |

输入以仓库里的文档为准，口头方案不算输入；会议结论要落回文档再评审（推荐）。

### 3. 设计检查面

每一面都回指规则来源，本册只负责问对问题、记结论。

| 检查面 | 要问的问题 | 规则来源 |
|---|---|---|
| 边界 | 按业务能力划分吗，公开入口唯一吗 | [service-boundaries-and-data.md](../backend/service-boundaries-and-data.md) |
| 依赖方向 | 领域层是否依赖框架、IO 或外部客户端 | [principles-and-layers.md](../backend/principles-and-layers.md) |
| 数据所有权 | 每张表、每个缓存键有唯一属主吗 | [service-boundaries-and-data.md](../backend/service-boundaries-and-data.md) |
| 一致性 | 跨聚合、跨服务靠什么保证，是否引入分布式事务 | [domain-model-and-transactions.md](../backend/domain-model-and-transactions.md) |
| 幂等 | 重试与双击的后果能否接受，键放在哪 | [api-idempotency-and-concurrency.md](../backend/api-idempotency-and-concurrency.md) |
| 容量 | 峰值估算、瓶颈点、连接池与下游配额 | [health-and-capacity.md](../operations/health-and-capacity.md) |
| 安全 | 认证、对象级授权、租户隔离、敏感数据 | [security.md](../backend/security.md) |
| 可观测 | trace 贯通、关键指标、错误码与日志 | [errors-and-observability.md](../backend/errors-and-observability.md) |
| 迁移 | expand 与 contract 的步骤、回填、锁影响 | [schema-change-and-compatibility.md](../backend/schema-change-and-compatibility.md) |
| 回滚 | 应用回滚与数据回退是否分别可行 | [release-and-rollback.md](../operations/release-and-rollback.md) |

- 十面不必全查，按改动影响选四到六面；全查会让评审退化为读文档（推荐）。
- 每面只记结论与依据，依据写到分册章节，不抄原文（必须）。
- 有争议的面单独约小范围讨论，不占全员会议（推荐）。
- 文档里没写的面按「未覆盖」记录，不按「默认没问题」处理（必须）。

### 4. 接口评审

接口评审的对象是契约，不是实现；契约定稿后再改，成本从文字变成兼容层。

| 维度 | 要问的问题 | 规则来源 |
|---|---|---|
| 资源与方法 | 名词复数、层级、GET 有无副作用 | [api-resource-and-methods.md](../backend/api-resource-and-methods.md) |
| 成功语义 | 创建返回什么、异步如何表示 | [api-resource-and-methods.md](../backend/api-resource-and-methods.md) |
| 字段与校验 | 类型、必填、范围、默认值、未知字段 | [api-request-and-validation.md](../backend/api-request-and-validation.md) |
| 错误 | 错误体结构、错误码登记、状态码口径 | [api-response-and-errors.md](../backend/api-response-and-errors.md) |
| 集合 | 首版即分页、页大小上限、结束信号 | [api-collections-and-batch.md](../backend/api-collections-and-batch.md) |
| 幂等与并发 | 写接口的键、冲突返回什么 | [api-idempotency-and-concurrency.md](../backend/api-idempotency-and-concurrency.md) |
| 认证与授权 | 每个端点声明的权限、对象级检查 | [security.md](../backend/security.md) 与 `../backend/api-*` |
| 版本与兼容 | 载体是否唯一、同主版本是否只增不改 | [checklists-and-redlines.md](../backend/checklists-and-redlines.md) 与 `../backend/api-*` |
| 限流 | 关键接口独立限流、拒绝时的提示 | [api-idempotency-and-concurrency.md](../backend/api-idempotency-and-concurrency.md) |

- 材料以契约文件为准；口头描述与契约不一致时改契约或改文档，二者不能并存（必须）。
- 至少准备成功、校验失败、权限不足三组样例，缺样例的接口不进定稿（推荐）。
- 兼容性用工具比对基线，不靠肉眼；工具与命令归 [../testing/index.md](../testing/index.md)（推荐）。
- 契约定稿后按兼容性变更处理，不再「先改实现后补文档」（必须）。

### 5. 评审产出

| 产出 | 内容 | 缺了会怎样 |
|---|---|---|
| 结论 | 通过、有条件通过、不通过 | 讨论无法收敛 |
| 条件 | 通过前必须完成的项，逐条可判定 | 条件变成口号 |
| 待确认 | 未决问题、责任人与所需证据 | 问题拖到编码期爆出 |
| 决策记录（ADR） | ADR 编号或链接，含备选与取舍 | 后人重复讨论同一问题 |
| 契约基线 | 契约路径与版本 | 实现与契约各行其是 |

「原则通过」「基本可行」不产生约束力，不写进结论（推荐）。条件项超过五条时，说明方案还没定下来，回到设计讨论而不是直接进入编码（推荐）。

### 6. 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 评审时机 | 编码前，方案与契约各自一次（必须） | 新增服务、对外接口、数据属主变化 | 设计文档、里程碑 | 「契约定稿后才开工」 |
| 参与者 | 架构、开发负责人、数据负责人；安全按影响加入（推荐） | 中大型改动 | 评审记录、CODEOWNERS | 「谁签字谁负责」 |
| 检查面数量 | 四到六面，按影响选（推荐） | 所有设计评审 | 变更类型 | 「只查受影响的面」 |
| 规则依据 | 每面指向分册章节（必须） | 所有条目 | 分册链接 | 「结论带来源，不抄原文」 |
| 契约基线 | 契约文件与基线版本（必须） | 有对外接口 | 契约文件、比对结果 | 「基线写进结论」 |
| 样例 | 成功、失败、越权三组（推荐） | 每个接口 | 请求与响应样例 | 「缺样例不定稿」 |
| 结论形式 | 通过、有条件通过、不通过（推荐） | 所有评审 | 评审记录 | 「条件逐条可判定」 |
| 决策记录 | 一决策一条 ADR，含备选方案（推荐） | 影响架构或契约 | 决策记录目录 | 「决策与代码同仓」 |
| 二次评审 | 结论为不通过或范围变化时重开（推荐） | 重大返工 | 评审记录 | 「只重审变化部分」 |

## 项目化示例

以新增批量导入接口为例（示意）。设计评审选了四面：边界（导入属于订单模块还是独立任务）、数据所有权（暂存表归谁）、容量（单批大小与并发）、迁移（是否新增状态列）。接口评审在契约草案上问出两处问题：重复提交没有幂等键，失败行没有稳定的错误定位字段。结论为有条件通过，条件两条：补幂等键与逐行错误码，补齐三组样例。决策记录写明未选同步导入的原因是与请求超时冲突，并保留异步任务方案作为备选。两条待确认项分别落到数据负责人与安全负责人，其余各面通过并标注依据。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 编码完成再补设计评审 | 评审变成追认，返工成本最高 | 契约定稿前评审 |
| 十面全查 | 评审变读文档，参与者失去耐心 | 按影响选四到六面 |
| 只审文字不审契约 | 实现与契约分叉 | 以契约文件为评审对象 |
| 结论只写「通过」 | 条件与待确认项丢失 | 写结论、条件、待确认与记录 |
| 「原则通过」放行 | 无人对未决项负责 | 改为有条件通过并列条件 |
| 决策只在聊天里 | 后人重复讨论 | 落成决策记录 |
| 用架构风格偏好代替取舍 | 争论无结论 | 交给结构模块与决策记录 |
| 契约定稿后再改接口 | 兼容成本转嫁给调用方 | 按兼容性变更流程处理 |

## 核对清单

- [ ] 触发条件命中「必须」类，评审在编码前完成
- [ ] 入场六项齐全，缺失项已延后或标待确认
- [ ] 输入以仓库文档与契约为准，口头方案未计入
- [ ] 检查面按影响选定，每面有规则来源与结论
- [ ] 未覆盖的面记为未覆盖，未按默认通过处理
- [ ] 接口评审覆盖资源、字段、错误、集合、幂等、权限、版本
- [ ] 三组样例齐备，兼容性有工具比对结果
- [ ] 结论为三档之一，条件与待确认项有责任人
- [ ] 决策记录含备选方案与未选原因
- [ ] 规则细节未在本册复述，指向 backend 与 operations 分册

## 边界与指针

- 架构风格、目录形态与迁移路径归 [architecture-selection-and-migration.md](../structure/architecture-selection-and-migration.md)；本册只评审已选方案。
- 分层职责、数据形状与事务边界归 [principles-and-layers.md](../backend/principles-and-layers.md) 与 [domain-model-and-transactions.md](../backend/domain-model-and-transactions.md)。
- 接口规则、错误码、幂等与版本演进归 [../backend/index.md](../backend/index.md) 与 `../backend/api-*`；本册只给评审维度。
- 发布策略、灰度与回滚操作归 [../operations/index.md](../operations/index.md)，细则见 [release-and-rollback.md](../operations/release-and-rollback.md)；本册只确认预案存在。
- 接口与设计条目的可判定清单归 [checklists-and-redlines.md](../backend/checklists-and-redlines.md)。
- 证据要求、分级、评论与豁免归 [evidence-and-severity.md](evidence-and-severity.md)；代码维度归 [code-review.md](code-review.md)；发布关口归 [release-review.md](release-review.md)。

## 落地参考（核验日期 2026-12-06）

评审维度与入场条件整理自 Google Engineering Practices 的设计与代码评审材料、RFC 7282 关于共识与异议的讨论、OpenAPI 3.1 的契约要求与 RFC 9457 的错误响应约定，以及 2026-12-06 版后端开发规范调研稿的设计与接口检查项。检查面数量与条件项上限属经验值（非标准）；「有条件通过」的写法属惯例。契约比对工具的可用能力随版本变化，落地前按目标工具复核。
