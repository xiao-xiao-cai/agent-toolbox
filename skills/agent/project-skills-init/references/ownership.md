# 职责矩阵：一个决定只归一个 Skill

读入时机：阶段 2 与阶段 4。矩阵是生成与验收的清单；先定矩阵，再动文件。

## 1. 决定清单

把候选领域拆成「决定」：一次判断、一个动作或一类产物。决定要能用一个问句表述，例如「新增接口的测试放哪、跑哪条命令」。一个决定对应台账一行，主责 Skill 只能有一个。

## 2. 矩阵字段

| Skill 与处置 | 子项目与触发信号 | 唯一决定与相邻边界 | 交付结果 | 验证方法 | 依据与理由 | 关联决定 |
|---|---|---|---|---|---|---|
| 新增、更新、复用、合并、不建或待建立 | 范围、真实任务 | 管什么、明确不管什么 | 可观察产物 | 具体检查 | 实例、文档段落或决定 | 同一任务链上的其他决定 ID |

## 3. 拆分与合并

拆分信号，任一成立即考虑拆：

- 3 种及以上主要语言，或构建、格式、测试工具链显著不同。
- 两套触发语料互斥，合并后 description 无法区分。
- 两部分可独立验收、独立演进。

合并信号，全部成立才合并：

- 同一触发场景与同一交付。
- 合并后入口仍不超过 5000 非空白字符。
- 验收门槛不冲突，description 仍能写清排除条件。
- 同一决定没有被两个候选分别认领。

拆分按交付物，不按知识点；「所有关于 X 的知识」不是拆分单位。同一决定被两个候选认领时，先合并或指定主责，再讨论拆分。

数量参考：小项目 1–3，常规 3–6，多语言或多服务上限 8。超过 8 个时，先检查是否把常驻事实、命令或同一决定拆成了多个入口。

## 4. 易混淆任务

