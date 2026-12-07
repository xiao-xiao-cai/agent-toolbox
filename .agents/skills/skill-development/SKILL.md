---
name: skill-development
description: >
  当用户要求创建、重设计、评审或修复 Agent Skill / SKILL.md，改进 description 或触发，或把文档、SOP、反复流程蒸馏成可复用技能时使用；按八类逐层判定，调用对应的 description 提示词、正文模板与验收门槛；信息不足时只问 1–3 个带推荐项的问题，能从材料判定的不问；不适用于安装/管理现成技能、执行或解释现成技能的业务任务、开发 MCP、编辑 AGENTS.md / CLAUDE.md、把通用技能融合进项目，或初始化整个项目技能集。
  Use when the user asks to create, redesign, audit, or fix an Agent Skill / SKILL.md, improve its description or triggers, or turn documentation, SOPs, or repeated workflows into a reusable skill; route through eight types and apply the matching description prompt, body template, and quality gates, asking 1–3 focused questions only when evidence is missing. Do NOT use for installing or managing existing skills, executing or explaining an existing skill's business task, building an MCP server, editing AGENTS.md / CLAUDE.md, fusing a generic skill into a project, or initializing a project skill collection.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
license: MIT
---

# Skill Development

按 D0–D10 逐点推进；每个决策点只读当前需要的资料，不要一次读完。

## 运行约定

- 先取证后提问：能从用户原话、现有 SKILL、目标项目文件判定的，不提问。
- 一次只推进一个决策点；缺信息时按 Q 层生成 1–3 个问题，每题给 2–4 个选项、推荐项/依据和默认值。P0（载体/类型、目标/对象、边界、成功、风险）等答复；P1（期望/路径/默认值/严格度/示例深度）可带假设继续；P2（篇幅/措辞）留到验收。
- 用户授权自行决定/直接做/直接写时，用推荐项继续，不反复确认；假设写进 Blueprint。
- 维护 Blueprint（可先在对话里草稿，不落盘）；写文件前给用户确认；未确认不写（用户明确说“直接写”除外）。
- 不一次性加载全部 references；当前类型只读一张类型卡。
- 只改目标 Skill 目录；覆盖现有文件前先读、保留有效内容并说明变更理由。
- 指令用祈使句；不写第二人称，也不写第三人称自称；指提需求的人写“用户”。
- 入口 ≤5000 非空白字符；超限先移细节，不加长入口。

## Q 提问层

Q 是横切层，不是固定问卷：每个 D 点缺信息时才触发，先取证，再只问当前 D 点阻塞的 1–3 个问题。种子见 `references/question-guide.md`，按路由/类型取用并改写，不要照读。

| Q | 时机 | 只问什么 | 输出 |
|---|---|---|---|
| Q0 | 入口确定后 | 目标、对象、边界、成功、期望、风险、路径 | 任务卡 |
| Q1 | D1–D3 | 载体疑点、交付物、主类型 | 决策 |
| Q2 | D4–D5 | 失败模式、结构/预算 | 决策 |
| Q3 | D6–D7 | 触发语料、正文缺口 | 草案 |
| Q4 | D8 | 验收标准/样本 | 验收 |

- Q0 不按字段逐问：能取证/推断的先填，剩余合并成 2–3 问；路径可由仓库约定推断时不单独问，只有调整分类结构/分类名才按 Ask First 提问。
- P0 的默认值只在用户授权自行决定/直接做/直接写时生效；宿主空跳过不算授权，P0 仍等待。
- 载体/类型在 Q1/D1–D3 才是 P0，不在 Q0 提前问。

## 任务入口

| 入口 | 识别信号 | 流程 |
|---|---|---|
| A 新建 | 从零写 Skill；有任务/材料 | Q0→D1→D7→Blueprint→写→D8→D9 |
| B 修订 | 已有 SKILL.md；要改准/补规则/改描述 | 读现状→Q0→定位层（类型/描述/正文/结构）→对应 D 点→最小补丁→D8→索引 |
| C 评估 | 只要求评审/找问题 | Q0→D8 全量→报告；未要求不改写 |
| D 触发诊断 | 漏触发/误触发/选中不执行 | 读现状→Q0→`description-guide.md`「触发诊断」→D6/D7→复测 |
| E 资料蒸馏 | 文档/SOP/笔记→Skill | Q0→`decision-guide.md`「E 资料蒸馏」范围门→D1→D7→D8 |

## 决策点地图

| D | 判定问题 | 输出 | 读取 |
|---|---|---|---|
| D0 | 新建、修订、评估、触发诊断，还是资料蒸馏？ | 任务入口 A–E；目标/材料；Q0 任务卡 | 本页任务入口 |
| D1 | 该不该做成 Skill？还是 AGENTS.md、linter/hook、MCP、prompt、slash command？ | 载体判定 + 理由 | `decision-guide.md`「D1 载体判定」 |
| D2 | 交付的是判断、动作、产物，还是一条红线？ | 交付物类别 | `decision-guide.md`「D2 交付物判定」 |
| D3 | 八类中哪一类是主类型？是否需要子型或约束层？ | 类型/子型/组合 | `decision-guide.md`「D3 类型判定」+ 对应类型卡 |
| D4 | 主失败模式是什么？自由度多高？需要哪些结构件？ | 失败模式/自由度/结构件 | `decision-guide.md`「D4 失败模式与形式」 |
| D5 | 单文件还是带 references/scripts/assets？入口预算多少？ | 目录形态 A–F + 文件清单 | `writing-guide.md`「D5 结构形态」 |
| D6 | `description` 如何在只看元数据时选对？ | description 草案 + 触发语料 | `description-guide.md` + 当前类型卡「Description 提示词」 |
| D7 | 正文按什么骨架写？哪些规则必须留在入口？ | 正文大纲/模板 | `writing-guide.md`「D7 正文构建」+ 当前类型卡「正文模板」 |
| D8 | 结构、触发、行为、回归是否达标？ | 验收报告/修复路由 | `verification-guide.md` |
| D9 | 落到哪个路径？索引和双语 README 是否同步？ | 文件落盘 + 索引 diff | 本页「落盘检查」 |
| D10 | 后续如何修订、回归、退役？ | 维护记录 | `verification-guide.md`「D10 维护与退役」 |

