# 四大开源 Skill 仓库深度分析

> GitHub Stars 最高的四个 Skill 仓库的系统性分析 — 从极简标准到工程纪律的四级演进

---

## 1. anthropics/skills — SKILL.md 官方标准定义者

| 维度 | 详情 |
|------|------|
| **Stars** | 146k+ |
| **仓库地址** | https://github.com/anthropics/skills |
| **许可证** | Apache 2.0（示例），文档技能源码可见但非开源 |
| **标准网站** | https://agentskills.io |
| **支持平台** | Claude 生态（Claude Code、Claude.ai） |

### 设计哲学：极简主义

核心信条：

- **极简主义**：仅 name + description 两个必填字段，刻意降低创作门槛
- **示例驱动学习**：15+ 高质量示例（pdf、docx、pptx、xlsx、skill-creator），通过模仿学习
- **标准先行，生态跟随**：先定义 spec/ 和 template/，让社区在此基础上创新

### 核心贡献

| 贡献 | 影响 |
|------|------|
| 定义了 SKILL.md 跨平台标准 | 成为 Cursor、Windsurf、CodeBuddy 等多平台兼容格式 |
| 提供 15+ 高质量示例 | 覆盖最常见办公场景 |
| 规范 spec/ 和 template/ 标准结构 | 为社区 Skill 开发提供统一模板 |
| 建立 agentskills.io 标准网站 | SKILL.md 的权威定义和文档中心 |

### 局限

- 文档技能（docx/pdf等）源码可见但非完全开源
- 极简标准降低门槛但质量依赖作者水平
- 缺少对复杂工作流的原生支持（Superpowers 填补）

---

## 2. obra/superpowers — 强制工作流方法论

| 维度 | 详情 |
|------|------|
| **Stars** | 217k+（四仓库最高） |
| **仓库地址** | https://github.com/obra/superpowers |
| **许可证** | MIT |
| **当前版本** | v5.1.0 |
| **支持平台** | 8+ 平台（Claude Code、Codex、Cursor、Windsurf、CodeBuddy 等） |
| **Skill 数量** | 16 个 |

### 设计哲学：强制工作流

核心理念：**"Mandatory workflows, not suggestions."**

核心信条：

- **TDD 至上**：测试必须先于实现编写
- **子代理驱动开发**：复杂任务分配给子代理，完成后由主代理审查
- **设计优先于编码**：先写 PLAN.md，再写代码
- **2-5 分钟任务粒度**：每个任务分解到 2-5 分钟可完成

### 核心创新

| 创新 | 描述 | 意义 |
|------|------|------|
| **子代理驱动开发** | 复杂任务拆分为独立子代理并行执行 | 突破单 Agent 的上下文和注意力限制 |
| **两阶段审查** | diff 审查 + 完整上下文审查 | 兼顾效率和深度 |
| **writing-skills 元技能** | 用 Skill 来指导编写新 Skill | 实现 Skill 的自举（bootstrapping） |
| **2-5 分钟任务粒度** | 每个任务必须在 5 分钟内完成 | 确保可测试性和可审查性 |
| **强制 TDD** | 不通过测试的代码不得合入 | 从流程上保证代码质量 |

### 局限

- 流程固定，灵活性不足
- 学习曲线中高
- 不适合创意设计类任务

---

## 3. multica-ai/andrej-karpathy-skills — 行为准则优先

| 维度 | 详情 |
|------|------|
| **Stars** | 167k+ |
| **仓库地址** | https://github.com/multica-ai/andrej-karpathy-skills |
| **许可证** | MIT |
| **仓库形态** | 单 CLAUDE.md 文件（非传统目录化 Skill） |
| **作者背景** | Andrej Karpathy（OpenAI 联合创始人、前 Tesla AI 总监） |

### 设计哲学：行为准则注入

核心信条：

- **行为优先于流程**：定义 AI 应遵循的行为准则，而非规定步骤
- **目标驱动优于指令驱动**：给出成功标准，让 AI 自己找路径
- **谨慎优于速度**：宁可多花时间验证
- **单文件哲学**：一个 CLAUDE.md 包含全部准则

