# CLAUDE.md — agent-toolbox

> 公共章节与 `AGENTS.md` 同步（独立模式，原子变更）；本文件末尾为 Claude 专属配置。

## 项目概览

个人 AI Agent 工具箱：自建 SKILL（`skills/`）、外部推荐清单（`recommendations/`）、可复用模板（`templates/`）。

## 仓库结构

```
agent-toolbox/
├── README.md / README.en.md → 仓库总入口（中英双语，只做介绍）
├── skills/                   → 自建 SKILL，<分类>/<skill-name>/SKILL.md
├── recommendations/          → 外部 SKILL / MCP / Plugin / 工具推荐
├── templates/                → 可复用的模板与脚手架
├── .github/
├── LICENSE
└── .gitignore / .gitattributes
```

## 文档约定

### 双语同步

- 双语的只有读者入口文档：根 `README.md`、`skills/README.md`、`recommendations/README.md`、`templates/README.md`。
- 上述文档以 `.md` 为中文默认版、`.en.md` 为英文版；改动一侧必须在同一提交同步另一侧。
- 其余内容（`SKILL.md`、`references/`、`assets/`、模板、`AGENTS.md`、`CLAUDE.md`）只写中文，不建 `.en.md`。

### SKILL（`skills/`）

- 位置：`skills/<分类>/<skill-name>/SKILL.md`；目录名与 frontmatter `name` 同为 kebab-case；`references/`、`assets/`、`scripts/` 按需，正文只放入口，细节写进 `references/` 并在正文说明何时去读。
- 新增 SKILL时，必须使用` @skill-development` 技能：① 能放进现有分类就不新建；都不适配才新建分类目录，一个 SKILL 也可以单独成类，不提前建空目录。② 建目录与 `SKILL.md`，`description` 写清何时用、何时不用。③ 在 `skills/README.md`「SKILL 索引」对应分类的表格追加一行；新建分类时同时更新「分类总览」。④ 同一提交同步 `skills/README.en.md`。
- 重命名或删除 SKILL 目录前先问（读者可能已复制使用）；重命名后同步索引链接与 `AGENTS.md` / `CLAUDE.md` 中的引用。

### 推荐（`recommendations/`）

- 收录哪些条目由作者决定，作者给出名称和上游后，只负责把条目写清楚。
- 新增条目：① 在 `recommendations/README.md`「索引」表按五列（名称 / 类型 / 上游 / 说明 / 适用场景）追加一行，名称链接到上游；② 同一提交同步 `recommendations/README.en.md`；③ 说明只写事实，不夸大、不写主观评价。
- 只写指向：不复制上游 README、不下载代码或脚本、不做镜像，更新维护回上游。
- 条目失效、归档或改名：先报告作者，由作者决定更新链接还是删除该行，不留归档副本。

### 模板（`templates/`）

- 放可复用的模板与脚手架。
- 新增或调整模板后更新 `templates/README.md` 索引，并同步 `templates/README.en.md`。
- 新增模板：一个模板一个目录 `templates/<模板名>/`（kebab-case），目录内放模板文件，并附 `README.md` 说明用途、占位符和用法；只写中文，不建 `.en.md`。

### README

- 根 `README.md` / `README.en.md` 只做介绍：标题、一句 tagline、语言切换、一段说明、目录树。
- 仅当顶层目录或入口文档变化时，更新根 README 的目录树注释，中英同一提交。
- 条目更新改对应目录的 README：新增 SKILL 改 `skills/README.md`，新增推荐改 `recommendations/README.md`，新增模板改 `templates/README.md`，三者同步 `.en.md`。
- 规则只写在 `AGENTS.md` / `CLAUDE.md`，不要写进根 README。

### 中文文案与标点

- 符合中文表达直觉：文案简短自然，避免生硬的英文直译腔。
- 克制使用句号，避免一句多句号：连贯分句优先用全角逗号衔接，不要按英文断句方式拆成多个带句号的短句。
- 标点按场景区分：
  - 标题、表格简短单元格（名称 / 分类 / 简述）、短列表项：不加末尾句号。
  - 完整说明段落、注意事项或较长的多句描述：仅在整段末尾按需使用一个句号。
- 中文语境统一使用全角标点（`，` `、` `：` `？` `（）`），避免中英文标点混用；代码、路径、版本号、命令与数字范围（如 `1-10`、`v2.0`）保持半角。

### 其他

- 行尾统一 LF（`.gitattributes` 已强制），禁止 CRLF 混入。

## Git 工作流

