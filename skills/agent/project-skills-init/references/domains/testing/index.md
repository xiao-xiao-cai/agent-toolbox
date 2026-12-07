# 测试与验证（模块入口）

读入时机：命中测试框架、CI 测试步骤、fixtures、契约测试、端到端测试、覆盖率、改动分级或 flaky 治理时。

本模块是测试方法全集，不是项目规则。先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条。

## 先选分册（基础两册 = `strategy-and-layers`、`unit-and-integration`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有有测试的项目 | 基础两册 | `coverage-and-quality` | 契约、E2E、CI |
| 有 PR 或 CI、要定每次跑什么、何时全量 | 基础两册 + `test-levels-and-selection` | `ci-and-gates` | — |
| 有验收项、需求优先级或高风险变更 | `test-levels-and-selection` + `strategy-and-layers` | `ci-and-gates` | — |
| 单应用、单语言 | 基础两册 | `coverage-and-quality` | 契约、E2E |
| 对外 API、多消费者、跨端 | 基础两册 + `contract-and-e2e` | `data-and-fixtures` | — |
| 有数据库、消息或迁移 | 基础两册 + `data-and-fixtures` | `contract-and-e2e` | — |
| 有浏览器主链或移动端 | 基础两册 + `contract-and-e2e` | `data-and-fixtures` | — |
| 要设 CI 测试门禁 | 基础两册 + `ci-and-gates` | `coverage-and-quality` | — |
| 存量测试慢、flaky 多 | 基础两册 + `coverage-and-quality` | `ci-and-gates` | — |
| 测试刚起步、空项目 | `strategy-and-layers` | `ci-and-gates` | 其余进待建立 |
| 库或 SDK | 基础两册 + `contract-and-e2e` | `data-and-fixtures` | E2E 浏览器 |

## 管什么、不管什么

管：风险分级、测试层级与边界、分级测试、变更类型与需求风险、强制全量条件、选择置信度、单元与集成测试的隔离、真实依赖与替身、契约测试、端到端测试、测试数据与 fixture、覆盖率口径、测试坏味道、flaky 治理、CI 测试选择与门禁、测试报告与证据。

不管：后端必须验证哪些行为归 `../backend/backend-verification.md`；前端可访问性与交互归 `../frontend/index.md`；测试目录、命名与运行器位置归 `../structure/cross-cutting-assets.md`；评审流程与阻塞级别归 `../review/index.md`；发布与灰度归 `../operations/index.md`；语言测试框架写法归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`；变更影响面与验收标准归 `../scope/index.md` 与各领域模块；分级方法与全量条件归本模块，流水线平台能力归运维模块。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 测试入口 | 脚本、工作目录、过滤参数 | 包清单、Makefile、任务配置 |
| 分级 | 变更类型、默认级别、全量触发、选择依据 | diff、CI 配置、依赖图 |
| 需求风险 | 验收项、优先级、用户可见范围 | 验收清单、范围记录 |
| 运行器 | 框架、配置、发现规则、并行 | `pytest.ini`、`vitest.config`、Surefire、`go test` |
| 层级 | 单测/集成/契约/E2E 的边界 | 目录、标记、CI 步骤 |
| 隔离 | 数据库、消息、外部 HTTP 的替身 | Testcontainers、fixture、mock 配置 |
| 数据 | fixture、工厂、清理、PII | 测试数据目录、seed 脚本 |
| 契约 | 消费者/提供者、兼容性工具 | Pact、oasdiff、buf breaking |
| 覆盖率 | 口径、排除项、diff 覆盖 | 覆盖率配置、CI 报告 |
| flaky | 重跑、隔离、quarantine | CI 历史、重试配置 |
| 门禁 | 必需检查、并行、缓存 | 工作流、分支保护 |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 4 轮推进，每轮 1–3 个。
1. 写画像：项目形态、风险、外部消费者、数据库与消息、CI 能力、变更类型、默认级别、全量条件、存量状态。
2. 按上表选分册；有 PR 反馈或全量成本问题时先读 `test-levels-and-selection`，简单项目 2–3 个，对外 API 或多服务通常 5–7 个。
3. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`；命令只写已核对存在的。
4. 压缩成 5–12 条；把「测什么」归领域模块，「怎么测」归本模块。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [strategy-and-layers.md](strategy-and-layers.md) | 定测试层级、风险分级、什么在哪层测时 |
| [test-levels-and-selection.md](test-levels-and-selection.md) | 定默认级别、强制全量、需求映射与选择置信度时 |
| [unit-and-integration.md](unit-and-integration.md) | 定隔离、真实依赖、替身边界时 |
| [contract-and-e2e.md](contract-and-e2e.md) | 做契约测试、兼容性检查、浏览器主链时 |
| [data-and-fixtures.md](data-and-fixtures.md) | 定 fixture、工厂、清理、PII 时 |
| [coverage-and-quality.md](coverage-and-quality.md) | 定覆盖率口径、测试坏味道、flaky 治理时 |
| [ci-and-gates.md](ci-and-gates.md) | 定测试选择、并行、缓存、必需检查时 |

## 建 Skill 判定

- 只有一两句「跑 `pnpm test`」「PR 必须过测试」：写进 AGENTS.md，不建 Skill。
- 有分级、强制全量、需求映射或选择证据，且误判代价高：建 Skill；把默认级别、全量条件与选择集写进完成条件。
- 只有「每次全量」或「按目录选测试」、没有分级依据：列为待建立，不生成空壳规则。
- 多消费者契约、数据库隔离、E2E 主链、flaky 治理或 CI 门禁，且误判代价高：建 Skill；把命令、过滤参数与通过信号写进完成条件。
- 只有测试框架选型、没有实际用例：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 用覆盖率数字代替风险判断 | 关键路径没测到 | 关键路径加 diff 覆盖，标经验值 |
| 用内存 mock 证明数据库行为 | 约束与事务未被验证 | 隔离数据库集成测试 |
| 把测试目录写进本模块 | 与 structure 双重维护 | 位置归 structure，本模块只写方法 |
| 把后端行为列表抄进来 | 与 backend 双重维护 | 行为归 backend，本模块只写验证方法 |
| 命令写未核对过的脚本 | 执行即失败 | 只写已存在命令，其余待建立 |
| 每次 PR 全量 | 反馈慢、资源贵，团队绕过 | 默认定向，主干与定时兜底 |
| 只按目录选测试 | 公共库下游漏跑 | 按依赖图或模块映射 |
| 定向选择无证据 | 漏跑无法发现 | 输出选择集与跳层理由 |
| 全量清单散落多处 | 口径漂移、漏项 | 强制全量只在新册维护 |
| 把 E2E 当主要回归手段 | 慢、脆、定位难 | 主链少量 E2E，其余下沉 |

## 来源与核验

整理自 pytest、Vitest、JUnit 5、Go testing、Testcontainers、Pact、OpenAPI 兼容性工具、Google Testing Blog 与《Software Engineering at Google》公开材料，以及 2026-12-06 版后端开发规范调研稿的测试与质量门禁章节。风险驱动测试、测试影响分析与受影响目标选择参考 Bazel、Nx、Turborepo、pytest-testmon、Jest 与 Vitest 的公开文档；框架行为与命令以分册「落地参考」的核验日期为准；覆盖率阈值、测试比例、时间预算与命中率门槛标「经验值（非标准）」；社区做法标「惯例」。
