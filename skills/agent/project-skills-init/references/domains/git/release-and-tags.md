# 版本、Tag 与发布记录

读入时机：定版本号、写 CHANGELOG、打 tag、创建 release、维护支持矩阵、设计发布 PR 或处理发布失败时。

## 适用范围

覆盖「什么算已发布、发布记录怎么写」：SemVer、tag 规范与不可变性、CHANGELOG 与 Release Notes、发布流程、支持矩阵与 EOL、monorepo 发布单元、发布证明的边界。部署、制品上传、环境与回滚演练归 `../operations/index.md`；CHANGELOG 的位置与文档组织归 `structure/index.md`，内容与同步归 `../docs/index.md`；attestation 与 OIDC 细节归 `supply-chain.md`。

## 规范

### 1. 语义化版本

| 位 | 递增条件 | 例子 |
|---|---|---|
| MAJOR | 不兼容的公共 API、数据格式或配置变更 | `1.4.2` → `2.0.0` |
| MINOR | 向后兼容的新功能 | `1.4.2` → `1.5.0` |
| PATCH | 向后兼容的缺陷修复、安全补丁、内部修正 | `1.4.2` → `1.4.3` |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 版本来源 | 版本号由维护者或 release 工具决定，不由提交者随手改（推荐） | 有发布 | 发布记录、贡献指南 | 「版本决策走发布 PR 或维护者确认」 |
| 提交映射 | `feat` 对应 MINOR、`fix`/`perf` 对应 PATCH、破坏性变更对应 MAJOR（推荐） | 使用 Conventional Commits | commitlint、changelog 生成器 | 「type 与版本位的映射写进发布说明」 |
| 预发布 | `1.0.0-alpha.1`、`beta.1`、`rc.1` 不满足普通版本约束，不作为 latest 发布（必须） | 有预发布 | 包仓库、版本文件 | 「预发布显式标注，不默认打 latest」 |
| 0.x 语义 | `0.x` 任何版本都可能破坏兼容；对外承诺稳定前在文档写明（推荐） | 0.x 项目 | README、版本策略 | 「0.x 不保证兼容写进入口文档」 |
| 版本文件 | `package.json`、`pyproject.toml`、`Cargo.toml` 等版本字段与 tag 一致（必须） | 有版本文件 | 清单文件、tag | 「发布 PR 同步所有版本文件」 |
| 版本选择 | 修复版不写破坏性变更；发现需要 MAJOR 时停下重新定版本（必须） | 所有发布 | CHANGELOG、diff | 「补丁版出现破坏性变更即升级版本位」 |

### 2. Tag 规范与不可变性

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 格式 | `v1.3.0`，全仓统一；monorepo 用 `<pkg>@1.3.0`（推荐） | 有发布 | 现有 tag、发布文档 | 「tag 名与版本文件一致」 |
| 类型 | 用 annotated tag（`git tag -a`），不用轻量 tag（必须） | 有发布 | `git cat-file -t` | 「annotated tag 记录打标者与时间」 |
| 指向 | tag 指向受保护主干上的已验证提交（必须） | 有发布 | `git rev-parse <tag>^{commit}` | 「先合并版本提交，再打 tag」 |
| 推送 | 显式 `git push origin <tag>`，不用 `git push --tags`（推荐） | 有发布 | 推送记录 | 「只推目标 tag」 |
| 已发布 tag | 禁止移动、删除或重打（红线） | 已对外发布 | tag 规则、release 记录 | 「修复发新补丁版，不覆盖旧 tag」 |
| 标签规则 | 限制 tag 更新、删除与强推（必须） | 有发布 | 平台规则 | 「tag 规则与分支规则分开」 |
| 不可变发布 | 有发布产物时启用不可变发布，发布后 tag 与资产锁定（推荐） | 二进制、包、容器 | 平台设置 | 「草稿 → 附资产 → 发布，避免锁死后缺资产」 |
| 同名重建 | 删除仓库后重建也不复用旧 tag 名（推荐） | 公开仓库 | 平台策略 | 「发布记录与 tag 名不复用」 |
| 发布远端 | tag 只打在公开发行提交上并推公开远端，私有仓不用同名 tag（必须） | 双远端 | 平台设置、发布记录 | 「tag 指向公开合并提交；只推目标 tag」 |