## Skill 编写规范

完整硬约束见 `references/authoring-standard.md`；每次创建/修订先读。

- 载体：只有按需、可复用、跨会话稳定的流程才做成 Skill；否则用 AGENTS/linter/MCP/prompt。
- 类型：先定八类主类型；类型卡必填章节与门槛是硬要求。
- 文件：`skills/<category>/<name>/SKILL.md`；name/目录 kebab-case；LF。
- 语气：操作手册；祈使句；不写第二人称/第三人称自称；指提需求的人写“用户”。
- description：五要素；触发/输入/动作/交付/排除；≤1024。
- 正文：入口只留每次触发规则；细节进 references（可分组），入口给第一层选择；入口 ≤5000 非空白字符。
- 验收：L0–L3；`--strict-description`；类型门槛；链接/LF。
- 落盘：索引/双语 README/AGENTS/CLAUDE 同步；不自动提交。

## Description 规范

- 五要素：触发（`当用户…`）、输入（材料/对象/版本）、动作（`读取/判断/输出…`）、交付（可观察结果）、排除（`不适用于…`）；缺项视为未完成。
- 写法：`当用户…时使用；读取/判断/输出…；不适用于…`；英文 `Use when …; do …; Do NOT use …`。
- 语气：祈使句；不写第二人称/第三人称自称；指提需求的人写“用户”。
- 长度：≤1024 字符，通常 200–600；相邻技能多时写区分事实与排除条件。
- 禁止：流程摘要、形容词、关键词堆砌。
- 完整规则与示例见 `references/description-guide.md`「写法规范」；类型句式见当前类型卡 §3。

## Blueprint 门禁

Q0 后在对话中按 `assets/BLUEPRINT-TEMPLATE.md` 建立草稿（不落盘），先填任务卡与问答记录；D7 后补齐载体/类型/失败模式/结构/description/正文骨架/验收门槛。默认给用户确认后才写文件，用户明确说“直接写”时在 Blueprint 记录假设并跳过确认。

## 落盘检查

- 路径 `skills/<category>/<skill-name>/SKILL.md`；目录名与 `name` 同名 kebab-case。
- 新建/修改后在 `skills/README.md` 对应分类表追加/更新一行；新建分类同时更新「分类总览」。
- 同一提交同步 `skills/README.en.md`；改 `name` 或目录名时同步索引链接与 `AGENTS.md` / `CLAUDE.md` 引用。
- LF；无密钥；不自动 commit/push。

## Gotchas

- 类型错配：用教程写规范，或用约束写教程；先回 D3。
- 描述写成流程摘要：触发后照抄步骤；description 只写选择依据。
- 人称混用：叙述出现第二人称或第三人称自称；改成祈使句或“用户”。
- 规范写形容词：不可判定；改成条件 + 正例 + 反例。
- 教程写死：环境一变就卡；只写关键动作与验证点。
- 参考混步骤：触发后去执行；参考只写事实。
- 约束写“建议”：压力下必被绕过；用 MUST/NEVER + 替代动作。
- 编排无门禁：阶段之间靠“确认无误”；补可验证通过条件。
- 模板示例漂移：槽位、骨架、示例三套结构；从骨架生成示例。
- 一次问完所有 D 点：用户疲劳且答案质量低；只问当前 D 点。
- 问材料里已有的：先取证；问之前先读用户原话、现有 SKILL、项目文件。
- 问题没有推荐/默认：用户不知道选；每题给 2–4 个选项 + 推荐 + 默认。
- 用户授权自行决定还反复确认：按推荐继续，假设入 Blueprint。

## Reference Navigation

| 文件 | 内容 | 何时读 |
|---|---|---|
| `references/decision-guide.md` | D1–D4 判定树、E 资料蒸馏、决策记录 | 每次新建/诊断都先读 |
| `references/authoring-standard.md` | 全量编写硬约束 | 每次创建/修订先读 |
| `references/question-guide.md` | Q0–Q4 提问协议、路由/类型种子、问题卡 | 任一 D 点缺信息时，先读对应种子 |
| `references/type-<type>.md` | 八类类型卡：description 提示词、正文模板、必填章节、门槛 | D3 定类型后按 `decision-guide.md` 的「类型卡路径」表读当前一张 |
| `references/description-guide.md` | 五要素、写法、触发测试、触发诊断 | D6，或处理漏/误触发 |
| `references/writing-guide.md` | 结构形态、预算、frontmatter、正文、结构件、命名 | D5/D7，或入口超限 |
| `references/verification-guide.md` | L0–L3 验收、报告、修订、维护、落盘 | D8/D10，或评估/回归 |
| `assets/BLUEPRINT-TEMPLATE.md` | 设计蓝图 | Q0 后填写 |
| `scripts/validate_skill.py` | L0 机械检查 | D8，或每次落盘后 |

不要按顺序全读；按 D 点读当前需要的文件。
