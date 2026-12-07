# 规范选型与项目投影

读入时机：阶段 2。画像来自 `routing.md` 的三层事实与路由卡；每个领域模块命中后先按本页定画像与档位，再进模块 `index.md` 选条目。

## 1. 两个对象

| 对象 | 内容 | 规模 | 位置 |
|---|---|---|---|
| 领域模块 | 通用规范全集，覆盖不同规模、平台与发布形态 | 不设上限，按分册组织 | `references/domains/<domain>/` |
| 项目 Skill | 该项目需要判断的少数规则与完成条件 | 通常 5–12 条，入口不超过 5000 非空白字符 | `<项目根>/.agents/skills/` |

模块回答「有哪些做法、各自适用于什么条件」，项目 Skill 回答「这个项目选哪一种、怎么核对」。模块越完整，越不能整段搬进项目 Skill。

## 2. 项目画像

选型前先写画像。画像来自 `routing.md` §5 的三层事实、路由卡与用户明确需求；字段取值与影响见本节，缺项标待确认，不按默认值假装已知。

| 维度 | 取值 | 对选型的影响 |
|---|---|---|
| 规模 | S（1–3 人）、M（4–20 人）、L（20 人以上或基金会托管） | 决定评审、保护规则、发布自动化、治理文件是否必要 |
| 公开度 | 私有、公开、双仓库（公开发行 + 私有开发） | 公开仓库要覆盖安全报告、行为准则、许可证与供应链入口；私有仓库同样禁止凭据入库；双仓库还要定公开范围、推送目标与发行提取 |
| 协作方式 | 单人、团队、外部贡献者 | 决定 PR、CODEOWNERS、DCO/CLA、fork 流程与权限 |
| 托管平台 | GitHub、GitLab、Gitea/Forgejo、其他、未托管 | 决定保护规则、合并队列、发布证明的可用能力 |
| 发布模型 | 无版本、持续交付、周期版本、多版本并行 | 决定 tag、CHANGELOG、支持矩阵与 release 分支 |
| 产物类型 | 源码库、库、CLI、应用、容器/二进制、文档站 | 决定发布证明、不可变发布、安装脚本与依赖审查 |
| 技术栈与框架 | 语言、框架、构建工具、版本约束 | 决定读哪个 `stack-*` 分册与官方布局的强制程度 |
| 代码规范来源 | 无、团队约定、官方 L2、厂商 L3、合规标准 | 决定 `standards-and-sources` 与 `tooling-and-gates` 的档位；合规标准单独写，不混为风格 |
| 公共 API 面 | 内部、跨模块、对外发布 | 决定命名、类型、注释与错误分册的严格度 |
| 交付形态 | 文档、单应用、多包、前后端、库/CLI、桌面 | 决定形态分册 |
| 部署单元 | 1 个、2–5 个、更多 | 单应用、monorepo 或 fullstack |
| 服务形态 | 单服务、多服务、消费者/定时任务、混合 | 决定后端分册与运维边界 |
| 接口协议与契约来源 | REST/OpenAPI、gRPC/proto、GraphQL、消息、无契约 | 决定 API 分册与契约位置 |
| 队列与事件 | 无、队列、事件总线、CDC | 是否读事件分册与异步验证 |
| 前端形态 | 无、SPA、SSR、SSG、多端、桌面、小程序、混合 | 读前端基础、样式、性能与框架分册；物理布局仍归结构 |
| 设计系统与组件库 | 无、共享组件、完整设计系统、源码分发库、无样式原语 | 决定组件、样式与框架分册的选读 |
| 前端质量门槛 | 无、语义与键盘、WCAG AA、CWV 预算、多语言/RTL | 决定可访问性、性能与 i18n 的档位 |
| 体验要求 | 无、基础过渡、页面转场、叙事编排、性能预算 | 决定动效与性能分册的选读 |
| i18n 范围 | 单语、双语、多语、RTL | 读前端 i18n 三册的哪几册；单语也读资源册轻量集 |
| 测试分级 | 每次全量、按目录选择、按依赖图定向、分层分级加全量兜底、测试影响分析 | 决定读 `test-levels-and-selection` 与 `ci-and-gates` 的哪部分 |
| 文档形态 | 无、读者文档、文档站 | 是否读文档模块与 `document-repo.md` |
| 合规等级 | 内部工具、对外 API、受监管 | 决定 API、安全与清单的严格度；参考稿 L1–L3 只作裁剪参考 |
| 架构风格 | 未定、分层/MVC、整洁/六边形、DDD、VSA、CQRS、MVVM | 决定架构风格分册 |
| 变更特征 | 界面、流程、数据、规则、呈现状态 | 按决策树选风格 |
| 存量状态 | 新项目、存量可维护、迁移中 | 是否读 `anti-patterns-and-migration.md` 与迁移路径 |
| 仓库形态 | 单仓、monorepo | 决定 tag 命名、发布单元、CODEOWNERS 与分支范围 |
| 合规与安全 | 普通、受监管、高安全 | 决定签名、审计、令牌范围、自托管 runner 与发布审批 |
| 用户需求 | 用户明确要求或明确拒绝的做法 | 优先于通用默认；与红线冲突时记录风险与理由 |

