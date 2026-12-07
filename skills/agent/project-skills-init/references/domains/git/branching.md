# 分支策略与生命周期

读入时机：选分支模型、定默认分支、命名或切分支、设主干保护、处理分支同步、清理分支或脏工作区时。

## 适用范围

覆盖分支从创建到删除的完整生命周期：工作流选型、默认分支与迁移、命名、存活期、同步、主干保护策略、merge queue、合并后清理、脏工作区处理。保护规则的平台配置归 `platform-and-permissions.md`；审查质量归 `../review/index.md`；版本与 tag 语义归 `release-and-tags.md`。

## 规范

### 1. 工作流选型

| 模型 | 长期分支 | 适用条件 | 主要成本 | 不适用 |
|---|---|---|---|---|
| Trunk-based | `main` | 小团队、CI 成熟、持续部署、能用特性开关隐藏未完成功能 | 依赖测试与发布自动化 | 无 CI、长期大特性、需人工验收 |
| GitHub Flow | `main` | 大多数 Web、库、应用；持续交付 | 依赖 PR 与 CI 质量 | 需要并行维护多个已发布版本 |
| Git Flow | `main` + `develop` | 同时满足：有多个版本长期维护，且发布按周/月而非按提交 | 分支同步与合并冲突多 | 单一版本、按提交发布 |
| Forking | `main` + 版本分支 | 外部贡献者无写权限、超大社区 | 上游同步与 PR 治理成本 | 小团队同仓协作 |
| 双基线（公开发行 + 私有开发） | `<public>/main` + `<private>/develop` | 公开与私有双远端；公开内容需与开发历史隔离 | 跨基线回合与公开清单维护 | 只有一个远端，或公开内容不是私有子集 |

默认选 GitHub Flow。Git Flow 只在「多版本长期维护」与「周期发布」同时成立时采用；多数项目只承担了它的成本，没有用到它的收益。trunk-based 要求更强的 CI 与开关能力，不因「看起来先进」而选。

### 2. 默认分支与迁移

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 默认分支 | 新仓库用 `main`（推荐）；存量按现状记录 | 所有仓库 | `git symbolic-ref refs/remotes/origin/HEAD`、平台设置 | 「从 `main` 建主题分支」 |
| `master` 迁移 | 改名需同步 CI 触发、保护规则、脚本、文档链接、徽章与开放 PR（必须） | 存量仓库 | 搜索 `master` 引用、平台规则 | 未获批准时只列差距，不直接改名 |
| 分支保护 | 默认分支必须开启保护（团队/公开仓库必须；单人推荐） | 有共享远端 | 平台规则、贡献指南 | 「主干只经 PR 合入」 |
| 直推例外 | 单人项目可直推，但保留提交核对与备份（可选） | 单人、无评审 | 提交历史、贡献指南 | 「直推前核对暂存差异；重大改动仍走 PR」 |

### 3. 命名

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 格式 | `<type>/<issue-id>-<slug>`（推荐） | 使用主题分支 | 现有分支名、贡献指南 | 「从 `main` 建 `fix/<issue>-<slug>`」 |
| 前缀枚举 | `feat`、`fix`、`hotfix`、`docs`、`chore`、`refactor`、`perf`、`test`、`build`、`ci`（推荐） | 所有项目 | 已有分支命名 | 固定一套，不混用 `feat/` 与 `feature/` |
| 字符集 | 小写 ASCII、kebab-case、无空格与中文（必须） | 所有项目 | 分支名、CI 变量、URL | 「slug 用 1–5 个英文词」 |
| issue 号 | 有单号时带上，便于关联；单人可省略（可选） | 有 issue 系统 | 现有分支与 issue | 「有单号时写 `<type>/<id>-<slug>`」 |
| 个人前缀 | 不用个人姓名作常态前缀；仅限项目明确的个人沙箱分支（推荐） | 核心成员直推主仓 | 分支清单、贡献指南 | 「个人沙箱分支单独约定，不混入主题分支」 |
| 版本分支 | `release/<version>` 用于发布准备，`release-x.y` 用于长期维护（可选） | 版本化项目 | tag、发布记录 | 「release 分支从公开 `main` 拉出，只含提取后的公开文件，打 tag 后删除」 |

### 4. 生命周期

