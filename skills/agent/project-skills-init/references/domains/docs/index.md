# 文档维护（模块入口）

读入时机：命中多份读者文档、README、ADR、CHANGELOG、文档站、生成文档、多语言入口或文档同步争议时。

本模块是文档内容与读者规范，不是项目规则。先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条；文档站的目录组织与 Diátaxis 归类归 `../structure/document-repo.md`。

## 先选分册（基础两册 = `readers-and-ownership`、`readme-adr-and-changelog`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有有读者文档的项目 | 基础两册 | `doc-sites-and-sync` | — |
| 只有 README 的小项目 | 基础两册 | — | 文档站 |
| 有对外文档站或知识库 | 基础两册 + `doc-sites-and-sync` | — | — |
| 有 API 文档或生成文档 | 基础两册 + `doc-sites-and-sync` | — | — |
| 库、SDK、CLI | 基础两册 | `doc-sites-and-sync` | — |
| 多版本文档、多语言入口 | 基础两册 + `doc-sites-and-sync` | — | — |
| 多团队、外部贡献者 | 基础两册 + `doc-sites-and-sync` | — | — |
| 空项目、只有需求文档 | `readers-and-ownership` | `readme-adr-and-changelog` | 文档站 |

## 管什么、不管什么

管：读者与下一步任务、事实唯一来源、文档所有者、更新触发、README、ADR、CHANGELOG 与 Release Notes 的分工、文档内容的信息架构与同步、生成文档、多语言、多版本、链接检查、文档债。

不管：站点目录、Diátaxis 归类以及源与构建产物的分离归 `../structure/document-repo.md`；根目录文件位置归 `../structure/root-and-metadata.md`；契约字段、错误码与版本语义归 `../backend/index.md`；版本号、tag 与 CHANGELOG 格式归 `../git/release-and-tags.md`；站点构建与部署归 `../operations/index.md`；通用翻译资源与区域格式归 `../frontend/i18n-keys-and-resources.md` 与 `../frontend/i18n-formatting-and-locale.md`；评审流程归 `../review/index.md`。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 读者 | 读者角色、下一步任务、已有入口 | README、文档导航、issue 提问 |
| 事实源 | 同一事实的维护位置、生成来源 | 文档交叉引用、脚本、CI |
| 所有者 | 谁批准、谁更新、多久复核 | CODEOWNERS、贡献指南、提交历史 |
| README | 安装、运行、验证、边界 | 根目录与子包 README |
| ADR | 长期决定、背景、替代方案 | `docs/adr/`、决策记录 |
| CHANGELOG | 分类、版本、迁移说明 | 、release notes |
| 站点 | 内容信息架构、导航、搜索与同步 | `mkdocs.yml`、`docusaurus.config`、`conf.py` |
| 同步 | 多语言、多版本、生成物 | 翻译目录、版本文档、生成脚本 |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 3 轮推进，每轮 1–3 个。
1. 写画像：读者、文档形态、站点、生成物、语言、版本、贡献方式。
2. 按上表选分册；简单项目 2 个，文档站或多版本通常 3 个。
3. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`；文档生成与站点构建只写已核对入口。
4. 压缩成 5–12 条；同一事实只留一个维护位置，其余入口用指针。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [readers-and-ownership.md](readers-and-ownership.md) | 定读者、事实源、所有者、更新触发时 |
| [readme-adr-and-changelog.md](readme-adr-and-changelog.md) | 写 README、ADR、CHANGELOG 或 Release Notes 时 |
| [doc-sites-and-sync.md](doc-sites-and-sync.md) | 建文档站、生成文档、多语言、多版本时 |

## 建 Skill 判定

- 只有一两句「README 写安装步骤」：写进 AGENTS.md，不建 Skill。
- 有多读者、文档站、生成文档、多版本或多语言，且不同步代价高：建 Skill；把链接检查、生成命令与同步核对写进完成条件。
- 只有文档工具选型、没有实际文档：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 同一事实在 README 与站点各写一份 | 一处变更多处漂移 | 保留一个维护位置，其余用指针 |
| 把 CHANGELOG 写成 `git log` | 读者看不懂 | 按 Added/Changed/Fixed 等分类 |
| 把 API 文档当契约源 | 文档与实现不一致 | 契约源归 backend，文档从契约生成 |
| 文档站目录写进本模块 | 与 structure 双重维护 | 目录归 structure，内容归本模块 |
| 生成文档手改 | 下次生成被覆盖 | 改源文件，生成物加禁止手改提示 |
| 多语言只翻译首页 | 读者半途遇到原文 | 明确覆盖范围与回退 |

## 来源与核验

整理自 Keep a Changelog、ADR 实践、Docusaurus、MkDocs 与 Sphinx 公开文档，以及 2026-12-06 版项目目录结构调研稿的文档仓库章节。站点工具与版本行为以分册「落地参考」的核验日期为准；文档比例与复核周期标「经验值（非标准）」；社区做法标「惯例」。