## 3. 档位

领域模块用四档标注规范，项目 Skill 用 `[强制]`、`[建议]`、`[待确认]` 三态标注规则。两者不是一一对应。

| 模块档位 | 含义 | 项目 Skill 写法 |
|---|---|---|
| 红线 | 安全或不可逆风险，例如凭据入库、改写共享历史、移动已发布 tag | 默认建议用户采纳；采纳后写 `[强制]`，依据写「通用红线 + 用户采纳」；拒绝时记录理由与风险 |
| 必须 | 项目硬门禁，依赖项目实际配置或决定 | 有 E1 或 E2 证据才写 `[强制]`；无证据转 `[建议]` 或待建立 |
| 推荐 | 默认做法，偏离需要说明 | 无项目证据写 `[建议]`；用户明确采纳可写 `[强制]` 并记依据 |
| 可选 | 按画像取舍 | 选中写 `[建议]` 或并入完成条件；不选写入选型记录 |

红线只在安全与不可逆风险上使用，不把普通风格偏好升格为红线。项目已有相反决定时，先列冲突与影响，由用户裁决，不静默覆盖。

## 4. 证据与标注

- 通用规范默认属于 E3：只能写成 `[建议]`，或列为待建立。
- 项目配置、实际运行的 CI、多个一致实现属于 E2；维护者明确决定、已批准文档属于 E1；二者可写 `[强制]`。
- 用户明确采纳某条通用规范，记为 E1 决定；依据写「用户采纳：模块/条目，日期或对话位置」。
- 用户拒绝某条规范，记录拒绝范围、理由与风险；不把被拒绝的条目留在 `[强制]`。
- 证据冲突时列双方、影响与裁决人；裁决前标 `[待确认]`。
- 平台设置不可读时，不按本地配置推断平台强制；写明缺什么权限或界面。

## 5. 五步选型

1. 定画像：按第 2 节写维度；来源层按 `routing.md` §5，标出已知、可推断与未知项。
2. 选分册：先按 `routing.md` §6 的首轮入口进模块，再读领域模块 `index.md` 的选择表，只打开命中的分册；简单项目 2–3 个，复杂项目分批读，不一次读全模块。前端命中国际化信号时，先读资源册，再按语言范围加格式化与回退册；单语项目也读资源册轻量集。跨模块决定先按 `seams.md` 找主责，只读主责分册与必要补充。代码命中时先读 `standards-and-sources` 定来源，再读 `formatting-and-layout` 与 `tooling-and-gates` 定格式与门禁，按画像补 `naming-and-visibility`、`types-and-design`、`comments-and-markers`、`errors-and-concurrency`、`modules-and-files`，最后读命中语言；公开库加注释与类型，多语言加语言映射。测试命中分级或全量成本时，先读 `test-levels-and-selection`，再读 `ci-and-gates` 与 `strategy-and-layers`。
3. 筛条目：在每个分册按「适用条件」筛；记录未选条目与理由。
4. 核证据：对每个选中条目找项目证据；按第 4 节定标注；工具能完全判定的条目改为机制或完成条件。
5. 压缩落盘：按第 6 节写成规则；把选型记录写进验收报告，用户确认后写入项目 Skill。

