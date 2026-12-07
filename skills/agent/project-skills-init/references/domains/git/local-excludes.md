# 本地不跟踪与 .git/info/exclude

读入时机：需要把个人 AI 配置、本地临时或实验目录、个人文档等排除出 Git 跟踪，且这些路径不应写进共享 `.gitignore` 时；或 `git status` 反复出现只在本机存在的文件时。

## 适用范围

覆盖仓库级本地排除：落点选择、候选清单、共享与个人判定、已跟踪检查、授权追加、核对与回退。共享忽略规则与 `.gitignore` 写法归 `repository-hygiene.md`；目录位置、测试目录与产物归类归 `../structure/index.md`；文档内容与读者入口归 `../docs/index.md`；密钥处置归 `repository-hygiene.md` 与 `../operations/config-and-secrets.md`。不覆盖全局 `core.excludesFile`、`git update-index --skip-worktree`、`assume-unchanged` 与历史改写。

本册只处理「只在本机、只在当前仓库」的路径。团队共同需要忽略的生成物、依赖、共享测试与文档仍写 `.gitignore` 或保持跟踪。

## 1. 四类落点

| 内容 | 落点 | 谁需要 | 是否随仓库传播 | 典型 |
|---|---|---|---|---|
| 全队都不该跟踪的生成物、依赖、共享密钥模式 | `.gitignore` | 所有协作者 | 是 | `dist/`、`node_modules/`、`.env` |
| 只在本机当前仓库存在的个人文件 | `.git/info/exclude` | 当前工作副本 | 否 | 个人 AI 配置、临时目录、个人笔记 |
| 本机所有仓库的编辑器或系统文件 | `core.excludesFile` | 当前机器 | 否 | `.DS_Store`、`Thumbs.db` |
| 团队共享的规则、测试、正式文档、项目 Skill | 保持跟踪 | 所有协作者 | 是 | `AGENTS.md`、`tests/`、`.agents/skills/` |
| 只在私有仓维护的开发资料 | 私有仓版本控制 | 有私有远端的开发协作者 | 是（仅私有远端） | 内部 `docs/`、计划目录、`.agents/skills/` |

`core.excludesFile` 只作边界说明，本册不生成、不修改；需要时由用户自行配置。

## 2. 候选清单

候选只用于提问，不代表默认忽略；逐项确认，按实际路径写入，不按类别整批套用。

| 组 | 常见例子 | 默认判断 | 先查 | 注意 |
|---|---|---|---|---|
| AI 与 Agent 配置 | `.agents/`、`.claude/`、`.claude/settings.local.json`、`AGENTS.md`、`CLAUDE.md`、`.cursor/`、`.cursorrules`、`.windsurf/`、`.windsurfrules`、`.github/copilot-instructions.md`、`.codex/`、`GEMINI.md`、`.gemini/`、`.opencode/`、`.roo/`、`.cline/`、`.continue/`、`.aider*`、`.mcp.json` | 先问团队共享还是个人本地，默认不忽略 | `git ls-files`、目录内容、项目 Skill 产物 | `.claude/settings.local.json` 是典型本机文件，`.claude/commands/` 可能共享；`.agents/skills/` 是项目 Skill 产物，已存在或已跟踪时不得排除 `.agents/` 父目录；`AGENTS.md`、`CLAUDE.md` 已跟踪时保持跟踪 |
| 本地临时与缓存 | `tmp/`、`.tmp/`、`scratch/`、`.scratch/`、`.cache/`、`logs-local/`、`.local/` | 可作个人本地候选 | 目录是否真实存在、是否含共享文件 | 不排除团队共用的 `logs/`、`cache/` |
| 实验与本地测试 | `sandbox/`、`playground/`、`experiments/`、`tests-local/`、`fixtures/local/`、`testdata/local/` | 可作个人本地候选 | 目录内容与测试入口 | `tests/`、`test/`、`spec/`、`fixtures/` 默认保持跟踪；只有确认是个人目录且不含共享测试时才排除 |
| 本地环境覆盖 | `.env.local`、`.env.*.local`、`docker-compose.override.yml`、`compose.local.yml`、`.direnv/` | 敏感项走 `.gitignore`；非敏感覆盖可本地 | 文件是否含凭据、是否被配置读取 | `.env*` 不应只靠本地排除；凭据按密钥规则处置 |
| 依赖与虚拟环境 | `node_modules/`、`.venv/`、`venv/`、`.tox/`、`.nox/`、`vendor/` | 通常写 `.gitignore`，不因本地出现就排除 | 项目类型、锁文件、团队规则 | 本地排除不替代共享忽略；多 worktree 共用时尤其注意 |
| 个人文档与笔记 | `notes/`、`docs/local/`、`docs/drafts/`、`NOTES.local.md`、`dev-notes/`、`journal/` | 可作个人本地候选 | 是否为正式文档、是否被链接 | `docs/`、ADR、`CHANGELOG`、`CONTRIBUTING` 默认保持跟踪；只有确认是个人目录且不被共享文档引用时才排除 |
| IDE 与系统文件 | `.idea/`、`.vscode/`、`.DS_Store`、`Thumbs.db`、`desktop.ini` | 先看团队是否已有共享规则或全局忽略 | 现有 `.gitignore`、`core.excludesFile` | 团队共享的 `.vscode/settings.json` 保持跟踪 |
| 个人测试数据与本地库 | `local-data/`、`uploads-local/`、`*.sqlite`、`*.db` | 含敏感数据或团队共享时走 `.gitignore` | 数据来源、是否含个人信息 | 不把真实数据加入索引；必要时脱敏 |