tag 可被移动是供应链攻击的常见落点：攻击者取得仓库权限后把 `v1.2.3` 指向恶意提交，下游按 tag 拉取即中招。tag 保护与不可变发布要同时存在，不能只靠发布流程约定。

### 3. CHANGELOG 与 Release Notes

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 格式 | 用 Keep a Changelog 的六分类：Added、Changed、Deprecated、Removed、Fixed、Security（推荐） | 有发布 | `CHANGELOG.md` | 「每个版本按分类写条目」 |
| 未发布段 | 保留 `[Unreleased]`，发布时归档为 `[X.Y.Z] - YYYY-MM-DD`（推荐） | 持续开发 | CHANGELOG | 「发布 PR 归档 Unreleased」 |
| 发布相对 | 只写相对上一已发布 tag 的用户可见变化（必须） | 有发布 | `git log <last-tag>..HEAD` | 「先盘点真实差异，再写条目」 |
| 内部噪声 | 测试、lint、重构、CI 微调不单独写进用户条目（推荐） | 所有发布 | diff | 「只写用户可感知变化」 |
| 缺陷归属 | 分支内自引入又修复的问题不写进 Fixed（推荐） | 新功能开发 | 提交历史 | 「Fixed 只写上一版本真实存在的缺陷」 |
| 迁移说明 | 破坏性变更写升级步骤与影响面（必须） | 不兼容变更 | 契约、ADR | 「版本条目下加 Migration」 |
| Release Notes | 单版本、面向用户，可由 CHANGELOG 对应段落生成，不整段粘贴（推荐） | 有 platform release | release 正文 | 「Release Notes 写升级与已知问题」 |
| 占位符 | 发布前清空未替换的模板占位符、空条目与日期（必须） | 所有发布 | 文件内容 | 「发布 PR 检查占位符」 |

CHANGELOG 是累积的、面向开发者的、随仓库走的；Release Notes 是单版本的、可面向用户的、随 release 走的。二者不互相替代。禁止把 `git log` 原文当 changelog，`Merge pull request #123` 对使用者没有意义。

### 4. 发布流程

```text
PR 合并到 main
    ↓
（自动）解析提交或 changeset，判定版本位
    ↓
（自动或人工）更新 CHANGELOG 与版本文件 → 开 Release PR
    ↓
Release PR 合并 → 打 annotated tag → 创建 Release（附资产）
    ↓
（自动）发布到包仓库 / 生成发布证明
```

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 发布入口 | 默认 release PR（如 release-please），保留一次可评审的版本决策（推荐） | 有发布 | 工作流、发布记录 | 「版本决策走 Release PR」 |
| 全自动发布 | 发布频率高、测试稳定时可用全自动工具；否则不用（可选） | 持续交付 | 发布频率、回滚能力 | 「全自动需要可回滚与告警」 |
| 人工发布 | S 档或发布不频繁时可手工，但步骤写进文档（可选） | 小项目 | 发布文档 | 「手工步骤按顺序写清」 |
| 资产顺序 | 先草稿、附资产、核对，再发布（必须） | 有二进制资产 | release 记录 | 「发布前核对资产清单」 |
| 发布审批 | 生产发布用 Environment + 必需审批人（推荐） | 有生产影响 | 平台设置 | 「发布 job 单独提权」 |
| 失败重试 | 未对外生效的候选版本可重试；已发布版本只能发新补丁（必须） | 发布失败 | 发布记录 | 「记录失败 SHA 与产物指纹」 |
| 发布证明 | 有二进制分发时生成 artifact attestation（推荐） | 二进制、容器 | 平台设置、工作流 | 「发布后验证 attestation」 |

### 5. 支持矩阵与 EOL

| 版本 | 状态 | 支持截止 |
|---|---|---|
| 2.x | 活跃支持，含新功能 | — |
| 1.x | 仅安全修复 | 2027-06-30 |
| 0.x | 已终止 | 2025-12-31 |

- 支持矩阵写进 README 与 SECURITY.md，用户才能判断能否升级。
- EOL 时发布最后一个小版本，在 Release Notes 说明；归档旧版本分支；不删除历史 tag 与 release。
- 删除历史 tag 与 release 会破坏依赖它的下游构建；需要撤下时用公告与替代版本，不静默删除。
- 长期维护分支只接受 cherry-pick；修复同时回合 `main`，避免再次分叉。

