---
name: skill-fuser
description: >
  当用户要把一份通用 SKILL（含其 references 子域）落到某个具体项目、判断保持单 Skill 还是拆成多个，或把现成技能改造成项目专属技能时使用；读取通用 SKILL 全文与目标项目的目录、配置、规则文件、既有 Skills 与协作痕迹，交付事实与冲突清单、按可观察判据给出的单/多 Skill 建议、经确认的 SKILL.md 写入与验收报告；不适用于从零编写或评审单个 SKILL（用 skill-development）、规划项目技能集（用 project-skills-init）、维护规则文件（用 project-rules-generator）、安装或管理现成技能（用 skills-cli）。
  Use when the user wants to adapt a generic skill to one concrete project, decide single vs. split structure, or turn an off-the-shelf skill into a project-specific one; read the generic skill plus the target project's layout, config, rule files, existing skills, and git traces; deliver facts with conflicts, a criteria-based single-or-split recommendation, confirmed writes, and an acceptance report. Do NOT use for authoring or reviewing one skill (use skill-development), planning a project skill set (use project-skills-init), maintaining rule files (use project-rules-generator), or installing existing skills (use skills-cli).
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
license: MIT
---

# 通用 SKILL 项目融合

把一份通用 SKILL 变成目标项目能直接执行的专属 SKILL：先取证，再按判据决定保留、改写、裁剪、新增与单 Skill 或多 Skill，方案经确认后才落盘。只写 Skill 文件、资产与索引，不碰业务代码、工具链、CI 与规则文件，不提交。

## 触发与前置检查

- 触发：用户给出通用 SKILL 与目标项目，要求融合、定制或拆分；或要求判断该保持单 Skill 还是拆开。
- 前置：通用 SKILL 可读；目标项目根可读；写入位置按目标项目既有约定（`skills/<category>/`、`.agents/skills/`、`.claude/skills/`），不确定只问 1 题。
- 缺失时：缺目标项目根或通用 SKILL 时停下问 1 题，不猜路径，不在仓库外写入；目标项目不可写时只出方案与文件清单。
- 边界：不覆盖已有定制内容，不整篇套模板；删除或重命名既有 Skill 目录前先问；不改业务代码、规则文件与 CI。
- 提问：先取证再问，每轮 1–3 问，每题给 2–4 个选项、一个推荐与默认；P0 未答复不写文件。

## 阶段与门禁

| 阶段 | 读 | 产出 | 通过条件 |
|---|---|---|---|
| 0 侦察 | `references/scouting.md` | 事实表、冲突清单、可定制槽位 | 每个槽位有来源或标 `[待确认]`；未做全仓扫描 |
| 1 融合主张 | `references/fit.md`、`assets/FUSE-PLAN.md` | 保留/改写/裁剪/新增表、单 Skill 或拆分结论与判据、待确认问题 | 每条主张可追到事实或用户答复；结论有命中判据；待确认项已列出 |
| 2 澄清与确认（确认点 1） | `references/questions.md` | 每轮 1–3 问与答复、假设、用户确认的方案 | 只问阻塞项；P0 有明确答复或用户授权自行决定；方案与拆分已确认 |
| 3 落盘 | `references/writing.md` | SKILL.md 与按需的 references、assets、变更说明 | 零残留占位符；覆盖前读过现状并保留人工段落；冲突已裁决 |
| 4 验收（确认点 2） | `references/verification.md`、`assets/ACCEPTANCE.md` | 验收报告、未验证与待建立清单 | L0 全过；触发语料通过；索引与双语已同步；用户核对 |

阶段 2 结束时把整体方案在对话中给出并等待确认；用户明确说直接改时，按推荐继续，并在方案确认单记假设与待确认项。

## 交接物

- 0 → 1：事实表（事实、来源、状态、影响）、冲突登记、可定制槽位清单。
- 1 → 2：已填的方案确认单，含四种主张、单或拆结论与命中判据、待确认问题。
- 2 → 3：用户确认的方案、答复记录与假设，标明哪些按默认执行、哪些仍待确认。
- 3 → 4：文件清单、每份改动点、裁剪项与理由。
- 结束：验收报告、未验证项与原因、待建立清单。