### 四大核心原则

| # | 原则 | 含义 | 实际效果 |
|---|------|------|---------|
| 1 | **目标驱动，非指令驱动** | 给 LLM 成功标准而非步骤清单 | 自动循环迭代直到达标 |
| 2 | **极简 diff** | 只改达成目标所需的最少行数 | PR 小而精，审查容易 |
| 3 | **先验证再做** | 动手前先确认当前状态和预期结果 | 减少无效改动 |
| 4 | **持续自检** | 每步操作后检查是否离目标更近 | 方向不偏，及时纠错 |

### 关键洞察

> "LLM 在循环迭代直到满足特定目标方面异常出色...不要告诉它做什么，给它成功标准然后看它自己完成"
> — Andrej Karpathy

LLM 最擅长的是**自我纠错循环**，而不是一次性生成正确答案。传统 Skill 试图通过详细指令消除错误，Karpathy 的方法是通过行为准则让 AI 在犯错后能自我纠正。

### 适用与局限

| 适用 | 局限 |
|------|------|
| 日常编码任务 | 缺乏结构化流程，不适合大团队协作 |
| Bug 修复 | 单文件形态难以按场景激活 |
| 个人开发者 | 严重依赖 AI 自身判断力 |

---

## 4. mattpocock/skills — 工程纪律 + DDD

| 维度 | 详情 |
|------|------|
| **Stars** | 116k+ |
| **仓库地址** | https://github.com/mattpocock/skills |
| **许可证** | MIT |
| **Skill 数量** | 18 个 |
| **作者背景** | Matt Pocock（TypeScript 专家、Total TypeScript 创始人） |

### 设计哲学：DDD + 工程经典

核心信条：

- **DDD 启发的共享语言**：CONTEXT.md 建立 Ubiquitous Language
- **工程经典著作实践化**：《程序员修炼之道》《领域驱动设计》《软件设计哲学》→ 可执行 Skill
- **渐进式披露**：根据上下文逐步激活相关规则
- **模型无关**：规则设计不绑定特定 LLM

### 完整工作流

```
grill（质询需求）
   │
   ▼
plan（制定技术方案）
   │
   ▼
TDD（测试驱动开发）
   │
   ▼
diagnose（诊断问题）
   │
   ▼
maintain（持续维护）
   │
   ▼
handoff（交付）
```

### 四大核心创新

#### 创新一：CONTEXT.md + ADR

```markdown
# CONTEXT.md
## Ubiquitous Language
- OrderAggregate: 订单聚合根，管理订单的所有状态变更
- FulfillmentProcess: 履约流程，从订单确认到发货的完整链路
- InventoryReservation: 库存预占，在订单创建时锁定库存
```

解决 AI Agent 最常见失败模式：**术语理解不一致**。

#### 创新二：Grilling 质询会话

结构化需求澄清：AI 对用户需求提出尖锐问题，直到所有模糊点消除才进入 plan 阶段。

#### 创新三：Caveman 超压缩模式

```
NORMAL: "Please analyze the following error and suggest a fix..."
CAVEMAN: "ERR: NullPointerException at line 42. FIX. REPORT."
```

减少 ~75% token 消耗，响应速度提升 ~3x。

#### 创新四：Triage 状态机分诊

```
新任务 → 分类(bug/feature/question) → 优先级(P0-P3) → 路由到对应 Skill
```

### 解决的四大核心问题

| 问题 | 方案 |
|------|------|
| 代理不工作 | CONTEXT.md 统一语言 + Grilling 澄清需求 |
| 过于啰嗦 | Caveman 压缩模式 + 渐进式披露 |
| 代码不工作 | TDD 强制 + diagnose 系统诊断 |
| 泥球代码 | CONTEXT.md 架构约束 + ADR 决策追溯 + refactor |

---

## 5. 跨仓库对比总表

