---
name: operations-skill-update
description: >
  当用户要更新、完善或纠偏目标项目里已有的运维技能（如 `release-runbook`、`deployment-rules`）时使用；读取现有 SKILL.md、索引与验收记录及项目证据，按更新契约核对证据、分级标注与必要性闸门，给出最小 diff 方案，确认后写入并同步索引与验收；不适用于从零初始化整套技能集（用 project-skills-init）、通用技能融合（用 skill-fuser）、通用 SKILL 编写（用 skill-development）、规则文件维护（用 project-rules-generator）、安装管理现成技能（用 skills-cli），也不适用于其它领域技能更新。
  Use when the user wants to update, complete, or correct an existing operations skill in a target project (such as `release-runbook` or `deployment-rules`); read the current SKILL.md, index and acceptance records, and project evidence; check evidence, labels, and the necessity gate, then propose a minimal-diff plan; write after confirmation and sync the index and acceptance record. Do NOT use for bootstrapping a project skill set (project-skills-init), fusing a generic skill (skill-fuser), authoring a generic SKILL (skill-development), maintaining AGENTS.md / CLAUDE.md (project-rules-generator), installing or managing skills (skills-cli), or updating another domain's skill.
---

# 项目运维技能更新

更新目标项目里已有的构建发布与运维技能：先读现状与部署、配置、发布证据，再做差距分析，给出最小 diff，确认后写入，最后按 L0–L2 验收。不新建整套技能集，不改业务代码与规则文件。

## 触发与前置检查

- 触发：用户点名更新、完善、补齐或纠偏某个已有运维技能；或要求按当前部署、配置与发布实际改规则。
- 目标：目标项目根；`.agents/skills/` 中已有的运维技能；索引 `SKILLS-INDEX.md` 与验收 `ACCEPTANCE.md` 可选。
- 前置：目标技能可读；判定为项目自建（description 含项目名、部署命令或项目决定），不是原样安装的通用技能；写入位置在技能目录内。
- 缺失时：没有对应技能、目标根不明确或不可写时停下询问；不新建技能、不换位置、不写到仓库外。
- 边界：不改业务代码、工具链、CI、AGENTS.md、CLAUDE.md 或 `.gitignore`；不提交、不推送；删除或重命名技能前先问。
- 提问：先取证后问；只问阻塞目标、范围、处置或验收的问题，每轮 1–3 个，每题 2–4 个选项与推荐；能判定的不问。

## 阶段与门禁

| 阶段 | 读 | 产出 | 通过条件 |
|---|---|---|---|
| 0 定位 | 本页、目标项目 `.agents/skills/`、索引/验收 | 更新目标清单、现状摘要、边界、写入授权待确认项 | 目标存在且可读；判定为项目自建运维技能；跨域、缺失或通用技能时转出 |
| 1 取证 | `references/update-checks.md` 取证、`references/update-contract.md` §2、`references/questions.md` | 事实表、证据分级、冲突、现有规则清单、人工段落清单 | 每条事实有来源或 `[待确认]`；未全仓扫描；平台设置不可读已记录 |
| 2 差距与方案（确认点 1） | `references/update-checks.md` 覆盖与缺口、`references/update-contract.md` §3–§5 | 处置表、最小 diff、问题与假设、索引/验收改动 | 新增项过必要性闸门；一个决定一个主责；用户确认 |
| 3 写入 | `references/update-contract.md` §6、`assets/UPDATE-PLAN.md` | 更新后的 SKILL.md、索引/验收同步、变更说明 | 无占位符；人工段落保留；L0 过；LF |
| 4 验收（确认点 2） | `references/update-contract.md` §7、`assets/UPDATE-REPORT.md` | 验收报告、未验证与待建立 | L0 按契约判定；目标技能触发 5 正 5 负；受影响规则 L2；用户核对 |

## 交接物

