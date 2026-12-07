# 平台保护、角色与权限

读入时机：配置分支或 tag 保护、必需检查、合并队列、CODEOWNERS、角色、令牌、环境审批或审计仓库设置时。

## 适用范围

覆盖托管平台上的仓库治理配置：能力映射、Rulesets 与保护规则、角色与权限、CODEOWNERS、仓库自动化与审计。分支策略「要什么保护」归 `branching.md`；CI 流水线设计、构建与部署归 `../operations/index.md`；发布 tag 语义归 `release-and-tags.md`；Actions 固定与依赖供应链归 `supply-chain.md`。

## 规范

### 1. 平台能力映射

| 能力 | GitHub | GitLab | Gitea / Forgejo |
|---|---|---|---|
| 分支保护 | Rulesets，旧 branch protection 可共存 | Protected branches + push rules | Branch protection |
| 强制评审 | Require PR + required reviewers | Merge request approvals | 部分支持 |
| 合并队列 | Merge queue | Merge trains | 不支持 |
| 代码所有者 | CODEOWNERS | CODEOWNERS（部分套餐强制） | 部分支持 |
| 依赖更新 | Dependabot | Dependency Scanning / Renovate | 需外部 CI |
| 发布证明 | Artifact attestations | 需自行接 cosign | 需自行接 cosign |
| 不可变发布 | Immutable Releases | Protected tags | 需手工策略 |

映射不是逐项等价；迁移或跨平台复制时逐条核对，不把 GitHub 的默认当成平台无关事实。

### 2. Rulesets 与保护规则

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 机制选择 | 新仓库优先 Rulesets；存量按官方迁移路径（推荐） | GitHub 仓库 | 平台设置 | 「主干规则集 + tag 规则集分开」 |
| 规则叠加 | 多个规则集按最严格规则聚合；不依赖单条规则（推荐） | 组织级 + 仓库级 | 规则列表 | 「安全基线独立成规则集」 |
| 必需检查 | 只把 lint、test、security、build 设为必需（推荐） | 有 CI | 工作流、检查名 | 「检查名变更时同步规则」 |
| 严格模式 | 要求分支为最新再合并（推荐） | 有集成测试 | 平台设置 | 「合并队列可替代反复 rebase」 |
| 绕过名单 | 只授予机器人账号与应急角色，不授予个人常态权限（必须） | 需要紧急通道 | 绕过记录 | 「每次绕过留痕」 |
| tag 规则 | 限制更新、删除与强推（必须） | 有发布 | tag 规则 | 「tag 与分支规则分开配置」 |
| 部署规则 | 生产环境限制可触发分支与 tag，设必需审批（推荐） | 有生产部署 | 环境设置 | 「发布 job 单独提权」 |
| 检查名漂移 | 工作流改名后同步必需检查列表（必须） | 有必需检查 | 规则、工作流 | 「改名与规则更新同一变更」 |
| 平台限制 | 规则集数量、嵌套与环境审批有上限，先核对套餐（可选） | 大型组织 | 平台文档 | 「超限时合并规则集」 |

GitHub Rulesets 相对旧机制的实际差异：同一分支可叠加多个规则集；可临时禁用而不删除；有读权限即可查看生效规则；支持显式绕过名单。配置时把「安全基线」与「团队规则」分开，避免一条规则集承载所有例外。

### 3. 角色与权限

| 主体 | 权限 | 约束 |
|---|---|---|
| Read | 读代码、开 issue/PR | 默认 |
| Triage | 管理 issue/PR 标签、指派人 | 稳定贡献者 |
| Write | 推分支、合并 PR（受规则约束） | 持续贡献 + 提名 |
| Maintain | 管理仓库设置、规则、发布 | 核心维护者 |
| Admin | 删除仓库、转移所有权、管理成员 | 所有者或组织管理员 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| Admin 人数 | 控制在 2–3 人（推荐） | 所有组织 | 成员列表 | 「Admin 不用于日常开发」 |
| 离任移除 | 维护者离开后 7 天内移除权限（必须） | 有人员变动 | 成员与权限清单 | 「季度复核权限」 |
| 2FA | 维护者账号强制 2FA 或 Passkey（必须） | 公开仓库、有发布 | 组织策略 | 「组织级强制，不靠自觉」 |
| 工作流令牌 | 仓库默认 `GITHUB_TOKEN` 只读，按 job 提权（推荐） | 有 Actions | 工作流权限 | 「禁止顶层 `write-all`」 |
| 发布权限 | 发布走 Environment + 审批；Write 不等于可发布（推荐） | 有发布 | 环境设置 | 「发布 job 单独授权」 |
| 第三方令牌 | 用 OIDC 短期令牌或细粒度 PAT，设过期（推荐） | CI 发布、外部集成 | 令牌清单 | 「不用长期全量 PAT」 |
| 应用与机器人 | 用 GitHub App 或细粒度令牌，按仓库授权（推荐） | 自动化 | 安装记录 | 「机器人账号单独审计」 |