Git 命中本地个人文件时加选 `local-excludes`；只投影共享与个人判定、写入机制，不把个人路径写进项目 Skill。Git 命中公开与私有双远端时加选 `dual-repository`，先定公开范围与推送目标，再写发行规则。

### 多轮提问

- 提问顺序与门槛先按 `routing.md` §7：先第 1 层定位缺口，再第 2 层形态缺口，再第 3 层协作发布缺口，最后偏好与约束。
- 有模块问题流时按轮次推进：每轮只问当前门禁阻塞的 1–3 个问题；答完即停，不凑轮次。
- 证据优先：能读到的先读，只问证据无法判定的；用户已明确说过的、不影响规则生成的不问。
- 每题给 2–4 个选项、推荐项与默认值；用户可跳过或授权代决。
- 答复分三类：采纳为项目决定（E1）、写入 `[待确认]`、记录为假设。
- 轮次与答复写进 `ACCEPTANCE.md` 决策记录；跳过的写明原因，阶段 5 不重复已答问题。

## 6. 压缩与写法

- 一个项目 Skill 通常 5–12 条规则；条目数量不是目标，能覆盖需要判断的决定即可。
- 同一决定只在一个 Skill 写成完整规范；其他 Skill 只写最小可执行条件并登记复述位置，正文不引用兄弟 Skill。
- 工具能查的格式与门禁，写「为什么、例外、核对入口」，不逐条抄配置。
- 每条规则写条件、动作、核对方式；写不出核对方式的降为建议或删除。
- 固定命令只写已核对存在的；未建立的写进「待建立」，给建立条件。
- 不把模块的规范表、平台文档或上游 README 整段复制进项目 Skill。
- 模块里的示例只用于理解，不当作项目事实；项目事实必须带定位。

## 7. 选型记录

在 `ACCEPTANCE.md` 的「规范选型」表记录，并与路由卡、推荐方案逐行对应：

| 模块与分册 | 画像信号 | 选中条目 | 未选条目与理由 | 主责 Skill 与决定 | 采纳状态 |
|---|---|---|---|---|---|
| Git / branching | 受保护主干、3 人团队 | 从 `main` 建主题分支；必需检查；禁止强推 | release 分支：无多版本 | git-branching / D-GIT-01 | 已采纳 |
| Git / release-and-tags | 有 npm 包、周期发布 | annotated tag；CHANGELOG；发布 PR | 不可变发布：平台能力待核对 | git-release / D-GIT-02 | 待确认 |
| 目录 / architecture-mvc-and-layers | 现有 controller/service/model、业务集中在订单与结算 | 按域分包；`orders/{api,service,model}`；先迁一个域并留转发 | 整洁四圈：无架构测试，暂不引入 | structure-layout / D-DIR-01 | 已采纳 |
| 后端 / api-idempotency-and-concurrency | 对外订单接口、可重试写 | 创建订单用 `Idempotency-Key`；同键不同载荷返回 409；冲突 409/412 | 分布式锁：无跨实例场景 | backend-api / D-API-03 | 已采纳 |
| 测试 / contract-and-e2e | 同仓前端、旧客户端 | 契约 diff 加双向 fixture；主链少量 E2E | 浏览器矩阵：单端 | testing-contract / D-TEST-02 | 已采纳 |
| 测试 / test-levels-and-selection | 多模块、PR 反馈超预算 | PR 定向、主干模块、定时全量；强制全量清单 | 每次全量：反馈超预算 | testing-levels / D-TEST-03 | 已采纳 |
| 运维 / migrations | 不可停机、PostgreSQL | expand/contract；回填可续跑；先验证旧代码读新结构 | 蓝绿：无第二个环境 | operations-release / D-REL-01 | 待确认 |
| 前端 / styles-and-tokens | 设计系统、明暗双主题、Tailwind | 层序固定；token 三层；主题只重映射语义层 | 运行时 CSS-in-JS：RSC 不兼容，存量 CSR 暂留 | frontend-ui / D-FE-01 | 已采纳 |
| 前端 / i18n-keys-and-resources | 双语、语义键、翻译平台 | 按域命名空间；语义键；占位符校验进 CI | RTL：目标语言未包含，暂不启用 | frontend-i18n / D-I18N-01 | 待确认 |
| 代码 / standards-and-sources | 新项目、无成文规范 | PEP 8 + Ruff，行宽 100；只引 L2/L4，不称官方 | 阿里规约：团队不熟，不整体采用 | code-style / D-CODE-01 | 待确认 |
| 代码 / formatting-and-layout + tooling-and-gates | 已有 Prettier/ESLint | 一套 formatter；格式不阻断；PR 只读 | 全仓格式化：存量未清，先增量 | code-style / D-CODE-02 | 已采纳 |
| 语言 / go | Go 1.22、gofmt | 以 gofmt 为唯一格式；导出注释；错误 `%w` | 行宽：官方无硬限，不设门槛 | code-style-languages / D-CODE-03 | 已采纳 |

