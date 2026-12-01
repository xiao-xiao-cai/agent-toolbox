# Skill 生态与趋势

> 从 SkillsMP 152 万+ Skill 到 Harness Engineering — 全球与中国双线生态全景

---

## 1. 全球 Skill 市场生态

### 1.1 分发平台矩阵

| 平台 | 类型 | 规模 | 支持平台 | 特色 |
|------|------|------|---------|------|
| **[SkillsMP](https://skillsmp.com/zh)** | 聚合市场 | **152 万+** SKILL.md | 多平台 | 全球最大，按职业分类 |
| **[ClawHub](https://clawhub.com/)** | 社区市场 | — | SCLAW | OpenClaw 生态 |
| **[skillpacks.dev](https://skillpacks.dev/)** | 社区市场 | — | Claude/Codex/Cursor/Windsurf | 多平台 |
| **[OpenSkills](https://openskills.dev/)** | 跨平台加载器 | — | Cursor 等 | 统一加载工具 |
| **[skilz CLI](https://github.com/SpillwaveSolutions/skilz-cli)** | 跨平台安装工具 | — | Claude/Codex/Cursor 等 | Python CLI |

### 1.2 SkillsMP 数据透视

| 维度 | 数据 |
|------|------|
| 总 SKILL.md 文件数 | 1,526,098 |
| 覆盖职业大类 | 23 个 |
| 覆盖 SOC 职位 | 867 个 |
| 最大类别 | 计算机与数学（853,017 个） |
| 合作伙伴 | Box、Canva、Notion、Rakuten |

**热度 Top 5**：

| Skill | 热度 | 来源 |
|-------|------|------|
| `brainstorming.md` | 203.9k | obra/superpowers |
| `skill-creator.md` | 139.6k | anthropics/skills |
| `docx.md` | 139.6k | anthropics/skills |
| `frontend-design.md` | 125.9k | anthropics/claude-code |
| `code-reviewer.md` | 111.3k | Shubhamsaboo/awesome-llm-apps |

### 1.3 跨平台管理工具

**skilz CLI** — 跨平台 Skill 管理器：

```bash
pip install skilz                  # 安装
skilz search pdf                   # 搜索 Skill
skilz install anthropics/skills/docx  # 安装到当前平台
skilz list                         # 列出已安装
skilz sync                         # 跨平台同步
```

---

## 2. 跨平台 Skill 兼容矩阵

SKILL.md 正成为开放标准，一份文件可跨工具使用：

| 工具 | Skill 目录 | 兼容其他平台 | 状态 |
|------|-----------|-------------|:--:|
| **Claude Code** | `.claude/skills/` | — | ✅ 原生标准 |
| **OpenAI Codex CLI** | `~/.codex/skills/` 或 `.agents/skills/` | — | ⚠️ 实验性 |
| **Cursor** | `.cursor/skills/` | ✅ `.claude/skills/` + `.codex/skills/` | ✅ 正式 |
| **Windsurf** | `.windsurf/skills/` | ✅ `.claude/skills/` | ✅ 正式 |
| **CodeBuddy/WorkBuddy** | `.codebuddy/skills/` | — | ✅ 原生支持 |
| **SCLAW (OpenClaw)** | `skills/`、`.agents/skills/` | ✅ 兼容 | ✅ 正式 |
| **Gemini CLI** | — | ❌ | ❌ |
| **GitHub Copilot** | — | ❌ | ❌ |

**结论**：一份 SKILL.md 放入 `.claude/skills/`，Claude Code、Cursor、Windsurf 三平台同时可用。

---

## 3. 中国市场生态

### 3.1 中国市场格局

| 平台 | 机制 | 规模 | 形态 | 开放度 |
|------|------|------|------|:--:|
| **Coze 插件商店** | 插件 + 技能包 + 工作流 | 官方管理 | 可视化 | 半开放 |
| **Dify DSL 社区** | Awesome-Dify-Workflow | 200+ 模板 | YAML DSL | ✅ 开源 |
| **CodeBuddy 技能市场** | SKILL.md 兼容 | 官方+社区 | 文件标准 | ✅ 开源标准 |
| **JijiHub（技集）** | 中文 Skill 平台 | 增长中 | SKILL.md 标准 | ✅ 开放 |

### 3.2 中国市场特殊性

| 维度 | 全球市场 | 中国市场 |
|------|---------|---------|
| **主流路线** | SKILL.md 文件标准 | 可视化编排 + SKILL.md 双线 |
| **目标用户** | 开发者主导 | 开发者 + 业务运营 双线 |
| **技术门槛** | 需懂 Markdown/YAML | 零代码选项（Coze/Dify） |

---

## 4. Harness Engineering 范式

### 4.1 核心公式

> **Agent = Model + Harness** — Viv Trivedy (LangChain), 2025

- **Model（模型）**：提供推理能力（GPT、Claude、Gemini 等）
- **Harness（支架）**：提供执行环境、工具访问、约束边界、持久化、安全策略

### 4.2 范式转变

| 维度 | 旧范式（Prompt Engineering） | 新范式（Harness Engineering） |
|------|---------------------------|----------------------------|
| **核心思路** | 优化提示词让 LLM 表现得更好 | 构建刚性支架约束 Agent 行为边界 |
| **Agent 行为控制** | 软约束（提示词建议） | 硬约束（工具白名单、权限控制、流程强制） |
| **可复现性** | 低 | 高（环境约束决定行为） |
| **安全性** | 依赖 Prompt 注入防护 | 环境级权限隔离 + 审计日志 |
| **代表实践** | Chain-of-Thought | MCP 工具白名单 / SKILL.md / AGENTS.md |

### 4.3 Engineering Ratchet（工程棘轮）

> "每次 Agent 成功完成后，将成功经验固化为新的约束或测试，逐步提升质量底线。Agent 只能向前，不会倒退。"
> — Mitchell Hashimoto (HashiCorp 创始人)

```
Agent 执行任务
    ↓
成功完成 → 将成功路径固化为规则/测试/约束
    ↓
下一次执行时 → Agent 受更强的约束引导
    ↓
质量基线持续提升（只能上升，不能下降）
```

这与 SKILL.md 的演进路线高度一致——从 Anthropic 的极简标准到 Superpowers 的强制工作流，再到 Matt Pocock 的工程纪律体系，本质上都是在实践 Engineering Ratchet。

---

## 5. 行业趋势

| # | 趁势 | 进度 |
|---|------|:--:|
| 1 | **SKILL.md 成为跨平台标准** — Anthropic → OpenAI → Cursor → Windsurf 接连采纳 | 🟢 已成定局 |
| 2 | **低代码平台与文件标准并存** — 可视化 vs 开发者优先 | 🟡 持续并存 |
| 3 | **中国市场走独立路线** — Coze/Dify 以可视化为主，但开始接入开放标准 | 🟡 逐步融合 |
| 4 | **分发渠道从分散走向集中** — SkillsMP 成为最大聚合平台 | 🟢 快速集中 |
| 5 | **Harness Engineering 范式确立** — Agent = Model + Harness 公式被行业接受 | 🟢 快速成形 |

---

> **信息来源**：
> - [SkillsMP](https://skillsmp.com/zh)
> - [AI Agent Architecture](https://shuji-bonji.github.io/ai-agent-architecture/)
> - [awesome-agent-harness](https://github.com/mahonzhan/awesome-agent-harness)