| 类型 | 起点 | 终点 | 目标存活期 | 合并后 |
|---|---|---|---|---|
| `feature/*` | `main` | `main` | 1–7 天 | 删除 |
| `fix/*` | `main` | `main` | 1–3 天 | 删除 |
| `hotfix/*` | 最新 tag | `main` + 维护分支 | 不超过 24 小时 | 删除 |
| `release/*` | 公开 `main` | 公开 `main`（打 tag） | 1–3 天验证期 | 打 tag 后删除 |
| `release-x.y` | `release/*` 或 tag | 仅 cherry-pick | 数月至数年 | EOL 后删除或归档 |
| `main` | — | — | 永久 | 保留 |

存活期是诊断信号，不是考核指标：超期分支通常意味着需求未收敛、评审阻塞或分支承担了多个目标；应拆分、关闭或重新界定，不用反复 rebase 续命。长期不合并的分支要评估是否改为特性开关或拆成多个可独立合入的 PR。

### 5. 同步与脏工作区

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 切分支前同步 | 先从远端默认分支创建，不在陈旧本地分支上切（必须） | 所有项目 | 分支跟踪关系、现有提交 | 「`git fetch` 后从 `origin/main` 切出」 |
| 更新方式 | PR 分支优先 rebase 保持线性；有合并队列时按队列要求（推荐） | 有 PR | 平台设置、现有历史 | 「更新分支后重跑受影响检查」 |
| 合并主干入分支 | 仅在线性历史不适合或冲突复杂时使用，并在 PR 说明（可选） | 长分支、多人协作 | 历史形态、贡献指南 | 「合并后不丢失双方意图，重跑检查」 |
| force push | 只对个人主题分支使用 `--force-with-lease`；共享分支禁止（必须） | 改写 PR 分支 | 保护规则、分支所有者 | 「改写前通知评审者，改写后重跑检查」 |
| 脏工作区 | 切换前用 stash、WIP 提交或 worktree 保留改动（必须） | 工作区有未提交改动 | `git status --short` | 「不带着未提交改动切分支或 rebase」 |
| 分叉处理 | 先看清 ahead/behind，再决定 merge 或 rebase（必须） | 本地与远端分叉 | `git status -sb`、`git log` | 「不盲目 `pull` 产生合并提交」 |

### 6. 主干保护策略

按规模与公开度选规则；平台不可读时标 `[待确认]`，不把本地配置当作平台强制。

| 规则 | 建议设置 | 适用档位 | 理由 |
|---|---|---|---|
| Require a pull request | 开启 | S 推荐，M/L 必须 | 主干变更可审查 |
| 必需批准数 | M 取 1，L 取 2 | M/L 必须 | 降低单点失误 |
| Dismiss stale approvals | 开启 | M/L | 新提交后旧批准失效 |
| Require review from Code Owners | 开启（配合 CODEOWNERS） | L | 敏感路径必须由责任人审查 |
| Require all comments resolved | 开启 | M/L | 未决讨论不进入主干 |
| Require status checks | 严格模式，分支须最新 | 必须 | 防止在旧基线上通过的检查 |
| Block force pushes | 开启 | 必须 | 保护共享历史 |
| Restrict deletions | 开启 | 必须 | 防止误删主干 |
| Require linear history | 开启（配合 squash/rebase） | 推荐 | 历史可读、可回退 |
| Require signed commits | 开启（有发布产物或受监管） | 推荐 | 提交来源可验证 |
| Require code scanning | 开启（启用扫描后） | 推荐 | 阻断已知模式 |
| Require secret scanning | 开启（平台支持时） | 推荐 | 阻断凭据入库 |

补充约束：

- **绕过（bypass）**只授予机器人账号与应急角色，不授予个人常态权限；每次绕过在 PR 或事故记录中留痕。
- **tag 保护**另设规则：限制更新、删除与强推；已发布 tag 的语义与不可变发布见 `release-and-tags.md`。
- **检查项最小集**只把 lint、test、security、build 设为必需；检查名变更时同步规则，否则 PR 会等待一个永不出现的检查。
- **平台差异**：GitHub 用 Rulesets（可与旧 branch protection 叠加，按最严格生效）；GitLab 用 protected branches 与 push rules；Gitea/Forgejo 能力较弱，需要外部 CI 补足。配置细节见 `platform-and-permissions.md`。

### 7. Merge queue

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 启用条件 | 同一分支日均合并 PR 超过 5 个，且必需检查含集成测试（推荐） | 高并发主干 | 合并频率、CI 时长 | 「启用合并队列，减少反复 rebase」 |
| 工作流事件 | 工作流必须监听 `merge_group`（必须） | 使用 merge queue | CI 配置 | 「`on:` 同时包含 `pull_request` 与 `merge_group`」 |
| 分支模式 | 队列分支模式不使用通配符（必须） | 使用 merge queue | 平台设置 | 「`release/*` 不用于队列」 |
| 合并方式 | 在队列设置中统一指定，不能按 PR 选择（必须） | 使用 merge queue | 平台设置 | 「仓库只保留一种合并方式」 |

