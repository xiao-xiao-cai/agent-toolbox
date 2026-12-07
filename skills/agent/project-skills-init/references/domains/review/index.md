# 代码审查（模块入口）

读入时机：命中评审模板、审查记录、分级标准、设计评审、接口评审、发布评审或 AI 评审时。

本模块是评审方法全集，不是项目规则。先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条。

## 先选分册（基础两册 = `evidence-and-severity`、`code-review`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有有 PR 的项目 | 基础两册 | `design-and-api-review` | 发布评审 |
| 小团队、单人维护 | 基础两册 | — | 设计、发布 |
| 多团队、外部贡献者 | 基础两册 + `design-and-api-review` | `release-review` | — |
| 有对外接口或架构变更 | 基础两册 + `design-and-api-review` | `release-review` | — |
| 有正式发布或上线审批 | 基础两册 + `release-review` | `design-and-api-review` | — |
| 使用 AI 辅助评审 | `evidence-and-severity` + `code-review` | — | 设计、发布 |
| 空项目、只有设计文档 | `design-and-api-review` + `evidence-and-severity` | — | 代码、发布 |
| 强合规、受监管 | 基础两册 + `release-review` | `design-and-api-review` | — |

## 管什么、不管什么

管：评审范围与深度、可复现证据、严重度与阻塞、评论写法、设计评审、接口评审的动作、代码评审维度、发布评审的 go/no-go、AI 评审的边界与复核。

不管：创建、更新、合并 PR 与平台权限归 `../git/index.md`；接口规则、错误码、版本兼容归 `../backend/index.md`；测试方法、覆盖率与 CI 归 `../testing/index.md`；发布执行、回滚与迁移归 `../operations/index.md`；读者文档归 `../docs/index.md`；语言写法归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`；业务范围归 `../scope/index.md`。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 需求与验收 | 已批准范围、验收标准 | issue、需求文档、验收用例 |
| diff 基线 | 目标分支、上次评审、生成物 | PR 记录、提交范围 |
| 入口与调用方 | 改变的入口、真实调用方 | 路由、导出、调用点 |
| 契约与数据 | 字段、默认值、错误、旧数据 | 契约文件、迁移、fixture |
| 测试 | 新增/修改用例、失败证据 | diff、CI 日志、覆盖率报告 |
| 安全 | 输入、权限、密钥、日志 | 中间件、策略、配置 |
| 运行影响 | 容量、超时、回滚 | 配置、监控、发布单 |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 3 轮推进，每轮 1–3 个。
1. 写画像：团队规模、贡献方式、接口与发布、合规、AI 评审、存量状态。
2. 按上表选分册；简单项目 1–2 个，多团队或强合规通常 3–4 个。
3. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`；评审深度与阻塞级别由维护者确认。
4. 压缩成 5–12 条；评审条目引用规则来源，不复制规则全文。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [evidence-and-severity.md](evidence-and-severity.md) | 定评审范围、证据、严重度、阻塞与评论时 |
| [design-and-api-review.md](design-and-api-review.md) | 做设计评审、接口评审、架构变更评审时 |
| [code-review.md](code-review.md) | 评审正确性、安全、可维护性、测试充分性时 |
| [release-review.md](release-review.md) | 做发布 go/no-go、迁移与回滚评审时 |

## 建 Skill 判定

- 只有一两句「PR 至少一人批准」：写进 AGENTS.md 或分支保护，不建 Skill。
- 有分级标准、设计评审、接口评审、发布评审或 AI 评审要求，且误判代价高：建 Skill；把证据要求与阻塞级别写进完成条件。
- 只有评审模板、没有分级与证据要求：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把评审清单当规则全文 | 两处维护、口径漂移 | 清单只引用规则来源 |
| 所有问题都标阻塞 | 评审失去优先级 | 按影响与可达性分级 |
| 只读 diff，不读调用方 | 漏掉兼容性与越权 | 追真实调用方与旧数据 |
| 用风格偏好阻塞 | 团队绕过评审 | 风格交给 formatter |
| 把 AI 结论当批准 | 漏判与责任不清 | AI 只做初筛，人做最终判断 |
| 评审范围无限扩大 | PR 长期不合入 | 本次范围与既有问题分开 |

## 来源与核验

整理自 Google Engineering Practices 的代码评审指南、Conventional Comments、OWASP Code Review Guide、OpenSSF 与 SLSA 的评审要求，以及 2026-12-06 版后端开发规范调研稿的实践检查清单。评审工具与平台能力以分册「落地参考」的核验日期为准；严重度划分与评审时长标「经验值（非标准）」；社区做法标「惯例」。