- 0 到 1：目标契约（路径、范围、现状、授权）。
- 1 到 2：事实表、冲突、现有规则清单、人工段落清单。
- 2 到 3：确认的处置表与最小 diff、答复与假设。
- 3 到 4：改动清单、索引/验收同步、L0 结果。
- 结束：更新报告、未验证项与待建立清单。

## 失败恢复

| 情况 | 动作 |
|---|---|
| 无对应运维技能 | 转 `project-skills-init`；不新建 |
| 目标是外部安装的通用技能 | 转 `skill-fuser` 或 `skill-development`；不覆盖 |
| 目标不可写 | 只出方案与文件清单；不换位置 |
| 同一请求跨多个领域 | 逐领域处理，或回 init 整套重跑 |
| 证据冲突 | 列双方、影响与裁决人；未裁决标 `[待确认]` |
| 平台能力不可读 | 标 `[待确认]`，写明缺什么权限或界面；不按本地配置推断 |
| 无索引或验收报告 | 只更新技能；报告说明缺基线；不伪造集合文件 |
| 索引/台账不一致 | 只修受影响行；其余报告 |
| 写前发现文件被改 | 重读差异；保留人工段落；重核受影响规则 |
| 来源不明的人工段落 | 按人工内容保留；列出拟改位置与理由 |
| 用户否定范围或写法 | 范围回阶段 2；写法回阶段 3 |
| 校验脚本不可用 | 人工核对 L0；记「环境受限未验证」 |
| 用户要求删除或重命名技能 | 先问；未答复不处理 |
| 兄弟领域抢同一决定 | 按契约指定主责；另一处只写最小条件 |

## 下一步唯一

阶段 0 未完成不得取证；阶段 k 门禁通过才进 k+1；确认点 1 前不写文件；阶段 4 完成即结束，不自动提交。

## 按需读取

| 何时读 | 文件 |
|---|---|
| 阶段 1 到 4 的证据分级、处置、职责、写入与验收 | `references/update-contract.md` |
| 阶段 1 到 2 的运维取证、覆盖清单、缺口与过度 | `references/update-checks.md` |
| 阶段 2 的运行形态与环境、依赖与供应链、迁移发布与可观测提问 | `references/questions.md` |
| 阶段 2 填方案确认单 | `assets/UPDATE-PLAN.md` |
| 阶段 4 填验收报告 | `assets/UPDATE-REPORT.md` |

## Gotchas

- 把云厂商最佳实践当项目事实：规则与部署不符；只写可观察配置与证据。
- 把平台能力当永久事实：平台改版即失效；标核验日期，生成前复核。
- 把发布流程写进后端技能：与 operations 双重维护；流程归运维，后端口径用指针。
- 在技能里写生产密钥或内网地址：泄露风险；只写键名、来源与注入方式。
- 把回滚写成「重新部署旧版」：数据不兼容时失败；分开验证应用回滚与数据回退。
- 把经验容量阈值当硬门槛：无依据；标经验值，按实测调整。
- 把发布 tag、分支与平台权限写进本域：抢 git 的职责；只写发布执行与回滚。
- 在技能里承诺「已演练」：只核对定义，不假装执行；未演练写待验证。
- 用跨技能指针代替自包含：正文只写最小条件，复述登记台账。
- 覆盖人工段落：写前重读，来源不明内容按人工内容保留。

## 完成契约

- [ ] 目标运维技能与范围有记录，跨域、缺失或通用技能已转出
- [ ] 事实与冲突有来源或 `[待确认]`；平台设置不可读已记录
- [ ] 每条 `[强制]` 有 E1/E2 或用户采纳记录
- [ ] 处置逐项有理由；删除已获用户同意
- [ ] 一个决定一个主责；复述只写最小条件
- [ ] 正文自包含，无跨技能指针
- [ ] 索引、台账与验收已同步，或已说明缺失
- [ ] L0 按契约判定、L1、受影响 L2 通过；未验证项写明缺什么
- [ ] 未改业务代码、规则文件、CI，未提交
- [ ] 更新报告与用户确认完成