| 维度 | anthropics/skills | superpowers | karpathy-skills | mattpocock/skills |
|------|:--:|:--:|:--:|:--:|
| **Stars** | 146k | 217k | 167k | 116k |
| **定位** | 官方标准 + 示例 | 开发方法论框架 | 行为准则优化 | 工程纪律技能集 |
| **设计哲学** | 极简标准 | 强制工作流 | 行为优先 | DDD + 工程经典 |
| **Skill 数量** | 15+ | 16 | 1 (CLAUDE.md) | 18 |
| **核心创新** | SKILL.md 标准 | 子代理驱动开发 | 目标驱动执行 | 共享语言+Grilling |
| **TDD 态度** | 未明确 | 强制 | 未提及 | 强制 |
| **适用场景** | 通用 Skill 开发 | 正式软件开发 | 日常编码 | 期工程维护 |
| **学习曲线** | 低 | 中高 | 低 | 高 |

---

## 6. 设计哲学演进路线

```
anthropics/skills (2025.10)
  极简标准：name + description = 一个 Skill
        │
        ▼
obra/superpowers (2025.11-2026.05)
  强制工作流：Skill 不是建议，是必须遵守的流程
        │
        ▼
multica-ai/karpathy-skills (2025.12)
  行为准则：Skill 不只是怎么做，更是怎么思考和决策
        │
        ▼
mattpocock/skills (2026)
  工程纪律：Skill + 共享语言 + 领域模型 = 完整的工程体系
```

**演进解读**：

| 阶段 | 核心问题 | 解决方案 | 局限 |
|------|---------|---------|------|
| Anthropic | "如何定义一个 Skill？" | 极简标准 | 只解决格式，不解决内容质量 |
| Superpowers | "如何确保 Skill 被遵守？" | 强制工作流 | 流程固定，灵活性不足 |
| Karpathy | "如何让 AI 做出好决策？" | 行为准则 | 依赖 AI 自身判断力 |
| Matt Pocock | "如何让 Skill 经得起时间考验？" | 工程纪律 | 学习曲线陡峭 |

> **关键洞察**：这四个阶段不是替代关系，而是**分层互补**。一个成熟的 Skill 体系应该同时具备：Anthropic 的标准格式 + Superpowers 的流程约束 + Karpathy 的行为准则 + Matt Pocock 的工程纪律。

---

## 7. 场景推荐矩阵

| 场景 | 推荐方案 | 理由 |
|------|---------|------|
| **个人项目** | Karpathy 行为准则 + Matt Pocock 共享语言 | 轻量灵活 |
| **团队项目** | Superpowers 强制工作流 + Anthropic 标准格式 | 流程可控，跨平台兼容 |
| **长期维护** | Matt Pocock 的 CONTEXT.md + ADR | 知识沉淀，新成员快速对齐 |
| **快速原型** | Anthropic 极简标准 + Karpathy 行为准则 | 最快上手，迭代优先 |
| **正式产品** | 四者融合：标准格式 + 流程约束 + 行为准则 + 工程纪律 | 完整体系，四层互补 |

---

## 8. 学习路径推荐

```
第1步: anthropics/skills
   ├── 阅读 README 和 spec/
   ├── 研究 template/ 结构
   └── 目标：理解"什么是 SKILL.md"

第2步: karpathy-skills
   ├── 阅读 CLAUDE.md 全文
   ├── 体会"行为准则 vs 操作指令"
   └── 目标：理解"AI 如何思考和决策"

第3步: obra/superpowers
   ├── 理解 7 步开发流水线
   ├── 体验 writing-skills 元技能
   └── 目标：理解"如何将 Skill 工作流化"

第4步: mattpocock/skills
   ├── 学习 CONTEXT.md + ADR 模式
   ├── 理解 Grilling 质询
   └── 目标：理解"Skill 与软件工程的融合"
```

---

> **信息来源**：
> - [anthropics/skills](https://github.com/anthropics/skills)（146k+ stars）
> - [obra/superpowers](https://github.com/obra/superpowers)（217k+ stars）
> - [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)（167k+ stars）
> - [mattpocock/skills](https://github.com/mattpocock/skills)（116k+ stars）