记录粒度到条目，不到模块；只写模块名无法判断下次重跑要核对什么。决定 ID 与主责 Skill 同步写进索引台账。

## 8. 画像示例

| 画像 | 选中模块与分册 | 规则量 |
|---|---|---|
| T0 文档、知识库项目 | 文档基础两册；需要文档目录或站点时加 `principles-and-naming` + `document-repo`；有验收时 scope 基础两册；有版本管理时 Git 基础三册 | 3–5 / 3–5 |
| T0 立项、方案阶段 | 需求基础两册 + 文档 `readers-and-ownership`；代码与测试只列待建立 | 2–4 |
| S 单人私有工具仓 | Git 基础三册；目录基础三册 + `single-app` + 命中 `stack-*` | 4–6 / 5–7 |
| S 单人双仓库工具或插件 | Git 基础三册 + `dual-repository`、`release-and-tags`、`branching`（最小集）；目录基础三册 + `single-app` + 命中 `stack-*` | 6–8 / 5–7 |
| M 公开库、有发布 | Git 基础三册 + `branching`、`pull-requests`、`release-and-tags`、`platform-and-permissions`、`supply-chain`；目录基础三册 + `library-and-cli` + 命中 `stack-*` + `root-and-metadata` | 8–12 / 6–9 |
| M 前后端 monorepo、模块化单体 + 局部切片 | Git 基础三册 + `branching`、`pull-requests`、`release-and-tags`、`platform-and-permissions`；目录基础三册 + `monorepo` + `fullstack` + `architecture-ddd-and-modularity` + `architecture-vertical-slices-cqrs` + `architecture-presentation` + `stack-js-ts` + `stack-python` | 8–12 / 8–12 |
| M 对外 REST 服务、单体或模块化单体 | 后端基础三册 + API 五册 + `domain-model-and-transactions` + `backend-verification`；测试基础两册 + `contract-and-e2e`；运维 `config-and-secrets` + `release-and-rollback` | 8–12 |
| M 多模块服务、PR 反馈慢 | 测试基础两册 + `test-levels-and-selection` + `ci-and-gates` + `contract-and-e2e`；运维基础三册 | 8–12 |
| L 多服务 + 事件 + 强合规 | 后端基础三册 + `service-boundaries-and-data` + `distributed-services` + `events-and-async` + `api-auth-and-versioning` + `security`；运维 `migrations` + `observability-platform` + `infrastructure-security`；审查 `release-review` | 10–12 |
| S 消费者或定时任务 | 后端基础三册 + `events-and-async` + `backend-verification`；运维 `observability-platform`；测试 `data-and-fixtures` | 5–7 |
| S 单人单语原型、无设计系统 | 前端 `principles-and-quality` + `components-and-api` + `state-and-data`；`i18n-keys-and-resources` 轻量集可选 | 4–6 |
| M 设计系统 SPA、双语、SSR、WCAG AA | 前端基础三册 + `styles-and-tokens` + `accessibility-and-responsive` + `contract-and-mock` + `performance-and-loading` + i18n 资源与格式化 | 8–10 |
| L 多端多语言、动效与性能预算 | 前端多数分册 + `motion-and-interaction` + `frameworks-and-ecosystem` + i18n 三册 | 10–12 |
| S 单人单语脚本 | 代码 `naming-and-visibility` + `types-and-design` + 命中语言；有配置时加 `tooling-and-gates` | 4–6 |
| M 多语言 monorepo | 代码 `standards-and-sources` + `formatting-and-layout` + `tooling-and-gates` + `language-mapping-and-anti-patterns` + 2–3 种语言 | 8–12 |
| L 公开 SDK、多语言、合规 | 代码 `standards-and-sources` + `naming-and-visibility` + `types-and-design` + `comments-and-markers` + `errors-and-concurrency` + `modules-and-files` + `tooling-and-gates` + 命中语言 | 10–12 |

