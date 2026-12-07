---
name: project-skills-init
description: >
  当用户要建立、补齐或重整整套项目级 Agent Skills 时使用；覆盖无代码、有代码与混合项目的类型判定、三层证据与路由卡，按证据分级与必要性闸门筛出必须成 Skill 的领域，按画像从领域规范模块裁剪适用规范，生成 SKILL.md、.agents/skills/SKILLS-INDEX.md 路由索引与验收报告；不适用于按领域更新单个已有项目技能（用对应的 `*-skill-update`）、编写单个指定技能（用 skill-development）、把通用技能融合进项目（用 skill-fuser）、只维护 AGENTS.md 或 CLAUDE.md（用 project-rules-generator）、安装管理现成技能（用 skills-cli）。
  Use when a user wants to bootstrap, complete, or reconcile a whole project skill set; classify project type and read purpose, shape, and collaboration into a route card, grade evidence and apply a necessity gate to decide which domains must become skills, then adapt norms from domain modules and produce SKILL.md files, an index at .agents/skills/SKILLS-INDEX.md, and an acceptance report. Do NOT use for updating one existing skill by domain (use the matching `*-skill-update`), authoring one named skill, fusing a generic skill into a project, maintaining only AGENTS.md/CLAUDE.md, or installing existing skills.
---

# 项目 Skills 初始化

把项目的真实约定固化成一组可独立触发的项目 Skill，而不是按领域清单批量生成。

## 触发与前置检查

- 触发：新项目立项、存量项目补规则、项目文档转 Agent 技能、已有 Skill 集合重整。
- 类型：先判无代码、有代码或混合；判不了只问一题，不按默认深扫。
- 前置：目标项目根可读；Skill、索引与报告写在 `<项目根>/.agents/skills/`，不存在时创建；本地不跟踪只在确认点 1 授权后写 `git rev-parse --git-path info/exclude` 指向的文件，其余不写。
- 缺失时：目标根不明确或不可写，停下询问用户，不换位置、不写到仓库外。
- 提问：先读后问，只问阻塞类型、模块、档位或验收的问题，一次 1–3 个，每题给 2–4 个选项与推荐；能判定的不问，其余列待确认；有模块问题流时按轮次推进，答复记入决策记录。
- 边界：不改业务代码、工具链、CI、AGENTS.md、CLAUDE.md 或 `.gitignore`；不提交、不推送；只追加本地 exclude，不删既有行；删除或重命名既有 Skill 前先问。

## 阶段与门禁

除 `assets/` 外，下表路径均在 `references/` 下。

| 阶段 | 读 | 产出 | 通过条件 |
|---|---|---|---|
| 0 类型判定 | `routing.md` §1–§2、`scouting.md` §1 | 类型（T0/T1/T2）、成熟度、阅读路径 | 两类证据；混合逐子项目；判不了只问 1 题 |
| 1 项目侦察 | `routing.md` §3–§5、`scouting.md` | 路由卡、事实表、证据分级 | 有代码三层有结论或待确认；无代码走轻量；未全仓扫描 |
| 2 选域与职责（确认点 1） | `routing.md` §5–§7、`domain-catalog.md`、`adaptation.md`、`necessity-gate.md`、`ownership.md`、`seams.md`、命中域 `questions.md` | 画像、问答、首轮模块、推荐方案、职责矩阵、规范选型表与本地不跟踪清单 | 已知已适配；未知只问阻塞项；每候选域有信号与入口；用户确认方案、矩阵、本地清单与写入授权 |
| 3 样板 | `authoring.md`、`assets/project-skill.md`、`assets/SKILLS-INDEX.md` | 一份样板 SKILL.md 与索引初稿 | 过 L0（索引含样板）；3 正 3 负自检；规则有证据或采纳记录 |
| 4 生成与索引 | `collection.md`、`assets/SKILLS-INDEX.md` | 其余 SKILL.md、补全的 SKILLS-INDEX.md、决定台账与本地 exclude 追加结果 | 每份过 L0；正文自包含；决定单主责；索引覆盖三类；本地写入已核对 |
| 5 验收（确认点 2） | `acceptance.md`、`assets/ACCEPTANCE.md` | 集合根的 ACCEPTANCE.md、修复记录 | L0、L1 全过；L2 按场景；证据真实；用户核对 |

阶段 3 的样板在对话中展示，不单独等待确认；用户主动叫停时先修正样板，再继续。

## 交接物

- 1 到 2：路由卡（类型、三层摘要、已知与未知、首轮入口、不读清单）、事实表（事实、范围、证据、冲突）、证据分级。
- 2 到 3：推荐方案（建、合并、不建、待建立）、职责矩阵、规范选型表、决定台账草稿、分轮答复、确认点 1 答复与本地不跟踪清单。
- 3 到 4：样板路径、索引初稿、写法基准与台账写法。
- 4 到 5：文件清单、索引与台账、生成物 L0 自检结果。
- 结束：集合根的 ACCEPTANCE.md、待建立与未启用清单。

## 失败恢复