- 提交信息：Conventional Commits（`feat:` / `fix:` / `docs:` / `chore:` / `refactor:`）。
- 作者直推 `main`，无需 PR。
- 提交前检查暂存内容，确认无 gitignore 文件混入。

## 边界

### Always Do（必须执行）

- 改动双语文档（根 `README` / `skills/README` / `recommendations/README` / `templates/README`）的一侧时，同一提交同步另一侧。
- 新增 SKILL 遵循上方规范，并更新 `skills/README.md` 索引与英文版。
- 新增推荐只按作者提供的内容写链接与说明，并更新 `recommendations/README` 索引与英文版。
- 遵循已有文档的结构、语气与分类风格。

### Ask First（先问再做）

- 删除或重命名 SKILL 目录、分类目录。
- 调整分类结构或分类名。
- 大批量增删条目或改动索引表格式。
- 修改仓库公开名称 / GitHub 地址。

### Never Do（绝对禁止）

- ❌ 修改或删除 `LICENSE`。
- ❌ 把外部推荐的 SKILL / MCP / Plugin / 工具下载、复制或镜像进本仓库（只允许写链接与说明）。
- ❌ 提交读者本地生成、本不该进入版本控制的文件。
- ❌ 用模板整体覆盖已有 SKILL.md 或规则文件而不保留原内容、不说明变更理由。

## 已知陷阱

1. **双语只限入口文档**：根 `README`、`skills/README`、`recommendations/README`、`templates/README` 改一侧必改另一侧；SKILL 正文、模板内容与规则文件只写中文，别给它们加 `.en.md`。
2. **目录改名会留下死链**：重命名分类或 SKILL 目录后，同步 `skills/README` 索引、中英两版以及 `AGENTS.md` / `CLAUDE.md` 中的引用。
3. **推荐区一旦开始存副本，就会退化成索引仓库**——只写链接与说明。
4. **忽略规则按需审查**：提交前审查工作区里哪些文件需要忽略，只把当前实际存在的写进 `.gitignore`；不要预先罗列暂时用不到的文件类型。
5. **CI 只在推送后运行**：链接校验由 `.github/workflows/link-check.yml` 在推送、每周一和手动触发时执行；本地没有对应命令，改完靠 CI 兜底。
6. `.gitattributes` 强制 LF 行尾；Windows 上勿用 CRLF。
7. **领域更新技能共用一套流程**：10 个 `*-skill-update` 的触发、阶段、失败恢复与完成契约共用同一份措辞；改一处必须同一提交同步 10 份，否则同一任务在不同领域得到不同门禁。

## 能力路由

处理请求时按意图选择：

1. 有匹配的 Skill -> 读取并遵循该 Skill。
2. 需要外部服务或数据 -> 调用对应 MCP（本仓库无）。
3. 需要隔离上下文或并行工作 -> 分派 Subagent（本仓库无）。
4. 简单本地任务 -> 使用原生文件、搜索或 shell 工具。

| 场景 / 意图 | 能力 | Best for | Fails for | 调用方式 |
|------------|------|----------|-----------|----------|
| 创建 / 更新 / 同步 / 审计 AGENTS.md 与 CLAUDE.md | Skill | 证据分流、Rules Plan、最小 diff、加载验证 | 一次性简单编辑、非规则文件载体 | `project-rules-generator` |
| 创建 / 优化 skills/ 下的 SKILL.md | Skill | 决策点路由、八类模板、交互澄清、编写规范、验收 | 普通文档写作 | `skill-development` |
| 更新 / 完善目标项目里已有的领域技能 | Skill | 按领域取证、差距分析、最小 diff、索引与验收同步 | 从零初始化整套技能集、通用技能融合 | 对应领域的 `*-skill-update`（10 个） |

## 参考文档

- SKILL 索引与分类 → `skills/README.md`
- 推荐清单 → `recommendations/README.md`
- 链接校验 workflow → `.github/workflows/link-check.yml`

---

## 工作流（Claude 专属）

- 跨目录 / 大批量文档变更：先 `/plan` 出计划，审查后再执行。
- 切换任务用 `/clear`，任务结束用 `/compact`。
- 拿不准的目录结构调整或分类变更先问，不自己决定。

## 工具偏好（Claude 专属）

- Shell：PowerShell（Windows 环境）。
- 搜索：优先 `rg`（ripgrep），不用 `grep`。
- 提交前用 `git diff --staged` 检查，确认无密钥 / 无 gitignore 文件混入。

> **维护提醒**：AI 同一个错误犯两次 → 立刻加一条规则。目录结构 / 分类 / 地址变更 → 同一提交更新本文件与 `AGENTS.md`。
