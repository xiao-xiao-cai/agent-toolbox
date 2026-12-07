# Git 技能更新检查表

读入时机：阶段 1–2。先读 `update-contract.md` 的取证与处置规则；本文件只列 Git 领域的边界、取证、覆盖与缺口。

## 目录

- [1. 域边界](#1-域边界)
- [2. 取证清单](#2-取证清单)
- [3. 覆盖清单](#3-覆盖清单)
- [4. 常见缺口与过度](#4-常见缺口与过度)
- [5. 更新取舍](#5-更新取舍)
- [6. 验收要点](#6-验收要点)
- [7. 可选延伸](#7-可选延伸)

## 1. 域边界

管：变更如何从本地到主干（分支、提交、推送、PR、合并、冲突、合并后清理）；仓库身份与发布（tag、SemVer、CHANGELOG、发布记录、EOL、不可变发布）；公开与私有双仓库的公开范围、推送目标与发行提取；仓库卫生（共享忽略、本地排除、属性、密钥、大文件、LFS、子模块、worktree、可执行位）；仓库级权限与安全（保护规则、角色、CODEOWNERS、签名、Actions 固定、依赖更新、密钥扫描、发布证明）。

不管：审查维度与阻塞级别 → review；CI 流水线、构建、部署、环境、监控与数据迁移 → operations；公开 README、CHANGELOG 的内容与文档读者入口 → docs；根目录清单、协作文件位置、公开路径归位、目录与文件命名、产物分类 → structure；代码格式与语言写法 → code-style。

识别：description 提到分支、提交、推送、PR、合并、tag、发布、公开范围、忽略、hook、CODEOWNERS、LFS、子模块、签名或保护规则时，属于本域。

## 2. 取证清单

只读核对，按实际可取得的权限记录；平台设置不可读时标 `[待确认]`，不用本地配置推断平台强制。

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 分支与远端 | 默认分支、跟踪关系、长期分支、命名、清理状态 | `git symbolic-ref refs/remotes/origin/HEAD`、`git branch -a -vv`、`git remote -v` |
| 远端与公开范围 | 远端数量与角色、默认推送、公开基线、公开路径清单、发行工作树、平台可见性 | `git remote -v`、`git config --get remote.pushDefault`、`git config --get-regexp '^branch\.'`、`git worktree list`、发行文档、`gh repo view <owner>/<repo> --json visibility` |
| 历史与合并 | 提交格式、合并方式、典型 PR、是否有直推 | `git log --oneline --graph -30`、`git log --merges -20` |
| tag 与发布 | tag 格式、annotated 或轻量、是否被移动、发布文档 | `git tag -n`、`git describe --tags`、release 记录、CHANGELOG |
| 仓库配置 | 忽略、本地排除、属性、编辑器配置、提交模板、hook、提交校验 | `.gitignore`、`.git/info/exclude`、`.gitattributes`、`.editorconfig`、`.gitmessage`、`.husky/`、commitlint 配置 |
| 本地排除 | 个人 AI 配置、临时目录、个人文档的排除与误伤 | `git rev-parse --git-path info/exclude`、`git check-ignore -v --no-index -- <path>`、`git ls-files -- <path>` |
| 协作文件 | 贡献指南、PR/issue 模板、安全策略、代码所有者、依赖更新（位置与清单规则归 structure） | `CONTRIBUTING`、`.github/`、`CODEOWNERS`、`dependabot.yml` |
| 平台策略 | 保护规则、必需检查、合并方式、tag 保护、环境、权限 | 平台设置；不可读时记录缺什么权限 |
| 风险面 | 密钥、大文件、LFS、子模块、生成物、CRLF | `git status --short --untracked-files=all`、`git ls-files --eol`、`git lfs ls-files`、`git submodule status` |
| 版本控制状态 | 技能目录是否被忽略、是否有历史或上次版本 | `git check-ignore -v -- <path>`、`git ls-files -- <path>`、`git log --oneline -- <path>` |

## 3. 覆盖清单

| 子域 | 项目 Git 技能应回答的决定 | 证据 |
|---|---|---|
| 分支 | 默认分支、长期分支、命名、从哪切、何时清理、脏工作区怎么办 | 分支列表、合并历史、CONTRIBUTING |
| 提交 | 格式、类型、语言、正文、脚注、拆分、签名、DCO/CLA、校验 | `git log`、commitlint、`.gitmessage` |
| 推送与同步 | 推送时机、`--force-with-lease`、拉取策略、冲突处理、hook 失败 | 远端、CI、历史 |
| PR 与合并 | 是否必须 PR、模板、大小、合并方式、批准数、合并队列 | 平台设置、PR 历史、贡献指南 |
| 发布与 tag | SemVer 或 CalVer、tag 格式与类型、不可变发布、CHANGELOG、发布流程、EOL、monorepo 版本 | tag、发布记录、CHANGELOG |
| 双仓库与公开范围 | 公开基线、开发基线、默认推送目标、发行提取方式、公开路径清单、私有资料归属、公开侧 CI 依赖 | 远端与配置、`git worktree list`、发行文档、`git ls-tree` |
| 仓库卫生 | 共享忽略、本地排除、属性、编辑器配置、密钥、大文件/LFS、子模块、worktree、可执行位 | `.gitignore`、`info/exclude`、`.gitattributes`、`git status`、`git ls-files --eol` |
| 权限与保护 | 保护规则、角色、CODEOWNERS、必需检查、环境、审计、签名 | 平台设置、CODEOWNERS、workflow |
| 供应链 | Actions 固定、依赖更新、密钥扫描、发布证明、供应链事件 | workflow、锁文件、dependabot、安全设置 |
| 恢复与事故 | 撤销、回滚、改写历史、密钥泄露、tag 被移动、账号被入侵 | 事故记录、发布文档、平台审计 |

必查：分支、提交、推送、PR/合并、仓库卫生；有发布产物时加发布与 tag；有公开与私有两个远端时加双仓库与公开范围；团队或公开仓库加权限与保护；高安全加供应链与恢复。

## 4. 常见缺口与过度

| 类型 | 信号 | 改法 |
|---|---|---|
| 缺口 | 只写提交格式，不写合并方式与 PR 标题 | 同时核对 PR 标题、合并策略与压缩后提交信息 |
| 缺口 | 没有默认分支、长期分支与清理规则 | 写命名、切出、合并后删除、脏工作区处理 |
| 缺口 | 没有发布或 tag 规则，或只有「打 tag」一句 | 写版本语义、tag 格式与类型、不可变发布、CHANGELOG、发布流程 |
| 缺口 | 没有密钥、大文件、LFS、子模块与 CRLF 的处理 | 写扫描、忽略、LFS 策略、行尾属性与例外 |
| 缺口 | 没有保护规则、必需检查、CODEOWNERS 或例外 | 平台可读时写规则；不可读标待确认 |
| 缺口 | 只按单个 `origin` 取证，没发现第二个远端与默认推送目标 | 补 `git remote -v`、pushdefault 与分支跟踪核对 |
| 缺口 | 有公开发行却没有公开路径清单或提取方式 | 写清单维护、基线核对与发行提取 |
| 过度 | 把通用 Git 规范直接标 `[强制]` | 无 E1/E2 转 `[建议]` 或待确认；用户采纳记 E1 |
| 过度 | 用忽略规则或本地排除隔离私有内容 | 公开范围用清单与发行提取控制；忽略规则不筛选推送 |
| 过度 | 把私有开发资料写成「待删除」 | 保持私有仓跟踪，不进公开清单 |
| 过度 | 把平台文档整段抄进规则 | 写判断与核对入口，细节留模块「落地参考」 |
| 过度 | 把个人 AI 配置写进 `.gitignore` | 个人路径进 `info/exclude`，共享规则留 `.gitignore` |
| 过度 | 整目录排除 `.agents/` | 会隐藏项目技能产物；只排除个人子路径 |
| 过度 | 已跟踪文件只加本地排除 | 先由用户决定是否移出索引，再验证 |
| 过度 | 把本地排除当密钥保护 | 密钥走 `.gitignore`、扫描与轮换 |
| 过度 | 只按「有 PR」判团队规模 | 先写画像，再选保护与发布规则 |

## 5. 更新取舍

- 进本次：仓库实际证据支持、且触发本次变更的规则；用户明确采纳的通用红线。
- 进待建立：平台能力不可读、发布流程未落地、密钥扫描未配置；写建立条件与当前替代。
- 转交：PR 审查维度 → review；CI 流水线与部署 → operations；公开路径归位 → structure；公开 README 与 CHANGELOG 内容 → docs；代码格式 → code-style。
- 删除前问：整条 Git 规则、保护规则、发布规则；删除需用户明确同意，并同步索引与台账。

## 6. 验收要点

- L0：命令与路径存在；tag、分支、公开路径示例是真实值或 `<...>` 占位；链接可解析。
- L1：只看 description 能否从「更新 Git 规则」「更新 testing 技能」「初始化技能集」中选对。
- L2：用一个真实 Git 任务验证规则可执行；双仓库项目用一次发行提取验证公开范围与推送目标；平台设置不可读时写「待确认」而不是「已强制」。
- 集合：一个 Git 决定只在一个技能写成完整规范；公开范围与发行提取归本域，review、operations、structure、docs 只写最小条件。

## 7. 可选延伸

需要规范原文时，读同仓 `skills/agent/project-skills-init/references/domains/git/` 的对应分册，双仓库读 `dual-repository.md`；未安装 `project-skills-init` 时以本文件为准。
