# 仓库级供应链防护

读入时机：固定 Actions、配置依赖更新、开启密钥扫描、设计发布证明、审查 workflow 变更或处置供应链事件时。

## 适用范围

覆盖仓库与 CI 侧的供应链入口：Actions 引用、依赖更新、密钥与漏洞扫描、发布证明、不可变发布、事件响应。构建、部署与运行时环境归 `../operations/index.md`；依赖版本选择归各语言卡；平台角色与令牌策略归 `platform-and-permissions.md`；发布流程与 tag 语义归 `release-and-tags.md`。

## 规范

### 1. 威胁模型

| 旧假设 | 现实 | 防护方向 |
|---|---|---|
| 恶意包会取相似包名 | 官方发布通道被劫持，包名、哈希、签名都可能「合法」 | 固定引用、发布权限收敛、依赖冷却、人工审查 |
| 安装后不 import 就安全 | `postinstall`、`.pth` 等使安装即执行 | CI 与本地用 `--ignore-scripts`，容器内构建 |
| 有签名或 provenance 就可信 | 恶意版本可能带有效签名，因为确实由官方流水线构建 | provenance 只证明来源，内容仍需评审 |
| 凭据泄露只影响一个仓库 | 蠕虫式横向：一个 token 可触及该维护者的全部包 | OIDC 短期令牌、细粒度 PAT、发布环境审批、即时吊销 |
| tag 不可变是常识 | tag 可被移动，下游按 tag 拉取即中招 | tag 规则集 + 不可变发布 + 发布证明 |

供应链防护的重点不是「识别恶意包名」，而是「限制谁能触发发布、谁能改工作流、安装时执行什么」。

### 2. Actions 与工作流引用

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 引用方式 | 固定到完整 commit SHA，或使用工作流依赖锁文件（必须） | 有 Actions | workflow、锁文件 | 「不裸用浮动 major 标签」 |
| 锁文件 | `actions.lock` 由工具生成，禁止手改；不覆盖可复用工作流（推荐） | 平台支持 | 锁文件、CI | 「锁文件变更单独评审」 |
| 可复用工作流 | 仍按完整 SHA 引用（必须） | 使用 reusable workflow | workflow | 「不把可复用工作流写成浮动标签」 |
| 权限 | 顶层只读，按 job 提权；`id-token` 只在发布 job（必须） | 所有 workflow | workflow 权限块 | 「禁止顶层 `write-all`」 |
| fork 检出 | 不在 `pull_request_target` / `workflow_run` 中检出并执行 fork 代码（必须） | 公开仓库 | workflow 事件 | 「确需时显式开启并当安全决策留痕」 |
| 脚本注入 | 不在 `run:` 中直接插值事件字段（必须） | 所有 workflow | workflow 脚本 | 「用 `env:` 中转或 `github-script`」 |
| 自托管 runner | 不用于公开仓库的 PR 构建；确需时用一次性 runner（必须） | 自托管 | runner 配置 | 「fork 代码可逃逸容器」 |
| 审计 | 定期审查 workflow、锁文件、复合 Action 的变更（推荐） | 公开仓库、有发布 | 变更记录 | 「这三处是常见入口」 |
| 密钥 | 不打印、不落盘；用 OIDC 换短期令牌（推荐） | 有发布 | workflow、密钥 | 「发布 job 不执行 PR 代码」 |

### 3. 依赖更新

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 更新频率 | 每周或按项目节奏；安全更新即时（推荐） | 有依赖 | `dependabot.yml` | 「版本更新与安全更新分治」 |
| cooldown | 版本更新设置冷却期，避开新版本发布后的攻击窗口（推荐） | 公开生态 | 配置 | 「新版本发布后 7–30 天再跟进」 |
| 分组 | minor/patch 合并为一个 PR，减少评审噪声（推荐） | 依赖多 | 配置 | 「大版本单独 PR」 |
| 审查 | 合并前看 changelog、发布者、维护者变更、postinstall、仓库转移（必须） | 所有依赖 PR | PR 记录 | 「异常变更不自动合并」 |
| 安装脚本 | CI 与本地安装用 `--ignore-scripts` 或容器隔离（推荐） | npm/pip 等 | CI 脚本 | 「不在构建机执行任意安装脚本」 |
| 依赖审查 | PR 中阻断高危新依赖（推荐） | 公开仓库 | CI 配置 | 「dependency review 作为非阻塞或必需检查」 |
| 锁文件 | 提交并校验完整性；不用「删锁重装」解决冲突（必须） | 有锁文件 | 锁文件、CI | 「锁文件冲突按合并策略重生成」 |

### 4. 密钥、漏洞与扫描

| 能力 | 作用 | 建议 |
|---|---|---|
| Secret scanning | 发现已入库凭据 | 公开仓库必须；私有仓库推荐 |
| Push protection | 阻断含凭据的推送 | 必须（平台支持时） |
| Private vulnerability reporting | 私密接收漏洞 | 公开仓库必须 |
| CodeQL 或等价 SAST | 代码级缺陷与注入模式 | 推荐；公开仓库通常免费 |
| Dependency alerts | 已知漏洞告警 | 必须 |
| Security updates | 自动提修复 PR | 必须 |
| OpenSSF Scorecard | 仓库安全实践自检 | 推荐；结果进 code scanning 或定期查看 |