| 任务 | 归属判断 |
|---|---|
| 为新接口加测试 | 文件位置和命名归 `domains/structure/cross-cutting-assets.md`，覆盖行为与运行命令归 `domains/testing/index.md`，分级与选择归 `domains/testing/test-levels-and-selection.md`，后端必须验证的行为归 `domains/backend/backend-verification.md` |
| 按改动决定测试范围 | 变更影响面与验收归 `domains/scope/index.md` 与领域模块；分级、选择、强制全量与证据归 `domains/testing/test-levels-and-selection.md`；阻断与发布归 `domains/review/index.md` |
| 处理订单失败 | 异常、返回值与资源释放归 `domains/code-style/errors-and-concurrency.md` 与 `domains/code-style/languages/`，调用方可见语义归 `domains/backend/api-response-and-errors.md` |
| 评估并合并 PR | 缺陷证据与阻塞级别归 `domains/review/index.md`，创建、更新、合并操作归 `domains/git/index.md` |
| 给按钮加状态 | 视觉值与主题映射归 `domains/frontend/styles-and-tokens.md`，可访问名称的语义与焦点归 `domains/frontend/accessibility-and-responsive.md`，名称文本与翻译键归 `domains/frontend/i18n-keys-and-resources.md` |
| 增加业务字段 | 文档更新归 `domains/docs/index.md`，兼容性与默认值归 `domains/backend/api-auth-and-versioning.md` |
| 命名 | 文件与目录归 `domains/structure/principles-and-naming.md`，符号命名与可见性归 `domains/code-style/naming-and-visibility.md`，语言大小写归 `domains/code-style/languages/`，翻译键归 `domains/frontend/i18n-keys-and-resources.md`，CSS token 归 `domains/frontend/styles-and-tokens.md` |
| 格式化与 lint | 格式决策归 `domains/code-style/formatting-and-layout.md`，工具选型、配置、基线与门禁归 `domains/code-style/tooling-and-gates.md`，流水线与平台归 `domains/operations/index.md` |
| 函数拆分与复杂度 | 设计判断与经验阈值归 `domains/code-style/types-and-design.md`，评审分级归 `domains/review/index.md`，架构边界归 `domains/structure/index.md` |
| 公共 API 注释 | 注释、示例与标记归 `domains/code-style/comments-and-markers.md`，接口语义与错误码归 `domains/backend/index.md`，读者文档归 `domains/docs/index.md` |
| 导入与文件粒度 | 导入规则、一文件一类型与测试文件命名归 `domains/code-style/modules-and-files.md`，目录与包布局归 `domains/structure/index.md` |
| 语言规范来源争议 | 来源层级、误引与废止归 `domains/code-style/standards-and-sources.md`，项目证据与采纳归 `scouting.md` 与 `adaptation.md` |
| SQL 写法 | 格式、命名与查询风格归 `domains/code-style/languages/sql.md`，schema、事务与迁移兼容归 `domains/backend/schema-change-and-compatibility.md`，迁移执行归 `domains/operations/migrations.md` |
| Shell 写法 | 脚本风格、安全与测试入口归 `domains/code-style/languages/shell.md`，部署、CI 与环境归 `domains/operations/index.md` |
| 新增目录、文件或包 | 放置、目录命名与边界归 `domains/structure/index.md`；文件粒度与导入归 `domains/code-style/modules-and-files.md`；构建与依赖治理归 `domains/operations/index.md`；格式与 lint 门禁归 `domains/code-style/tooling-and-gates.md`；忽略规则归 `domains/git/index.md` |
| 文档站目录 | 文档目录与站点源/产物分离归 `domains/structure/document-repo.md`；内容与读者归 `domains/docs/index.md` |
| 无代码项目要求代码规范 | 先按 `routing.md` §4 确认是否准备开发；不开发只建文档与范围，代码域列待建立；确认开发则转有代码路径 |
| 页面或组件目录 | 物理位置、feature 布局与状态层归 `domains/structure/architecture-presentation.md`；组件语义、状态、样式与可访问性归 `domains/frontend/index.md` |
| 新增页面 | 组件职责与 API 归 `domains/frontend/components-and-api.md`，状态与数据归 `domains/frontend/state-and-data.md`，表单归 `domains/frontend/forms-and-validation.md`，样式与可访问性归对应前端分册；物理布局归结构模块；契约字段归后端；验收实现归测试模块 |
| 国际化接入 | 键、资源与加载归 `domains/frontend/i18n-keys-and-resources.md`，日期金额与 RTL 归 `domains/frontend/i18n-formatting-and-locale.md`，缺键与翻译流程归 `domains/frontend/i18n-fallback-and-testing.md`；错误码归后端；文档站多语言归 `domains/docs/index.md` |
| 性能优化 | CWV、包体与加载策略归 `domains/frontend/performance-and-loading.md`；动画侧性能归 `domains/frontend/motion-and-interaction.md`；CDN、缓存头与部署归 `domains/operations/index.md`；测量实现归 `domains/testing/index.md` |
| 测试目录 | 位置与命名归 `domains/structure/cross-cutting-assets.md`；测什么与运行命令归 `domains/testing/index.md` |
| 构建产物与生成物 | 位置与入库归类归 `domains/structure/cross-cutting-assets.md`；忽略规则与历史清理归 `domains/git/index.md`；CI 缓存与制品发布归 `domains/operations/index.md` |
| 根目录协作文件 | 存在性与位置归 `domains/structure/root-and-metadata.md`；内容归 `domains/docs/index.md`；CODEOWNERS 与依赖更新策略归 `domains/git/index.md` |
| 架构风格与依赖规则 | 风格选择、目录映射与强制手段归 `domains/structure/architecture-*`；源码根与入口归 `domains/structure/single-app.md`；运行时数据边界归 `domains/backend/service-boundaries-and-data.md` |
| 新增接口 | 资源、字段、错误、分页、幂等、版本归 `domains/backend/api-*`；契约位置与生成归 `domains/structure/fullstack.md`；限流与上线归 `domains/operations/index.md`；契约测试归 `domains/testing/index.md` |
| 数据库迁移 | 变更内容、应用侧兼容与回填设计归 `domains/backend/schema-change-and-compatibility.md`，执行窗口、备份与回滚演练归 `domains/operations/migrations.md` |
| 权限判断 | 认证、授权与对象级检查归 `domains/backend/api-auth-and-versioning.md`；密钥、网络与租户基础设施归 `domains/operations/infrastructure-security.md` |
| 幂等与重放 | 键、指纹、生命周期与冲突返回归 `domains/backend/api-idempotency-and-concurrency.md`；重放测试归 `domains/testing/index.md`；网关限流归 `domains/operations/index.md` |
| 日志与 trace | 字段、级别、trace 传播与异常转换归 `domains/backend/errors-and-observability.md`；采集、保留、告警与 SLO 归 `domains/operations/observability-platform.md` |
| 错误文案 | 错误码、结构与可重试性归 `domains/backend/api-response-and-errors.md`；展示文本与翻译键归 `domains/frontend/i18n-keys-and-resources.md`；前端错误态、重试与竞态归 `domains/frontend/state-and-data.md` |
| API 版本与制品版本 | HTTP API 版本与兼容归 `domains/backend/api-auth-and-versioning.md`；制品 SemVer、tag 与 CHANGELOG 归 `domains/git/release-and-tags.md` |
| 请求安全与基础设施安全 | 注入、SSRF、上传、对象级授权归 `domains/backend/security.md`；密钥、网络、身份、runner 与审计存储归 `domains/operations/infrastructure-security.md` |
| 后端评审条目与评审流程 | 条目、红线与核对入口归 `domains/backend/checklists-and-redlines.md`；分级、阻塞、豁免与合并权限归 `domains/review/index.md` |
| API 文档 | 契约字段、错误码与版本要素归 `domains/backend/api-*`；读者、同步、站点与生成物归 `domains/docs/index.md` |
| 依赖漏洞与供应链 | 依赖策略、SCA、SBOM 与制品签名归 `domains/operations/dependencies-and-supply-chain.md`；仓库与 CI 侧入口归 `domains/git/supply-chain.md`；清单与锁文件写法归 `domains/code-style/languages/` |
| 事件与异步 | 事件语义、投递、消费幂等与死信归 `domains/backend/events-and-async.md`；消息平台与保留归 `domains/operations/observability-platform.md`；目录归 `domains/structure/index.md` |
| 需求变更与兼容性 | 兼容性判定与技术影响归 `domains/backend/api-auth-and-versioning.md` 与 `domains/backend/schema-change-and-compatibility.md`；是否扩大范围归 `domains/scope/index.md` |
| Git 操作、平台保护与发布身份 | 分支、提交、PR、回滚、tag、仓库卫生与平台权限归 Git 模块；审查质量归 `domains/review/index.md`；CI 与部署归 `domains/operations/index.md`；根目录、命名、产物归类与归档归结构模块 |

## 5. 呈现方式（确认点 1）

按表格给出：拟建 Skill 或替代载体、管什么、不管什么、触发、交付、验证、依据、关联决定、待确认。附一个「给定任务会路由到哪里」的例子，让用户确认范围与拆分，而不是确认文案。

需要用户裁决时一次问 1–3 个，给 2–4 个选项与推荐，只问影响矩阵或验收的阻塞项；能从证据判定的不问。用户授权代决时记录范围、假设与复核项。

## 6. 路由自检

任选 3 个任务（真实任务或由文档场景构造的任务），至少 2 个跨职责，只看矩阵判断应走哪个主入口与伴随入口。若两个入口都合理，收窄触发或合并；若一个决定没有负责人，补一行；若同一决定出现在两行，指定主责并登记复述位置。
