# 自建 SKILL

**简体中文** · [English](./README.en.md)

> 本目录收录我**自己编写并维护**的 SKILL，按领域分类存放，每个 SKILL 一个独立目录。
>
> 想装外部 SKILL / MCP / Plugin？见 [recommendations](../recommendations/README.md)。

---

## 分类总览

本目录按领域组织，每个分类对应一个目录：

| 目录 | 分类 | 说明 |
|---|---|---|
| `agent/` | Agent | Agent 工作流、项目规则文件、SKILL 编写、项目融合与项目技能集初始化 |
| `backend/` | 后端 | 后端项目技能更新（API、事务、事件、错误、安全、迁移） |
| `code-style/` | 代码风格 | 代码风格与语言规范的项目技能更新 |
| `docs/` | 文档 | 文档项目技能更新与中文文案写作 |
| `frontend/` | 前端 | 前端项目技能更新（组件、状态、样式、可访问性、i18n、性能） |
| `git/` | Git | 项目 Git 技能更新（分支、提交、推送、PR、发布、双仓库、仓库卫生、恢复） |
| `operations/` | 运维 | 构建发布与运维项目技能更新 |
| `review/` | 审查 | 项目代码审查技能更新 |
| `scope/` | 范围 | 需求与变更范围项目技能更新 |
| `structure/` | 结构 | 目录结构与架构项目技能更新 |
| `testing/` | 测试 | 项目测试技能更新（风险分级、分层、契约、数据、覆盖率、CI） |

---

## SKILL 索引

> 更新目标项目里已有的单个领域技能时，用对应分类下的 `*-skill-update`；从零初始化或重整整套技能集用 [`project-skills-init`](agent/project-skills-init/SKILL.md)。

### Agent（`agent/`）

| SKILL | 说明 |
|---|---|
| [`project-rules-generator`](agent/project-rules-generator/SKILL.md) | 以证据驱动的方式创建、更新、精简、同步或审计项目的 AGENTS.md 与 CLAUDE.md：按五路分流判断该不该写、写到哪里，给出 Rules Plan 与最小 diff，批准后写入并验证实际加载；默认 AGENTS.md 单一真相源，CLAUDE.md 只放 Claude 专属内容 |
| [`skill-development`](agent/skill-development/SKILL.md) | 按任务入口与八类 Skill 逐层路由的编写与诊断指南：先取证，缺信息时用 1–3 个带推荐项的澄清问题补齐缺口，再逐层判定类型，调用对应的 description 提示词、正文模板、完整编写规范与验收门槛；支持新建、重设计、评估、触发诊断与资料蒸馏 |
| [`skill-fuser`](agent/skill-fuser/SKILL.md) | 交互式通用 SKILL 融合器：先侦察目标项目的目录、配置、规则文件与既有 Skills，再按可观察判据给出保留/改写/裁剪/新增与单 Skill 或拆分的建议，经用户确认后写入项目专属 SKILL.md，并交付验收报告 |
| [`project-skills-init`](agent/project-skills-init/SKILL.md) | 初始化、补齐或重整项目的整套技能集：类型判定、三层证据与路由卡、必要性闸门、按画像裁剪领域规范，生成 `.agents/skills` 下的 SKILL 集合、索引与验收报告；单个已有技能的更新用对应领域的 `*-skill-update` |

### 后端（`backend/`）

| SKILL | 说明 |
|---|---|
| [`backend-skill-update`](backend/backend-skill-update/SKILL.md) | 更新与完善已有项目后端技能：按 API、事务、事件、错误、安全与迁移取证，做最小 diff 并同步索引与验收 |

### 代码风格（`code-style/`）

| SKILL | 说明 |
|---|---|
| [`code-style-skill-update`](code-style/code-style-skill-update/SKILL.md) | 更新与完善已有项目代码风格技能：按语言、格式、命名、类型与工具链取证，只写项目证据支持的规则 |

### 文档（`docs/`）

| SKILL | 说明 |
|---|---|
| [`chinese-copywriting`](docs/chinese-copywriting/SKILL.md) | 通用中文文案起草、润色与审校规范，提供界面、文档、内容发布、通知、协作、客服等分场景规则与成稿示例 |
| [`docs-skill-update`](docs/docs-skill-update/SKILL.md) | 更新与完善已有项目文档技能：按读者、事实源、README/ADR/CHANGELOG 与同步取证，做最小 diff 并同步索引与验收 |

### 前端（`frontend/`）

| SKILL | 说明 |
|---|---|
| [`frontend-skill-update`](frontend/frontend-skill-update/SKILL.md) | 更新与完善已有项目前端技能：按组件、状态、样式、可访问性、i18n 与性能取证，做最小 diff 并同步索引与验收 |

### Git（`git/`）

| SKILL | 说明 |
|---|---|
| [`git-skill-update`](git/git-skill-update/SKILL.md) | 更新与完善已有项目 Git 技能：按分支、提交、推送、PR、发布、公开/私有双仓库与仓库卫生取证，做最小 diff 并同步索引与验收 |

### 运维（`operations/`）

| SKILL | 说明 |
|---|---|
| [`operations-skill-update`](operations/operations-skill-update/SKILL.md) | 更新与完善已有项目运维技能：按配置密钥、依赖供应链、环境制品、迁移、发布回滚与可观测取证 |

### 审查（`review/`）

| SKILL | 说明 |
|---|---|
| [`review-skill-update`](review/review-skill-update/SKILL.md) | 更新与完善已有项目审查技能：按证据与严重度、代码评审、设计/接口评审与发布评审取证 |

### 范围（`scope/`）

| SKILL | 说明 |
|---|---|
| [`scope-skill-update`](scope/scope-skill-update/SKILL.md) | 更新与完善已有项目范围技能：按需求来源、验收标准、变更影响与范围边界取证 |

### 结构（`structure/`）

| SKILL | 说明 |
|---|---|
| [`structure-skill-update`](structure/structure-skill-update/SKILL.md) | 更新与完善已有项目结构技能：按形态、目录、架构风格、模块边界与工作区取证 |

### 测试（`testing/`）

| SKILL | 说明 |
|---|---|
| [`testing-skill-update`](testing/testing-skill-update/SKILL.md) | 更新与完善已有项目测试技能：按风险分级、分层、契约、数据、覆盖率与 CI 门禁取证 |

---

## 相关文档

- [recommendations](../recommendations/README.md) — 外部 SKILL / MCP / Plugin / 工具推荐