漏洞处置：先确认影响版本与可达性，再修复并发布；修复前不公开细节；需要时申请 CVE 并发布 advisory。响应时限写实际值，不写无法兑现的承诺。

### 5. 发布证明与不可变发布

| 机制 | 内容 | 边界 |
|---|---|---|
| Artifact attestation | 谁、在哪个工作流、哪个提交构建了产物；可用 `gh attestation verify` 校验 | 证明来源，不证明内容安全 |
| SLSA | 供应链安全分级，含 Build track 与 Source track | 级别是能力描述，不是安全保证 |
| Trusted Publishing | OIDC 换短期发布令牌，替代长期密钥 | 仅支持特定生态与托管 runner |
| Immutable Releases | 发布后 tag 与资产锁定 | 发布前先附资产，避免锁死后缺件 |

发布 job 的正确用法：只申请必要的 `id-token` 与 `attestations` 权限；不执行来自 PR 的代码；环境设必需审批；限制可触发发布的分支与 tag。发布证明必须与依赖审查、发布权限收敛、OIDC 使用约束同时存在，不能互相替代。

### 6. 事件响应

| 场景 | 首步（不可颠倒） | 后续 |
|---|---|---|
| 自己的包被投毒 | 下线版本、作废 token、发布 advisory | 审计发布流水线、OIDC 策略、workflow 变更、维护者账号与本地持久化钩子 |
| 上游包被投毒 | 锁定受影响版本区间，`--ignore-scripts` 重建 | 轮换构建环境凭据，核对 lockfile 完整性 |
| tag 被移动 | 冻结 tag 规则，比对下游拉取记录 | 重新发布并公告新 tag，评估下游污染 |
| 维护者账号被入侵 | 撤销 token、SSH key、会话 | 审计可触达仓库与包、publish 历史、CI 密钥 |
| 密钥误提交 | 先轮换或吊销 | 清理历史、审计使用、通知下游 |

事件处置与 `recovery-and-incidents.md` 联动；供应链侧重点在发布通道、依赖来源与构建环境。

## 项目化示例

**S 单人私有工具仓**：依赖更新按周；CI 用 `--ignore-scripts`；开启 secret scanning；Actions 固定 SHA。规则 3–4 条。

**M 公开库**：Dependabot 分组 + cooldown；dependency review；secret scanning + push protection；发布用 OIDC + attestation；tag 不可变；workflow 变更需 CODEOWNERS 审查。规则引用配置与检查名。

**L 有二进制分发**：Actions 锁文件；发布环境审批；SLSA Build 级别目标；attestation 验证写进发布清单；季度审计 workflow 与锁文件；Scorecard 纳入检查。

## 核对

```bash
gh api repos/<owner>/<repo>/vulnerability-alerts
gh api repos/<owner>/<repo>/dependabot/alerts
gh api repos/<owner>/<repo>/actions/permissions
gh attestation verify <file> -R <owner>/<repo>
gh run list --workflow <workflow>
```

命令需要权限；不可用时以平台页面为准，记录未读取项。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| Actions 用浮动 major 标签 | 上游可改代码，供应链不可控 | 固定 SHA 或用锁文件 |
| 顶层 `write-all` | 任意步骤可写仓库 | 默认只读，按 job 提权 |
| 在 `pull_request_target` 中检出 fork 代码 | 以基仓权限执行未评审代码 | 不检出；确需时显式开启并留痕 |
| 合并依赖 PR 不看 changelog | 恶意版本进入主干 | 审查发布者、维护者、postinstall |
| 自动合并所有 minor/patch | 新版本攻击窗口被自动利用 | 设置 cooldown 与人工审查 |
| 只靠 provenance 判断安全 | 签名有效但内容恶意 | 依赖审查与权限收敛同时做 |
| 发布 job 执行 PR 代码 | 令牌与产物被劫持 | 发布 job 不跑不可信代码 |
| 发现漏洞先公开细节 | 下游在修复前暴露 | 私密报告，修复后披露 |

## 边界与指针

- CI 流水线设计、构建缓存、部署与运行时归 `../operations/index.md`。
- 依赖版本选择与语言生态细节归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`。
- 平台角色、令牌、环境审批与规则配置归 `platform-and-permissions.md`。
- 发布流程、tag 与 CHANGELOG 归 `release-and-tags.md`。
- 历史清理与账号入侵后的 Git 操作归 `recovery-and-incidents.md`。

## 落地参考（核验日期 2026-12-05）

| 事项 | 核验状态 |
|---|---|
| 工作流依赖锁文件 | 官方称为较强措施，可用范围标注为 Enterprise Cloud；采用后仍需按完整 SHA 引用可复用工作流 |
| `pull_request_target` 检出收紧 | `actions/checkout` 新主版本默认拒绝检出 fork 的 head/merge 提交；旧受支持主版本已回移 |
| Dependabot cooldown | 默认对版本更新生效，不适用于安全更新；可分别设置默认与 semver-major 冷却 |
| npm Trusted Publishing | 需较新的 npm CLI 与 Node；GitHub 托管 runner 可自动生成 provenance |
| PyPI Trusted Publishing | OIDC 换取短期令牌，需在项目设置登记 publisher |
| SLSA | 当前版本含 Build track 与 Source track；级别不是安全保证 |
| 不可变发布 | 发布后 tag 与资产锁定；删除 release 后才可删 tag，且 tag 名不可复用 |

平台与工具能力随版本变化；生成规则时以当前官方文档为准，不把本表当作永久事实。