### 6. Monorepo

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 版本策略 | 独立版本或锁定版本，二选一并写清（必须） | monorepo | 包清单、发布记录 | 「独立版本用 `<pkg>@x.y.z` tag」 |
| 发布单元 | 按包或按应用定义发布单元，不按目录层级猜（推荐） | 多包 | 工作区清单 | 「每个发布单元有版本文件与 changelog」 |
| 变更记录 | 用 changeset 或等价机制记录跨包影响（推荐） | 多包联动 | changeset 目录 | 「改动包与依赖包一起记录」 |
| tag 命名 | 独立版本用 `pkg@1.2.3`；锁定版本用 `v1.2.3`（推荐） | monorepo | 现有 tag | 「tag 名能直接定位发布单元」 |
| 发布顺序 | 先发被依赖包，再发依赖包；或同批发布（必须） | 有内部依赖 | 依赖图 | 「发布顺序写进发布脚本」 |

### 7. 发布证明与可信发布

- artifact attestation 证明「谁、在哪个工作流、哪个提交构建了该产物」，不证明内容安全。
- SLSA 等保规范分级与 Trusted Publishing（OIDC 短期令牌）的落地归 `supply-chain.md`；本页只确认发布流程是否生成与验证证明。
- 发布 job 只申请必要的 `id-token` 与 `attestations` 权限；不执行来自 PR 的代码；环境设审批；限制可触发发布的分支与 tag。
- 有有效签名的恶意版本仍可能出现，因为发布通道被劫持；provenance 必须与依赖审查、权限收敛同时存在。

## 项目化示例

**无发布产物的内部工具**：不建 release 分册；只保留版本文件与 CHANGELOG 的待建立项，不虚构 tag 与发布日期。

**M 公开库**：SemVer；release PR 更新版本与 CHANGELOG；annotated tag 指向 `main`；Release Notes 面向用户；支持矩阵写进 README；发布后验证 attestation。规则引用发布工作流与 tag 校验命令。

**多版本 SDK**：`main` 开发下一版本；`release-1.x` 只接受修复；hotfix 从最新 tag 拉出并回合两条线；EOL 时发布最后补丁并归档分支，不删除历史 tag。

## 核对

```bash
git tag -n
git cat-file -t <tag>
git rev-parse <tag>^{commit}
git rev-parse origin/main
git describe --tags --abbrev=0
git log --oneline <last-tag>..origin/main
gh release view <tag>
gh attestation verify <file> -R <owner>/<repo>
```

发布、推送与上传属于写操作；生成阶段只核对定义与本地可读状态，不实际发布。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 用轻量 tag 发布 | 缺打标者、时间与说明 | 用 `git tag -a` |
| 移动或删除已发布 tag | 下游构建被污染，无法追溯 | 发新补丁版；tag 规则禁止更新 |
| tag 指向未合并提交 | 发布内容与主干不一致 | tag 指向已验证的主干提交 |
| CHANGELOG 直接贴 `git log` | 使用者无法理解 | 按用户可见变化重写 |
| 补丁版里写破坏性变更 | 版本语义失真 | 升级 MINOR/MAJOR |
| 预发布当 latest | 普通版本约束不匹配，用户误升级 | 显式预发布标签 |
| 发布后才发现资产缺失 | 不可变发布锁死 | 先草稿附资产再发布 |
| EOL 时删除历史 tag | 下游构建失败 | 归档分支，保留 tag 与 release |

## 边界与指针

- 部署、制品上传、环境、监控与回滚演练归 `../operations/index.md`。
- CHANGELOG 的位置与文档组织归 `structure/index.md`；CHANGELOG 内容、README 与文档同步归 `../docs/index.md`。
- attestation、SLSA、OIDC 与依赖供应链细节归 `supply-chain.md`。
- 发布失败后的历史修复与 tag 事故归 `recovery-and-incidents.md`。
- 公开与私有两个远端的公开范围、发行提取与推送目标归 `dual-repository.md`；本页只管版本语义、tag 与发布记录。
- 许可与治理文件不在本模块。

## 落地参考（核验日期 2026-12-05）

- 默认发布工具可选 release-please：把版本决策保留为一次可评审的 PR；全自动 semantic-release 适合发布频率高且能承受自动发布的场景。
- 预发布版本不满足普通 semver 约束，不应发布为 `latest`；包仓库的 dist-tag 策略以当前文档为准。
- 不可变发布、发布证明与 Trusted Publishing 的平台可用范围随套餐与生态变化，生成前复核。