依赖目录、构建产物、共享测试、正式文档与项目 Skill 不因为「本地出现过」就进本地排除；它们属于共享忽略或保持跟踪。

## 3. 判定顺序

按顺序判断，前一步成立就停止，不继续往下套。

| 顺序 | 问题 | 成立时 | 证据 |
|---|---|---|---|
| 1 | 当前目录是 Git 工作区吗 | 不是则停止，本册不适用 | `git rev-parse --is-inside-work-tree` |
| 2 | 路径已经被跟踪或已暂存吗 | 是则阻断；本地排除不会取消跟踪 | `git ls-files -- <path>`、`git diff --cached --name-only` |
| 3 | 路径是否含凭据、密钥或个人敏感数据 | 是则转 `.gitignore` 与密钥处置，不写本地排除 | 文件名、配置读取入口、扫描结果 |
| 4 | 所有协作者都不该跟踪吗 | 是则写 `.gitignore` | 构建配置、依赖清单、团队约定 |
| 5 | 只在本机当前仓库存在吗 | 是则写 `.git/info/exclude` | 用户确认、路径内容、团队成员范围 |
| 6 | 本机所有仓库都不需要吗 | 是则属于 `core.excludesFile`，本册只提示不写 | 用户说明、全局配置 |

路径同时满足多个落点时，按「共享优先、敏感优先」处理：能进 `.gitignore` 的不放本地排除；能保持跟踪的不隐藏。

## 4. 写入规范

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 路径定位 | 用 `git rev-parse --show-toplevel` 与 `git rev-parse --git-path info/exclude` 解析（必须） | 所有写入 | 命令输出 | 「先定位实际 exclude 文件，不硬编码 `.git/info/exclude`」 |
| 写入方式 | 保留原内容，只追加缺失行，不重写、不排序、不删除（必须） | 所有写入 | 原文件内容与新增行 | 「追加后记录新增行，可逐行回退」 |
| 幂等 | 已存在的模式跳过，不重复追加（必须） | 重跑或多次配置 | 原文件逐行比对 | 「相同行只保留一条」 |
| 锚定 | 仓库根路径用 `/` 开头，目录用 `/` 结尾，统一正斜杠（推荐） | 路径有歧义 | 现有规则与代表性文件 | 「按根锚定写 `/scratch/`，不写 `scratch`」 |
| 编码 | UTF-8、LF，行尾不留空格，注释用 `#`（必须） | 所有写入 | 文件字节与行尾 | 「新增行用 LF；不加 BOM」 |
| 优先级 | 共享 `.gitignore` 优先；不用 `!` 反向解锁共享规则（必须） | 已有忽略规则 | `git check-ignore -v --no-index` | 「个人规则不覆盖团队规则」 |
| 密钥 | 本地排除不是安全边界，`git add -f` 仍可加入（红线） | 有凭据或敏感文件 | 忽略规则、扫描与提交记录 | 「密钥只走 `.gitignore`、扫描与轮换」 |
| worktree | 使用解析后的实际路径；多个 worktree 共用时确认影响范围（必须） | 链接工作树 | `git rev-parse --git-path`、`git worktree list` | 「不假设 `.git` 一定是目录」 |
| 全局忽略 | 只提示 `core.excludesFile`，本册不写（可选） | 系统或编辑器文件 | `git config --get core.excludesFile` | 「全局规则由用户自行维护」 |