### 8. 合并后清理

- 合并成功后删除主题分支；本地用 `git branch -d`，不用 `-D` 跳过合并检查。
- 用 `git fetch --prune` 清理远端已删除分支的追踪引用；平台可开启合并后自动删除。
- 未合并的分支不删除；先确认是否仍有工作，或转为关闭并保留说明。
- 长期堆积的分支按命名、最后提交时间和关联 PR 盘点；批量清理前取得用户确认。

## 核对

```bash
git symbolic-ref refs/remotes/origin/HEAD
git branch -a -vv
git branch --merged origin/main
git status -sb
git log --oneline --graph --decorate -20
git remote show origin
```

平台保护规则在网页或 API 读取；只读本地配置不能证明远端强制。

## 项目化示例

**S 单人私有工具仓**：`main` + 主题分支；不强制 PR；保留默认分支保护与提交前核对；合并后删除分支。规则 2–3 条，重点在「从最新 `main` 切出」与「不 force push 共享分支」。

**M 团队仓库**：GitHub Flow；`main` 保护，1 名批准、必需检查、禁强推、禁删；PR 分支 rebase 更新；合并后自动删分支。规则引用平台设置与检查名。

**多版本库**：`main` + `release-x.y`；hotfix 从最新 tag 拉出，同时回合 `main` 与维护分支；`release-x.y` 只接受 cherry-pick；EOL 后归档。版本支持矩阵归 `release-and-tags.md`。

**双远端（公开发行 + 私有开发）**：`<private>/develop` 日常开发，`<public>/main` 只接发行 PR；发行分支从公开基线建、按公开清单提取；合并后回合开发分支并清理发行分支。规则 3–5 条，细节归 `dual-repository.md`。

**monorepo**：分支规则按仓库统一；CODEOWNERS 按包路径；release 分支与 tag 按发布单元；不按包拆分支，避免同步成本。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 长期存活的巨型功能分支 | 冲突多、评审难、集成风险高 | 拆成可独立合入的 PR，或用特性开关 |
| 用 Git Flow 但没有多版本 | 多一条长期分支与同步成本 | 改 GitHub Flow 或 trunk-based |
| 在 `main` 上直接提交后推送 | 绕过评审与检查 | 建主题分支走 PR；单人项目至少保留核对 |
| 基于陈旧本地 `main` 切分支 | 带入过期基线，CI 结果失真 | 先 `fetch`，从 `origin/main` 切出 |
| 对共享分支 force push | 覆盖他人提交，历史不可恢复 | 用 `--force-with-lease` 仅改写个人分支 |
| 用个人姓名作分支前缀 | 无法判断用途，人员变动后失义 | 用类型前缀 + 主题 slug |
| 保护规则只写在文档里 | 平台未强制，压力下被绕过 | 规则落到平台设置，文档写入口 |
| 把私有开发分支直接合并到公开 `main` | 私有提交与资料进入公开历史，无法撤回 | 从公开基线建发行分支，按公开清单提取后再合并 |
| 合并后不删分支 | 分支堆积，盘点成本上升 | 合并后删除，定期 `fetch --prune` |

## 边界与指针

- 保护规则的平台配置、角色与绕过名单归 `platform-and-permissions.md`。
- 审查维度、批准意见与阻塞级别归 `../review/index.md`；本页只管分支与合并通道。
- tag 格式、发布流程与支持矩阵归 `release-and-tags.md`。
- 撤销、回滚与历史改写归 `recovery-and-incidents.md`。
- 公开与私有两个远端的基线划分、推送默认值与发行提取归 `dual-repository.md`；本页只写分支与合并通道。
- 目录与文件命名归 `structure/index.md`；分支名、提交 scope、tag 名归本模块。

## 落地参考（核验日期 2026-12-05）

- GitHub 以 Rulesets 为主，旧 branch protection 仍可共存，按最严格规则聚合；新仓库优先 Rulesets。
- Merge queue 的可用范围、套餐与分支限制以平台当前文档为准；工作流缺少 `merge_group` 会导致队列中的 PR 永久等待。
- GitLab 的 protected branches、merge trains 与 approval rules 与 GitHub 不是逐项等价；迁移时逐条核对。
- 顶级项目的分支结构可参考「默认分支 + 版本分支 + 主题分支」，但版本分支的生命周期应与产品支持周期对齐。