| 情况 | 动作 |
|---|---|
| 证据不足或冲突未决 | 列待确认，阻塞该领域，其余继续；不得写成 `[强制]` |
| 模块规范与现状冲突 | 列双方、影响与裁决人；未裁决只写 `[建议]` 或 `[待确认]` |
| 矩阵出现重复决定 | 合并或重划职责；不动已有文件 |
| 模块边界或候选冲突 | 按 `references/seams.md` 主责裁决；合并或指定主责并登记复述 |
| 类型判不了、无代码要代码规则或三层跳读 | 只问一题；不开发只建文档与范围；回 `routing.md` §3 重做并记录读集 |
| 样板不过门禁 | 回 `authoring.md` 修样板，不扩展其余 |
| 写前发现文件被改 | 重读差异，保留人工段落，重核受影响规则 |
| 命令、环境或 `info/exclude` 不可用 | 记「环境受限未验证」，不伪造通过；不回退到 `.gitignore` |
| 本地排除路径已跟踪或误伤共享文件 | 阻断并报告，不自动移出索引；回 `domains/git/local-excludes.md` §5 |
| 用户否定范围或写法 | 范围回阶段 2，写法回阶段 3 |
| 请求删除或重命名既有 Skill | 先问用户，未答复不处理 |
| `.agents/skills` 不可写 | 中止并报告，不擅自换位置 |

## 下一步唯一

阶段 0 类型未定不得侦察；阶段 k 的门禁通过后只能进入 k+1；确认点 1 未完成不得写文件；阶段 5 完成即结束，不自动提交。

## 按需读取

下表路径均在 `references/` 下。

| 何时读 | 文件 |
|---|---|
| 阶段 0 判类型、定三层阅读路径 | `routing.md` |
| 阶段 1 判成熟度、证据分级、事实边界、真实链路、重跑 | `scouting.md` |
| 阶段 2 定画像、提问、推荐与首轮分册 | `routing.md` §5–§7 |
| 阶段 2 按信号补漏候选域 | `domain-catalog.md` |
| 阶段 2 或 4 配置本地不跟踪、判断共享与个人 | `domains/git/local-excludes.md` |
| 选域后判断建不建、归谁、如何拆分与处理交叉 | `necessity-gate.md`、`ownership.md`、`seams.md` |
| 多 Skill 组合、决定台账、共享事实与一致性 | `collection.md` |
| 从领域模块中选规范、核证据、压缩成项目规则 | `adaptation.md` |
| 写单份 Skill 的元数据、正文与完成条件 | `authoring.md` |
| 验收与报告 | `acceptance.md` |
| 重跑、对齐上次版本、处理并发修改 | `reconcile.md` |
| 领域入口 | 需求 `domains/scope/index.md`、目录 `domains/structure/index.md`、代码 `domains/code-style/index.md`、测试 `domains/testing/index.md`、Git `domains/git/index.md`、审查 `domains/review/index.md`、文档 `domains/docs/index.md`、前端（含国际化）`domains/frontend/index.md`、后端 `domains/backend/index.md`、运维 `domains/operations/index.md`；目录形式的模块先读 index，再按画像读分册 |
| 领域模块分轮提问 | 各模块 `domains/<模块>/questions.md`，只读命中领域 |
| 语言分册 | 从 `domains/code-style/index.md` 进入 `domains/code-style/languages/index.md`，只读命中的一种 |

## Gotchas

- 用通用最佳实践代替证据：无 E1/E2 只写 `[建议]` 或待确认。
- 先翻模块再认项目：先类型与三层，后路由。
- 把无代码项目当空代码项目：只读文档、范围与结构，代码域待建立。
- 把三层侦察做成全仓扫描：按停读条件取证，记录读集与未读理由。
- 为凑数量拆分：按决定拆，不按关键词拆。
- 无代码项目写虚构命令：完成条件只写已存在或用户确认要建立的命令，后者标 `[待建立]`。
- 索引只列已启用：漏掉未启用与待建立，重跑无法判断。
- 覆盖人工段落：写前重读，来源不明内容按人工内容保留。
- 把常驻事实写进 Skill：先过必要性闸门，转 AGENTS.md 或 linter。
- 把模块全文当项目 Skill：按画像选 5–12 条，不整段搬运。
- 把每次全量当保险：按改动与风险定级，定向选择留选择集与跳层理由。
- 把官方目录树当项目结构：只写实际路径与例外，强约束需配置证据。
- 把架构风格名当目录规范：风格可叠加；无架构测试、独立包或容器边界只写 `[建议]`。
- 把通用规范或 MUST 直接标 `[强制]`：无 E1/E2 只 `[建议]`；工具强制或用户采纳才写必须。
- 把相邻模块内容搬进来：只写自己的切片，其余按 `seams.md` 用指针。
- 把 i18n 当独立模块：已并入前端；从 `domains/frontend/index.md` 选三册，不维护第二入口。
- 把个人 AI 配置写进 `.gitignore` 或整目录排除 `.agents`：个人路径进 `info/exclude`，项目 Skill 与共享规则保持跟踪。
- 把双仓库当单远端：先读 Git 模块入口的双仓库行。
- 用跨 Skill 指针代替自包含：description 可写排除，正文只写最小条件并登记复述。
- 同一决定写成两份规范：台账登记主责与复述位置，重复即合并或改指针。
- 版本敏感事实不标核验日期：落地参考写日期并在生成前复核。

## 完成契约

- [ ] 类型与三层事实有记录，路由卡可追
- [ ] 推荐方案、矩阵与选型表已确认，未选与待确认有理由
- [ ] 每个启用 Skill 过 L0 与 3 正 3 负自检
- [ ] 每条 `[强制]` 有 E1/E2 或采纳记录；无代码规则可追到文档，未生成代码 Skill
- [ ] 未全量读取模块，选型表说明读哪些分册与理由
- [ ] 每份 Skill 正文自包含，无跨 Skill 指针
- [ ] 决定台账与规则编号一致，复述位置已登记
- [ ] 索引含已启用、未启用、待建立
- [ ] 至少 2 个跨 Skill 任务通过 L1 路由
- [ ] 本地不跟踪清单已确认；写入只追加，已跟踪项未被静默排除
- [ ] ACCEPTANCE.md 状态真实，未验证项写明缺什么
- [ ] 未改业务代码、规则文件，未提交