同一模块在不同画像下选出的条目不同，这是选型生效的标志；不同画像输出相同，通常说明没有真正按画像裁剪。

## 9. 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 未判类型先选模块 | 读多做错 | 先按 `routing.md` §1–§2 定类型与首轮，再选分册 |
| 无代码项目生成测试、运维或前端代码规则 | 规则无依据、无法执行 | 只建文档与范围，代码域列待建立 |
| 把模块全量复制进项目 Skill | 入口膨胀，触发后难执行 | 按画像选 5–12 条 |
| 通用规范直接标 `[强制]` | 规则失去项目依据 | 转 `[建议]`，或请用户采纳后记 E1 |
| 只按关键词选领域，不读适用条件 | 选到不适用的条目 | 先定画像，再按分册条件筛 |
| 把平台文档抄进规则 | 平台改版即失效 | 写判断与核对入口，平台细节放模块「落地参考」 |
| 选型不留记录 | 下次重跑无法判断是否已核对 | 写进 ACCEPTANCE 选型表 |
| 用通用规范替代项目证据 | 规则与实现冲突 | 先取证；无证据标建议或待确认 |
| 把官方目录树当项目事实 | 规则与项目实际不符 | 只写实际路径与例外，官方树留模块 |
| 把经验阈值写成强制 | 规则无依据、无法裁决 | 标经验值，默认 `[建议]` |
| 把架构风格名当目录合规 | 声明整洁/DDD 但依赖照旧 | 检查架构测试、独立项目或容器边界 |
| 把定向测试当省测试 | 关键层漏跑，缺陷逃逸 | 按变更类型与需求风险定级，留选择集与跳层理由 |
| 把风格当替代关系 | 过度改造或混用 | 先定第一层切分与依赖方向，再组合 |
| 忽略用户明确需求 | 生成的 Skill 不被采用 | 用户需求单列并记录取舍 |
| 把 i18n 当独立模块重复读 | 入口重复，规则漂移 | 从前端入口的国际化分组选三册 |
| 把双仓库当单远端 | 只按 `origin` 与主干选册，漏掉公开范围与发行提取 | 先确认公开度是否为双仓库，再读 `dual-repository.md` |
| 只读组件册，漏样式与国际化 | 主题、文案与布局规则缺失 | 先定画像，再按前端选择表取分册 |
| 把 L3 厂商规范当官方 | 与现有工具链冲突，争议无法裁决 | 标来源层级，按项目工具链择一 |
| 把语言风格当跨语言通用 | 把 Tab、全大写常量或异常模型搬错语言 | 跨语言只用 U 公约，语言写法读语言分册 |

## 10. 与其他参考的分工

| 文件 | 管什么 |
|---|---|
| `routing.md` | 类型、三层顺序、首轮模块、路由卡与提问顺序 |
| `necessity-gate.md` | 该不该做成 Skill、换哪个载体 |
| `ownership.md` | 决定归哪个 Skill、如何拆分合并 |
| `seams.md` | 决定归哪个模块、交叉面如何写、未来模块如何承接 |
| `collection.md` | 多个 Skill 如何组合、台账、共享事实与一致性 |
| 本页 | 模块内选哪些规范、如何压成项目规则 |
| `authoring.md` | 单份 Skill 的元数据、正文与标注写法 |
| `acceptance.md` | 选型、标注与行为如何验收 |