### 4. CODEOWNERS

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 文件位置 | `.github/CODEOWNERS` 或平台等价位置（推荐） | 团队/公开仓库 | 仓库文件 | 「CODEOWNERS 入库并评审」 |
| 匹配顺序 | 规则后匹配覆盖前匹配，默认规则放最前（必须） | 有 CODEOWNERS | 文件内容 | 「顺序即优先级，加注释」 |
| 写权限 | code owner 必须对目标分支有写权限，否则规则静默失效（必须） | 有 CODEOWNERS | 成员权限 | 「定期核对 owner 权限」 |
| 敏感路径 | 认证、支付、密钥、`.github/workflows/`、锁文件单独指定所有者（必须） | 有敏感模块 | 目录、工作流 | 「workflow 与 lockfile 归安全/发布负责人」 |
| 强制审查 | 开启 Require review from Code Owners（推荐） | L 档、受监管 | 平台规则 | 「命中路径必须责任人批准」 |
| 文档与本地化 | 文档目录与翻译文件可指定文档负责人（可选） | 多语言文档 | 目录 | 「文档变更走文档 owner」 |

示例：

```text
# 默认所有者放最前，后匹配覆盖前匹配
*                       @org/maintainers

/src/auth/              @org/security
/src/payments/          @org/payments @org/security
/.github/workflows/     @org/release-eng
/.github/actions.lock   @org/security
/docs/                  @org/docs
*.md                    @org/docs
```

### 5. 仓库自动化与审计

| 自动化 | 作用 | 注意 |
|---|---|---|
| 分支自动删除 | 合并后清理 | 只在合并成功后删除 |
| stale 分支提醒 | 盘点长期分支 | 不自动删除未合并分支 |
| PR 自动打标 | 按路径标注 area | 标签体系不在本模块 |
| 链接检查 | 文档死链 | 归 `../docs/index.md`；只作为非阻塞检查 |
| 依赖更新 | Dependabot / Renovate | 配置细节归 `supply-chain.md` |
| 安全扫描 | CodeQL / secret scanning | 规则与开关归 `supply-chain.md` |

审计要点：

- 平台设置可读时记录规则、必需检查、合并方式、tag 保护、环境与权限；不可读时标 `[待确认]`，写明缺什么权限。
- 本地 `.git/config`、贡献指南或 CI 文件只能证明「有定义」，不能证明平台已强制。
- 季度复核权限、规则、环境和离任成员；权限腐化通常先于事故出现。
- 规则变更本身也要走 PR 或至少留记录；不让「临时放宽」变成永久例外。

## 项目化示例

**S 单人私有工具仓**：默认分支保护 + 禁强推；不设 CODEOWNERS 与合并队列；开启 2FA；令牌最小权限。规则 3–4 条。

**M 团队仓库**：Rulesets：PR + 1 批准 + 必需检查 + 禁强推 + 禁删；CODEOWNERS 覆盖敏感目录；Environment 审批发布；季度权限复核。规则引用平台规则名与检查名。

**L 公开/受监管**：安全基线 + 团队规则分层；必需检查严格 + 合并队列；CODEOWNERS 覆盖 workflows 与锁文件；2FA 强制；发布用 OIDC + 环境审批；Scorecard 与审计。规则引用平台文档与责任人。

## 核对

```bash
gh api repos/<owner>/<repo>/rulesets
gh api repos/<owner>/<repo>/branches/<branch>/protection
gh api repos/<owner>/<repo>/collaborators
gh api repos/<owner>/<repo>/codeowners/errors
```

命令需要相应权限；不可用时以网页为准，并记录未读取项。不要把未读取到的规则写成已生效。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 只写文档不配平台 | 压力下被绕过 | 规则落到平台设置 |
| 顶层 `write-all` | 工作流权限过大 | 默认只读，按 job 提权 |
| CODEOWNERS 顺序写反 | 默认规则覆盖敏感路径 | 默认放最前，后匹配覆盖 |
| owner 无写权限 | 规则静默失效 | 定期核对权限 |
| Admin 人手过多 | 权限腐化，事故面扩大 | 控制 2–3 人，离任移除 |
| 必需检查堆到二十项 | CI 慢、检查名漂移、维护者绕过 | 只留四类必需 |
| 本地配置当平台强制 | 虚假证据 | 标 `[待确认]`，读取平台或请用户确认 |
| 发布与开发共用高权限令牌 | 供应链攻击面扩大 | 发布单独环境 + OIDC |

## 边界与指针

- 分支模型、保护「要什么」与 merge queue 条件归 `branching.md`。
- CI 流水线、构建、部署与监控归 `../operations/index.md`。
- tag 语义、不可变发布与发布流程归 `release-and-tags.md`。
- Actions 固定、依赖更新、密钥扫描与发布证明归 `supply-chain.md`。
- issue/标签/triage/治理/许可不在本模块。

## 落地参考（核验日期 2026-12-05）

- GitHub Rulesets 与旧 branch protection 可共存，按最严格规则聚合；新仓库优先 Rulesets。
- 规则集数量、合并队列、环境审批与不可变发布的可用范围随套餐与平台版本变化；生成前复核。
- GitLab、Gitea/Forgejo 的等价能力不完整，跨平台迁移时逐条核对，不假设同名功能等价。