## 失败恢复

| 情况 | 动作 |
|---|---|
| 通用规范与项目规则冲突且用户未裁决 | 只写 `[建议]` 或 `[待确认]`，列双方与影响，冲突项不落盘 |
| P0 问题被拒答或不答复 | 停在阶段 2，不写文件；不把空答复当授权 |
| 目标项目不可写或不是 Git 仓库 | 不换位置；不可写只交付方案与文件清单，无协作痕迹记「无」 |
| 已有同名或同类 Skill | 读现状后合并增强或补差异并互相排除；重命名、退役先问 |
| 用户一次给出多个通用 SKILL | 逐个按本流程处理；事实表与方案确认单按技能分组，不合并成一次提问 |
| 通用 SKILL 无 references 子域 | 按单文件融合，子域清单记为「无」，不虚构拆分 |
| 拆分后无法写出互斥 description | 退回阶段 1 重判是否保持单 Skill |
| 写入后发现文件被人工改过 | 重读差异，保留人工段落，重核受影响规则后报告 |
| 校验脚本或环境不可用 | 逐项人工检查并记「环境受限未验证」，不伪造通过 |
| 用户否定范围或写法 | 范围回阶段 1，写法回阶段 3，重跑对应门禁 |

## 下一步唯一

阶段 0 未完成不得出方案；确认点 1（阶段 2 结束）未过不得写文件；确认点 2 未过不得宣布完成；验收完成即结束，不自动提交。

## 按需读取

| 何时读 | 文件 |
|---|---|
| 阶段 0 读项目、判事实与冲突、查既有 Skill | `references/scouting.md` |
| 阶段 1 判保留改写裁剪新增、单 Skill 或拆分、拆后边界 | `references/fit.md` |
| 阶段 2 组织提问、分级、处理答复 | `references/questions.md` |
| 阶段 3 写文件、替换槽位、控制预算与覆盖 | `references/writing.md` |
| 阶段 4 跑检查、出验收报告 | `references/verification.md` |
| 阶段 1 填方案确认单 | `assets/FUSE-PLAN.md` |
| 阶段 4 填验收报告 | `assets/ACCEPTANCE.md` |

## Gotchas

- 不看项目文件就发问卷：先侦察再问，能取证的不问。
- 把拆分结论建立在「复杂度」「团队模式」这类描述上：用命中判据替代，写不出判据就保持单 Skill。
- 把通用示例当项目约定：无来源的路径、命令、阈值只能标 `[推断]` 或 `[待确认]`。
- 把通用文案整段搬进入口：裁剪不适用子域，槽位换成真实值，细节留在 references。
- 用模板整篇覆盖已有 SKILL：先读现状，只改对应层，保留人工段落并说明理由。
- 拆分后 description 互相抢触发：双向写 `Do NOT use` 并在职责表登记主责。
- 把建议写成硬规范：项目未表态的规则不写「必须」，机制能强制的交给 linter 或 CI。
- 用行数或感觉代替预算验收：入口按 5000 非空白字符核，类型章节按必填项核。
- 漏同步索引与双语：写完在同一轮更新索引行与英文版。

## 完成契约

- [ ] 事实表每条有来源或 `[待确认]`，冲突逐条登记
- [ ] 单 Skill 或拆分结论有命中判据，裁剪项有理由
- [ ] 方案已确认；覆盖前读过现状，人工段落保留
- [ ] 无 `<your-…>`、TODO、示例域名与通用占位命令
- [ ] 每个 SKILL.md 的 `name` 与目录同名，入口 ≤5000 非空白字符，LF
- [ ] 与 AGENTS.md、CLAUDE.md 及既有 Skill 的重复与冲突已处置
- [ ] 索引与双语已同步；`name` 变更时引用一并更新
- [ ] 验收报告状态真实，未验证项写明缺什么
- [ ] 未改业务代码、规则文件与 CI，未提交
