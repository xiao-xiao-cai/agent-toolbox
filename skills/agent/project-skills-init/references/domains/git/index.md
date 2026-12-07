# Git 仓库管理（模块入口）

读入时机：命中分支、提交、推送、PR、合并、回滚、tag、发布、双远端、公开范围、hook、仓库卫生、本地排除、保护规则、签名或大文件时。

## 先选分册（基础三册 = `repository-hygiene`、`commits`、`push-and-sync`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有受 Git 管理的项目 | 基础三册 | `branching`、`recovery-and-incidents`（撤销/回滚/事故） | — |
| 有本地 AI 配置、临时或实验目录、个人文档 | 基础三册 + `local-excludes` | `branching` 按需 | — |
| 团队协作或公开仓库 | 基础三册 + `branching`、`pull-requests`、`platform-and-permissions` | `supply-chain` | — |
| 单人私有、无发布 | 基础三册 | `branching`（最小集）、`recovery-and-incidents`（按需）、`supply-chain`（仅密钥与 Actions） | PR、CODEOWNERS、合并队列、发布证明 |
| 同一项目有公开与私有两个远端（公开发行、私有开发） | 基础三册 + `dual-repository`、`branching`、`release-and-tags`、`platform-and-permissions` | `local-excludes`（私有开发资料与个人文件）、`supply-chain`（公开仓安全入口） | — |
| 有发布产物（库、CLI、容器、二进制） | 基础三册 + `release-and-tags`、`supply-chain` | `branching`（版本分支）、`platform-and-permissions`（不可变发布、环境） | — |
| 外部贡献者、fork 流程 | 基础三册 + `pull-requests`、`platform-and-permissions`、`commits`（DCO/CLA） | `branching`、`supply-chain` | — |
| 多版本并行维护 | 基础三册 + `branching`（release 分支）、`release-and-tags`（支持矩阵/EOL） | `platform-and-permissions` | — |
| monorepo、多发布单元 | 基础三册 + `release-and-tags`（发布单元）、`branching`（命名）、`platform-and-permissions`（CODEOWNERS） | `supply-chain` | — |
| 高安全、受监管、有二进制分发 | 基础三册 + `platform-and-permissions`、`supply-chain`、`recovery-and-incidents` | `release-and-tags`、`branching` | — |

公开仓库即使单人维护，也建议保留 `platform-and-permissions` 与 `supply-chain` 的密钥、依赖与 Actions 入口；`pull-requests`、`branching` 的保护规则可按是否需要评审裁剪。

双远端项目先确认公开内容是否为私有内容的安全子集：成立时按 `dual-repository.md` 配推送默认值与发行提取，公开范围不靠忽略规则；不成立时改用两个独立克隆或公开上游加私有补丁。

选型的档位、证据与压缩规则见技能根的 `references/adaptation.md`；本页只负责把画像映射到分册。

## 管什么、不管什么

管：变更如何从本地到主干（分支、提交、推送、PR、合并、冲突、合并后清理）；仓库身份与发布（tag、SemVer、CHANGELOG、发布记录、EOL、不可变发布）；公开与私有双仓库的公开范围、推送目标与发行提取；仓库卫生（共享忽略、本地排除、属性、密钥、大文件、LFS、子模块、worktree、可执行位）；仓库级权限与安全（保护规则、角色、CODEOWNERS、签名、Actions 固定、依赖更新、密钥扫描、发布证明）。