补充：

- 路径含空格时按 Git 忽略语法转义，并用 `git check-ignore` 验证；不要用引号代替转义。
- 行首 `#` 是注释；模式中间的 `#` 不是注释。
- 已存在的 `.git/info/exclude` 模板注释保留，不清空。
- 不把个人路径写进 `.gitignore`、`AGENTS.md`、`CLAUDE.md`、项目 Skill 或验收报告。

## 5. 已跟踪文件

| 情况 | 判断 | 处理 | 不做什么 |
|---|---|---|---|
| 已在索引 | `git ls-files -- <path>` 有输出 | 阻断，说明本地排除无效；由用户决定保持跟踪或另行移出索引 | 不自动执行 `git rm --cached` |
| 已暂存新文件 | `git diff --cached --name-only` 命中 | 先取消暂存或保持跟踪；不写本地排除 | 不把暂存内容静默移出 |
| 共享配置文件 | `AGENTS.md`、`CLAUDE.md`、`.vscode/settings.json` 等已跟踪 | 保持跟踪；个人偏好另放本地文件 | 不整目录排除 |
| 项目 Skill 产物 | `.agents/skills/` 已存在或已跟踪 | 保持跟踪；只允许 `.agents/local/` 等更窄路径 | 不排除 `.agents/` 父目录 |
| 已跟踪密钥 | 历史或索引中出现真实凭据 | 先轮换或吊销，再按 `repository-hygiene.md` 清理 | 不只加本地排除 |
| 使用 `assume-unchanged` 或 `skip-worktree` | 文件仍在索引，修改被隐藏 | 不作为本地排除替代；说明风险 | 不用它掩盖未跟踪需求 |

`git rm --cached` 只从索引移除并保留工作区文件，提交后会对所有协作者生效；它属于共享变更，必须单独确认与评审。本技能不自动执行，也不把该操作写进默认流程。

`git check-ignore --no-index` 只检查模式匹配，已跟踪路径也可能命中；是否已跟踪仍以 `git ls-files` 为准，二者必须同时核对。

## 6. 授权与写入流程

1. 阶段 2 列出候选的精确路径、落点、共享与个人判断及理由；用户在确认点 1 明确授权写入。
2. 写入前复核仓库根、`info/exclude` 实际路径、路径是否仍存在、是否已跟踪、是否敏感、是否误伤 `.agents/skills/` 或共享文件；有变化则重新确认。
3. 读取现有文件，计算缺失行，向用户展示将追加的内容；不修改已有行。
4. 只追加缺失行；写入失败时停止，报告已经追加的行，不回退到 `.gitignore`。
5. 逐条验证：`git check-ignore -v --no-index -- <path>` 的来源应为 `info/exclude`；`git status --short --ignored=matching` 显示 `!!`；`git ls-files -- <path>` 为空。
6. 在 `ACCEPTANCE.md` 记录类别、数量、授权状态与核对结果；精确路径只留在本机 `info/exclude`，不复制到报告。
7. 回退时只删除本次新增的行，不改动原有内容；重跑时先读现有文件，已存在的模式跳过。

## 7. 项目化示例

**S 单人私有工具仓**：`.claude/settings.local.json`、`.agents/local/`、`scratch/`、`notes/` 进本地排除；`AGENTS.md`、`.agents/skills/` 保持跟踪；规则 3–5 条，不建全局忽略。

**M 团队公开仓库**：`dist/`、`node_modules/`、`.env` 进 `.gitignore`；`docs/local/`、`playground/` 进本地排除；`AGENTS.md`、`CLAUDE.md`、共享测试与正式文档保持跟踪；密钥扫描与推送保护按 `supply-chain.md` 核对。

