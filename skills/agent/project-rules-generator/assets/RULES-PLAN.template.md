# Rules Plan — {{PROJECT_NAME}}

> 这是写入前的批准对象，不是内部草稿。填完再给用户看；没有证据的条目不要写进来。
> 交付前替换所有 `{{...}}`；用不上就写“无”，不要留空。

## 1. 任务卡

| 字段 | 内容 |
|---|---|
| 模式 | 创建 / 更新 / 审计 / 同步 |
| 目标仓库 | {{REPO_PATH}} |
| 目标文件 | `{{TARGET_FILE}}` |
| 平台 | Codex / Claude Code / 两者 |
| 用户目标 | {{USER_GOAL}} |
| 成功标准 | {{SUCCESS_CRITERIA}} |
| 现状 | {{CURRENT_STATE}} |

## 2. 证据表

| 结论 | 来源 | 置信度 | 用途 |
|---|---|---|---|
| {{FINDING_1}} | {{SOURCE_1}} | 高 / 中 / 低 | {{USE_1}} |
| {{FINDING_2}} | {{SOURCE_2}} | 高 / 中 / 低 | {{USE_2}} |

- 没有来源的结论标“待确认”，不要写进目标文件。
- 不复制密钥、令牌、完整请求体或个人隐私。

## 3. 关系判定

| 项目 | 内容 |
|---|---|
| 现有文件 | {{EXISTING_FILES}} |
| 当前关系 | 仅 AGENTS / 仅 CLAUDE / 独立双份 / `@AGENTS.md` / 缺失 |
| 建议关系 | {{RECOMMENDED_RELATION}} |
| 需要单独批准 | 关系迁移 / 创建缺失文件 / 删除重复内容 / 全量重生成 |

## 4. 五路分流

| 候选内容 | 去向 | 理由 | 证据 |
|---|---|---|---|
| {{CANDIDATE_1}} | 主文件 / 配置 hook / Skill / paths / 嵌套 / 不写 | {{ROUTE_REASON_1}} | {{ROUTE_EVIDENCE_1}} |
| {{CANDIDATE_2}} | {{ROUTE_2}} | {{ROUTE_REASON_2}} | {{ROUTE_EVIDENCE_2}} |

## 5. 章节选择

> 核心 3 节默认保留；选择“删除”时必须写理由和替代方案。其余章节可批量删除，不要为凑结构保留空节。

| 章节 | 默认 | 本次 | 理由/证据 | 预计行数 |
|---|---|---|---|---|
| Project Overview | 核心 | 保留 / 删除 | {{OVERVIEW_REASON}} | {{OVERVIEW_LINES}} |
| Commands | 核心 | 保留 / 删除 | {{COMMANDS_REASON}} | {{COMMANDS_LINES}} |
| Boundaries | 核心 | 保留 / 删除 | {{BOUNDARIES_REASON}} | {{BOUNDARIES_LINES}} |
| Code Style | 按需 | 保留 / 删除 / 新增 | {{CODE_STYLE_REASON}} | {{CODE_STYLE_LINES}} |
| Testing | 推荐 | 保留 / 删除 / 新增 | {{TESTING_REASON}} | {{TESTING_LINES}} |
| Verification | 推荐 | 保留 / 删除 / 新增 | {{VERIFICATION_REASON}} | {{VERIFICATION_LINES}} |
| Git & PR Workflow | 按需 | 保留 / 删除 / 新增 | {{GIT_REASON}} | {{GIT_LINES}} |
| AI Policy | 按需 | 保留 / 删除 / 新增 | {{AI_POLICY_REASON}} | {{AI_POLICY_LINES}} |
| Human Review Gates | 按需 | 保留 / 删除 / 新增 | {{REVIEW_GATES_REASON}} | {{REVIEW_GATES_LINES}} |
| Common Pitfalls | 推荐 | 保留 / 删除 / 新增 | {{PITFALLS_REASON}} | {{PITFALLS_LINES}} |
| Current Work | 可选 | 保留 / 删除 / 新增 | {{CURRENT_WORK_REASON}} | {{CURRENT_WORK_LINES}} |
| References | 可选 | 保留 / 删除 / 新增 | {{REFERENCES_REASON}} | {{REFERENCES_LINES}} |
| Capabilities | 可选 | 保留 / 删除 / 新增 | {{CAPABILITIES_REASON}} | {{CAPABILITIES_LINES}} |
| Code Review Rules | 可选 | 保留 / 删除 / 新增 | {{CODE_REVIEW_REASON}} | {{CODE_REVIEW_LINES}} |

## 6. 内容计划

| 章节 | 动作 | 条目 | 依据 | 预计行数 |
|---|---|---|---|---|
| Project Overview | add / rewrite / keep | {{OVERVIEW_ITEMS}} | {{OVERVIEW_EVIDENCE}} | 3 |
| Commands | add / rewrite | {{COMMAND_ITEMS}} | {{COMMAND_EVIDENCE}} | {{COMMAND_LINES}} |
| Boundaries | add / rewrite | {{BOUNDARY_ITEMS}} | {{BOUNDARY_EVIDENCE}} | {{BOUNDARY_LINES}} |
| {{OTHER_SECTION}} | {{ACTION}} | {{ITEMS}} | {{EVIDENCE}} | {{LINES}} |

## 7. 删除与迁移

| 对象 | 动作 | 原因 | 影响 | 是否已批准 |
|---|---|---|---|---|
| {{OBJECT_1}} | delete / move | {{DELETE_REASON_1}} | {{IMPACT_1}} | 待批准 |
| {{OBJECT_2}} | move | {{MOVE_REASON_2}} | {{IMPACT_2}} | 待批准 |

## 8. 预算

| 项目 | 内容 |
|---|---|
| 形态 | 委派型 / 单人小项目 / 承载型 / Monorepo 根 / 子包 |
| 目标行数 | {{TARGET_LINES}} |
| 当前行数 | {{CURRENT_LINES}} |
| 超出处理 | 删除 / 迁移 / 拆到 references / 拆到 `.claude/rules` |

## 9. 待确认问题

| 优先级 | 问题 | 选项 | 推荐 | 默认 |
|---|---|---|---|---|
| P0 | {{QUESTION_1}} | {{OPTIONS_1}} | {{RECOMMEND_1}} | {{DEFAULT_1}} |
| P1 | {{QUESTION_2}} | {{OPTIONS_2}} | {{RECOMMEND_2}} | {{DEFAULT_2}} |

## 10. 批准记录

| 时间 | 批准人 | 批准范围 | 备注 |
|---|---|---|---|
| {{TIME}} | {{APPROVER}} | {{APPROVED_SCOPE}} | {{NOTE}} |

> 只有明确批准的文件、章节、删除项和迁移项才能写入；部分批准时只写已批准部分。