不管：审查维度与阻塞级别归 `../review/index.md`；CI 流水线设计、构建、部署、环境、监控与数据迁移归 `../operations/index.md`；issue/标签/triage/治理/许可/社区度量留给后续模块；文档内容与读者入口归 `../docs/index.md`；根目录清单、协作文件位置、目录与文件命名、产物与生成物归类、归档与迁移归 `../structure/index.md`；代码格式与语言写法归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`。

## 取证清单

只读核对，按实际可取得的权限记录；平台设置不可读时标 `[待确认]`，不用本地配置推断平台强制。

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 分支与远端 | 默认分支、跟踪关系、长期分支、命名、清理状态 | `git symbolic-ref refs/remotes/origin/HEAD`、`git branch -a -vv`、`git remote -v` |
| 远端与公开范围 | 远端数量与角色、默认推送、公开基线、公开路径清单、发行工作树、平台可见性 | `git remote -v`、`git config --get remote.pushDefault`、`git config --get-regexp '^branch\.'`、`git branch -vv`、`git worktree list`、发行文档、`gh repo view <owner>/<repo> --json visibility` |
| 历史与合并 | 提交格式、合并方式、典型 PR、是否有直推 | `git log --oneline --graph -30`、`git log --merges -20` |
| tag 与发布 | tag 格式、annotated/轻量、是否有移动、发布文档 | `git tag -n`、`git describe --tags`、release 记录、CHANGELOG |
| 仓库配置 | 忽略、本地排除、属性、编辑器配置、提交模板、hook、提交校验 | `.gitignore`、`.git/info/exclude`、`.gitattributes`、`.editorconfig`、`.gitmessage`、`.husky/`、commitlint 配置 |
| 本地排除 | 个人 AI 配置、临时目录、个人文档的排除与误伤 | `git rev-parse --git-path info/exclude`、`git check-ignore -v --no-index -- <path>`、`git ls-files -- <path>` |
| 协作文件 | 贡献指南、PR/issue 模板、安全策略、代码所有者、依赖更新（位置与清单规则归结构模块） | `CONTRIBUTING`、`.github/`、`CODEOWNERS`、`dependabot.yml`、 |
| 平台策略 | 保护规则、必需检查、合并方式、tag 保护、环境、权限 | 平台设置；不可读时记录缺什么权限 |
| 风险面 | 密钥、大文件、LFS、子模块、生成物、CRLF | `git status --short --untracked-files=all`、`git ls-files --eol`、`git lfs ls-files`、`git submodule status` |

## 交互提问

证据不足时读 [questions.md](questions.md)，按 4 轮推进：画像 → 变更通道 → 发布身份 → 保护与例外；命中本地个人文件时加问本地忽略门禁，命中双远端时加问拓扑、公开清单与发行提取。每轮 1–3 个，只问当前门禁阻塞的；答完即停，答复写进选型表与决策记录。能从仓库读到的先读，不问。

## 生成步骤

1. 写画像：规模、公开度、协作、平台、发布、产物、仓库形态、合规、用户需求；未知项标待确认。
2. 按上表选分册；简单项目 2–3 个，团队/公开/发布项目通常 6–8 个，分批读取，不一次读全模块。
3. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`，通用规范默认 `[建议]`，用户采纳记 E1。
4. 压缩成 5–12 条规则；工具能查的写机制与例外，不抄格式；固定命令写进完成条件。
5. 把模块、分册、选中条目、未选理由写进 `ACCEPTANCE.md` 选型表，用户确认后落盘。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [repository-hygiene.md](repository-hygiene.md) | 改忽略/属性/编辑器配置、清密钥、处理大文件/LFS/子模块、检查文件模式时 |
| [local-excludes.md](local-excludes.md) | 配置个人 AI 配置、本地临时或实验目录、个人文档的 `.git/info/exclude` 排除时 |
| [branching.md](branching.md) | 选分支模型、命名、切分支、设保护、清理分支、处理脏工作区时 |
| [dual-repository.md](dual-repository.md) | 同一项目有公开与私有两个远端，定公开范围、推送目标、发行提取或处理误推时 |
| [commits.md](commits.md) | 写提交信息、拆分提交、签名、DCO/CLA、配置提交校验时 |
| [push-and-sync.md](push-and-sync.md) | 推送、拉取同步、force push、冲突、权限或 hook 失败时 |
| [pull-requests.md](pull-requests.md) | 建 PR、写模板、拆大小、选合并方式、处理合并队列或冲突时 |
| [release-and-tags.md](release-and-tags.md) | 定版本、写 CHANGELOG、打 tag、发布、维护支持矩阵/EOL 时 |
| [recovery-and-incidents.md](recovery-and-incidents.md) | 撤销、回滚、改写历史、密钥泄露、tag 被移动、账号被入侵时 |
| [platform-and-permissions.md](platform-and-permissions.md) | 配置保护规则、角色权限、CODEOWNERS、必需检查、环境与审计时 |
| [supply-chain.md](supply-chain.md) | 固定 Actions、配置依赖更新、密钥扫描、发布证明、处置供应链事件时 |

## 建 Skill 判定

- 只有一条提交格式或「主干 + PR」约定：写进 AGENTS.md，格式交给 commitlint 或等价工具。
- 分支、PR、发布、回滚各有多条判断或例外，且操作不可逆：建 Skill；平台检查写进完成条件。
- 仓库卫生能被 hook 或 CI 完全判定：写机制与例外，不建大段规则。
- 只有少量个人路径要排除：直接按 `local-excludes.md` 配置并记录，不因该需求单独建 Skill；需要跨模块判断或写入规则时再建。
- 有公开与私有两个远端、公开范围或发行提取需要判断：并入 Git 技能写成规则，不单独建第二个 Git 技能；公开外发不可逆，写成 `[强制]` 前先核对清单与基线机制。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把模块全量搬进项目 Skill | 入口膨胀，触发后难执行 | 按画像选 5–12 条 |
| 把通用规范直接标 `[强制]` | 规则失去项目依据 | 转 `[建议]`，或请用户采纳并记 E1 |
| 把平台文档抄进规则 | 平台改版即失效 | 写判断与核对入口，细节放分册「落地参考」 |
| 只按「有 PR」判断团队规模 | 选到不适用的保护与发布规则 | 先写画像，再选分册 |
| 平台设置不可读却写「已强制」 | 虚假证据 | 标 `[待确认]`，写明缺什么 |
| 只写提交格式，不管合并方式 | 压缩后提交信息失真 | 同时核对 PR 标题与合并策略 |
| 把个人 AI 配置写进 `.gitignore` | 全队看到无关规则 | 个人路径进 `info/exclude`，共享规则留在 `.gitignore` |
| 整目录排除 `.agents/` | 隐藏 `.agents/skills/` 项目 Skill 产物 | 只排除 `.agents/local/` 等个人子路径 |
| 已跟踪文件只加本地排除 | 文件仍在索引，提交仍会带出 | 先由用户决定是否移出索引，再验证 |
| 把本地排除当密钥保护 | `git add -f` 仍可泄露 | 密钥走 `.gitignore`、扫描与轮换 |
| 把双仓库当单远端 | 只配 `origin`，公开与开发基线混用 | 按 `dual-repository.md` 配两个远端、推送默认值与分支跟踪 |
| 用忽略规则隔离私有文件 | 已跟踪文件仍随推送送出，历史也仍在 | 公开范围用显式清单加发行提取控制 |
| 公开清单与实际文件树不一致 | 公开仓缺文件或多出私有文件 | 发行前核对 `git ls-tree` 与清单 |

## 来源与核验

内容整理自 Conventional Commits 1.0.0、Semantic Versioning 2.0.0、Keep a Changelog 1.0.0、Git 官方文档（配置、worktree、filter-repo）、GitHub Docs、SLSA 等公开规范，并参考 2026-12-05 版开源仓库管理调研稿与双仓库项目实践。平台能力、工具版本与规则清单以「落地参考」标注的核验日期为准；生成前复核当前文档，不把核验日期当作永久有效。