**monorepo 与 worktree**：包内共享生成物写各包 `.gitignore`；个人实验目录写实际 `info/exclude`；先用 `git rev-parse --git-path info/exclude` 确认路径，再抽查一个包内文件与一个根文件，避免只验证一处。

**已跟踪的 `AGENTS.md`**：用户希望它只在本机生效时，不排除已跟踪文件；改用个人本地规则文件，或由用户单独决定是否移出索引。`CLAUDE.md` 同理。

## 8. 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 把 `.agents/` 整目录加入本地排除 | 隐藏 `.agents/skills/` 项目 Skill 产物 | 只排除 `.agents/local/` 等个人子路径 |
| 把个人 AI 配置写进 `.gitignore` | 所有协作者看到无关规则 | 个人路径进 `info/exclude`，共享规则留在 `.gitignore` |
| 用 `info/exclude` 保护 `.env` 或密钥 | 产生虚假安全感，`git add -f` 仍可泄露 | 密钥进 `.gitignore`、扫描与轮换流程 |
| 已跟踪文件只加本地排除 | 文件仍在索引，提交仍会带出 | 先由用户决定是否 `git rm --cached`，再验证 |
| 硬编码 `.git/info/exclude` | worktree 或子目录下写错文件 | 用 `git rev-parse --git-path` |
| 用 `assume-unchanged` 代替排除 | 修改被隐藏，切换分支后状态漂移 | 明确跟踪策略，不用它掩盖 |
| 未确认共享就把 `tests/` 或 `docs/` 排除 | 共享测试与正式文档被隐藏 | 先确认归属；共享则保持跟踪，个人目录再排除 |
| 未经确认直接写入 | 误伤共享文件，难以回退 | 确认点 1 列清单与授权，写入前复核 |
| 把个人路径复制进 `ACCEPTANCE.md` | 个人目录随仓库传播 | 报告只写类别、数量与核对结果 |
| 把私有开发资料加入本地排除当作公开隔离 | 资料在私有仓历史里仍在；公开范围并未改变 | 保持私有仓跟踪，公开范围由清单与发行提取控制 |

## 9. 核对

```bash
git rev-parse --show-toplevel
git rev-parse --git-path info/exclude
git ls-files -- <path>
git diff --cached --name-only
git check-ignore -v --no-index -- <path>
git status --short --ignored=matching
```

`git check-ignore` 返回 0 表示命中忽略，返回 1 表示未命中；核对时同时看来源文件与行号，不只看退出码。

## 10. 边界与指针

- 共享忽略规则、`.gitignore` 写法、已跟踪文件解绑与历史清理归 `repository-hygiene.md`。
- 目录位置、测试目录、产物与生成物归类归 `../structure/index.md` 与 `../structure/cross-cutting-assets.md`。
- 文档内容与读者入口归 `../docs/index.md`；README、CONTRIBUTING、CHANGELOG 的写法不归本册。
- 密钥、配置分层与生产注入归 `../operations/config-and-secrets.md`；仓库侧扫描与供应链入口归 `supply-chain.md`。
- 全局忽略 `core.excludesFile`、`skip-worktree`、`assume-unchanged` 与历史改写不在本册范围。
- 私有开发资料与公开范围的划分归 `dual-repository.md`；本册只管只在本机存在的路径。

## 11. 落地参考（核验日期 2026-12-07）

- Git 的忽略优先级从高到低为：命令行、`.gitignore`、`$GIT_DIR/info/exclude`、`core.excludesFile`；`.gitignore` 的规则优先于本地排除，不能用本地排除反向解锁共享规则。
- `git rev-parse --git-path info/exclude` 用于解析实际路径；`--path-format=absolute` 在支持的 Git 版本上可直接得到绝对路径，旧版本按仓库根拼接。
- `git check-ignore -v --no-index` 可检查已被跟踪或尚未跟踪路径的匹配来源；`--no-index` 不改变索引。
- AI 与 Agent 配置文件名随工具版本变化，候选清单只用于提问，写入前以实际路径与用户确认为准。
