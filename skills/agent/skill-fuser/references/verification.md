# 验收：四层检查与报告

读入时机：阶段 4。先跑 L0，再跑 L1，需要时跑 L2；每层结果如实记录，未验证项写明缺什么。

## 1. 四层

| 层 | 检查 | 失败时改哪 |
|---|---|---|
| L0 结构 | 路径、命名、frontmatter、预算、链接、行尾 | 结构与正文 |
| L1 触发 | 该用是否选中、不该用是否误选 | `description` 与拆分边界 |
| L2 行为 | 干净子代理能否走完阶段与门禁 | 正文、阶段表、判据 |
| 回归 | 改动是否破坏原有触发与行为 | 对应层 |

## 2. L0 结构

```text
python <skill-development 技能目录>/scripts/validate_skill.py <目标 Skill 目录> --type orchestration --strict-sections --strict-description
```

本仓的 skill-development 位于 `.agents/skills/skill-development/`，与其他安装位置按实际路径替换。

逐项确认：`SKILL.md` 存在且 frontmatter 闭合；`name` 与目录同名 kebab-case；`description` ≤1024 且含触发与排除、无第二人称；入口非空白字符 ≤5000；反引号内 `references/`、`assets/`、`scripts/` 路径全部存在；无 CRLF。

脚本不可用时逐项人工检查并记「脚本未运行」，不伪造通过。

## 3. L1 触发

- 单 Skill 至少 3 正 3 负；拆分后或相邻技能多时 5 正 5 负。
- 遮住正文，只给 `name` 与 `description`，逐条记录「请求、预期、实际、理由」。
- 正例覆盖项目里的自然说法与间接目标；负例覆盖相邻技能（新建技能、项目技能集规划、规则文件维护、安装技能）。
- 拆分结果逐个 Skill 测一遍，确认互不误选。

## 4. L2 行为

用没有本对话上下文的子代理执行代表性任务：给出通用 SKILL 路径与目标项目根，要求走到方案确认单为止。观察：

- 是否先侦察再提问，问题是否 ≤3 且带推荐。
- 是否按判据给出单或拆的结论，而不是凭感觉。
- 门禁是否拦住未确认的写入。
- 卡点归因：触发层回 L1，判据层回阶段 1，落盘层回阶段 3。

## 5. 残留与冲突

- 占位符与占位路径：`<your-…>`、`TODO`、`example.com`。
- 通用文案残留：原技能里的示例项目名、旧命令、旧版本。
- 与 AGENTS.md、CLAUDE.md 及既有 Skill 的重复与冲突，逐条给出处置：引用、删除或标待确认。
- 索引：目标项目索引，或本仓 `skills/README.md` 与 `skills/README.en.md`，已同步。

## 6. 报告

按 `assets/ACCEPTANCE.md` 填表。严重度：blocker 为结构错误或行为无法完成，major 为边界失败与关键章节缺失，minor 为措辞与格式。

未验证项写清缺什么（环境、脚本、语料），不以「已检查」代替。

## 7. 回归

改了 `description`、入口结构、拆分方案或相邻技能时，重跑 L1 语料与 L2 任务；历史失败条目保留在语料中。
