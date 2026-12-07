# 提交规范与签名

读入时机：写提交信息、拆分提交、选择 squash/rebase、配置提交校验、签名、DCO/CLA 或排查提交历史时。

## 适用范围

覆盖单次提交从暂存到进入主干的内容与格式：提交信息、原子性、合并方式对提交的要求、语言、签名与来源声明、hook 与 CI 校验、提交内容卫生。代码是否正确归 `../review/index.md`；版本号推导与 changelog 归 `release-and-tags.md`；格式工具的配置归 `../code-style/index.md` 与 linter。

## 规范

### 1. 提交信息格式

项目已有 `.gitmessage`、commitlint 配置或贡献指南时，以项目模板为唯一权威来源，不另造第二套格式；没有时采用 Conventional Commits 1.0.0：

```text
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

| type | 含义 | SemVer 影响 |
|---|---|---|
| `feat` | 新增用户可见功能 | MINOR |
| `fix` | 缺陷修复 | PATCH |
| `perf` | 性能优化 | PATCH |
| `refactor` | 重构，无行为变化 | 无 |
| `docs` | 文档 | 无 |
| `test` | 测试 | 无 |
| `build` | 构建系统或依赖 | 无 |
| `ci` | CI 配置 | 无 |
| `chore` | 杂项维护 | 无 |
| `style` | 格式，不影响逻辑 | 无 |
| `revert` | 回滚 | 无 |
| `feat!` 或 `BREAKING CHANGE:` | 不兼容变更 | MAJOR |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 类型枚举 | 只用项目定义或上述枚举（必须） | 所有项目 | commitlint 配置、历史提交 | 「不新增 `update`、`misc` 等类型」 |
| scope | 用模块名，不用人名；无明确模块可省略（推荐） | 有模块划分 | 目录、历史 scope | 「scope 从既有模块名取，固定允许列表」 |
| 描述 | 祈使句、小写开头、结尾不加句号、不超过 72 字符（推荐） | 所有项目 | `git log --oneline`、提交规范 | 「描述写做了什么，不写 `fix bug`」 |
| 正文 | 说明动机、影响与关键取舍，不机械复述代码（推荐） | 非平凡改动 | 现有提交正文 | 「正文写为什么与影响面」 |
| 破坏性变更 | 优先用 `!`；footer 的 `BREAKING CHANGE:` 补迁移说明（必须） | 不兼容变更 | 公共 API、契约文档 | 「标题加 `!`，正文写迁移步骤」 |
| revert | 用 `revert: <原提交主题>`，正文写 `This reverts commit <sha>`（推荐） | 回滚提交 | 历史 revert | 「revert 说明原因与影响」 |

好与差的对照：

```text
feat(auth): add refresh token rotation
fix(payment): correct EU tax rounding
docs(api): document rate limit headers
refactor(db): extract pool into shared module

update code                  # 无信息量
fixed bug                    # 未说明修了什么
WIP                          # 不可追溯
feat+fix+docs: misc changes  # 一次做太多事
```

### 2. 原子提交与拆分

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 提交边界 | 一次提交只做一个可独立解释、可独立回滚的逻辑变更（必须） | 所有项目 | 提交历史、回滚记录 | 「一个提交对应一个决定或修复」 |
| 测试与文档 | 与源码变更相关的测试、fixture、文档随同一逻辑单元提交（推荐） | 有测试与文档 | 历史提交、CI | 「改行为时同提交补测试」 |
| 机械改动 | 格式化、重命名、批量替换与行为变更分开提交（必须） | 大范围改动 | diff 构成 | 「机械改动单独提交，便于 `-w` 审查」 |
| 局部暂存 | 工作区混合改动时用 `git add -p` 分批（推荐） | 多目标改动 | 暂存区 | 「按逻辑块暂存，不用 `git add .`」 |
| 过程提交 | squash 工作流可保留 WIP；rebase 工作流合入前必须整理（必须） | 有 PR | 合并方式、历史 | 「按合并方式决定是否清理分支内提交」 |
| 合并提交 | 主题分支内不制造无意义 merge commit；需要时说明原因（推荐） | 多人分支 | 历史形态 | 「优先 rebase 同步，合并提交单独说明」 |

### 3. Squash 与 rebase 的提交要求

| 合并方式 | 必须合规的对象 | 可以放宽的对象 | CI 校验目标 |
|---|---|---|---|
| Squash and Merge | PR 标题 | 分支内逐条提交 | PR 标题 |
| Rebase and Merge | 每条进入主干的提交 | 无 | 分支提交列表 |
| Merge Commit | PR 标题与合并提交信息 | 分支内逐条提交 | PR 标题 + 合并信息 |

最常见的误用是要求 squash 工作流的贡献者逐条整理提交：成本高、收益低，因为合入主干时只保留一条。反过来，rebase 工作流放任脏提交，主干历史会永久不可读。先确认仓库实际允许的合并方式，再决定校验对象。

Squash 合并的标题与正文应基于实际 diff 重新提炼，不用平台默认的 `Merge pull request #...`，也不直接拼接分支内所有提交标题。

### 4. 提交语言

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 单一语言 | 全仓统一中文或英文，不混用（必须） | 所有项目 | 历史提交、贡献指南 | 「提交语言跟随项目主语言」 |
| 中文提交 | 中文团队可读性高，但需核对 commitlint 与 changelog 工具的语言假设（可选） | 中文团队 | 工具配置、生成结果 | 「中文提交仍保留英文 type/scope」 |
| 英文提交 | 与多数工具默认规则一致，便于外部贡献者（推荐） | 公开仓库、国际协作 | 历史提交、贡献指南 | 「描述用英文祈使句」 |
| 大小写 | type 与 scope 统一小写（推荐） | 所有项目 | 历史提交 | 「不混用 `Feat` 与 `feat`」 |

### 5. 签名、DCO 与 CLA

| 机制 | 作用 | 落地方式 | 适用 |
|---|---|---|---|
| SSH/GPG 提交签名 | 证明提交者身份，防伪造 | 配置 `gpg.format`、`user.signingkey`、`commit.gpgsign`；平台登记签名公钥 | 有发布产物、受监管、公开仓库推荐 |
| DCO `Signed-off-by` | 声明有权提交该代码 | `git commit -s`；CI 校验 trailer | 社区项目默认 |
| CLA | 版权授权或转让协议 | 平台 bot 校验签署 | 商业开源、双许可、需统一版权时 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 签名范围 | 有发布产物时推荐要求签名提交；受监管时必须（推荐/必须） | 发布二进制、受监管 | 平台规则、`git log --show-signature` | 「提交前确认签名配置；平台登记签名密钥」 |
| 签名密钥 | 签名密钥与认证密钥分开登记（必须） | 使用签名 | 平台设置、SSH 配置 | 「同一 SSH 密钥可用于认证，但签名公钥单独登记」 |
| DCO | 社区项目默认用 DCO，不默认上 CLA（推荐） | 外部贡献 | 贡献指南、CI | 「提交加 `Signed-off-by`」 |
| CLA | 仅在需要双许可、专利授权或统一版权时使用，并配自动化 bot（可选） | 商业开源 | 贡献指南、法务决定 | 「签署入口写进贡献指南」 |
| 身份 | 作者与提交者使用真实可追溯身份，不用共享账号（必须） | 所有项目 | `git log --format` | 「配置正确 `user.name` 与 `user.email`」 |

### 6. 工具与门禁

| 工具 | 作用 | 注意 |
|---|---|---|
| commitlint | 校验提交信息格式 | 需与项目 type/scope 约定一致；Node 版本要求以当前文档为准 |
| husky / lefthook / simple-git-hooks | 管理 Git hooks | 克隆后未安装依赖时 hook 不生效；`--no-verify` 可绕过 |
| commitizen | 交互式生成提交信息 | 降低新人上手成本，不替代 CI 校验 |
| lint-staged | 只对暂存文件跑格式与检查 | 与 pre-commit 配合；不要掩盖失败 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 本地 hook | 只做快速反馈，不作为唯一门禁（必须） | 使用 hook | `.husky/`、配置 | 「本地 hook + CI 双保险」 |
| CI 校验 | squash 校验 PR 标题；rebase 校验全部提交（必须） | 有 PR | 工作流、检查名 | 「CI 校验对象与合并方式一致」 |
| 跳过 hook | `--no-verify` 仅在用户明确同意时使用，并记录原因（必须） | 紧急或工具故障 | 提交记录、PR 说明 | 「默认不跳过；跳过需说明」 |
| hook 安装 | 贡献指南写清安装命令与 `core.hooksPath`（推荐） | 新贡献者 | 贡献指南、包脚本 | 「克隆后执行安装命令」 |
| 检查名 | CI 检查名变更时同步分支规则，避免 PR 永久等待（必须） | 有必需检查 | 平台规则、工作流 | 「改名同时更新必需检查列表」 |

### 7. 提交内容卫生

- 提交前核对 `git diff --cached`，确认没有密钥、调试输出、临时文件、无关改动。
- 生成物、覆盖率、日志与数据库转储的入库例外按 `structure/cross-cutting-assets.md` 判断；不入库的大文件走 LFS 或对象存储。
- 不提交空提交；不把多个无关目标塞进同一提交。
- 关闭 issue 的关键字放在 PR 描述或合并信息中，提交正文可引用 issue 号。
- 提交信息不写内部地址、凭据、用户数据；示例值用占位符。
- 作者与提交者邮箱应为可追溯地址，不用 `root@localhost` 之类共享身份。

## 项目化示例

**S 单人私有工具仓**：Conventional Commits；不强制 DCO；提交前核对暂存；`commit-msg` hook 可选；squash 时只要求 PR 标题。规则 3–4 条。

**M 公开库**：commitlint + CI 校验 PR 标题；要求 DCO；发布产物时启用签名；贡献指南写 hook 安装；squash 合并。规则引用配置与检查名。

**rebase 工作流**：每条提交都要能独立构建；CI 校验全部提交；分支内先 `rebase -i` 整理，再请求评审；合并信息不使用平台默认文案。

## 核对

```bash
git status --short
git diff --cached --check
git diff --cached
git log --oneline -10
git log -1 --format="%s%n%n%b"
git log --show-signature -1
git interpret-trailers --parse <commit>
npx commitlint --from <base> --to HEAD
```

命令以项目实际脚本为准；未安装的工具不写成已存在。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `update`、`fix bug`、`misc` | 历史不可读，无法回滚定位 | 写 type、scope 与具体动作 |
| 一次提交混合格式化与行为变更 | 评审无法区分等价变换 | 机械改动单独提交 |
| squash 工作流要求逐条提交合规 | 贡献成本高、无收益 | 只校验 PR 标题 |
| rebase 工作流保留 WIP 提交 | 主干历史永久不可读 | 合并前整理提交 |
| 绕过 hook 且不说明 | 格式与检查失效 | 默认不跳过；跳过需记录 |
| 本地 hook 当作唯一门禁 | 新克隆未安装依赖即可绕过 | CI 同时校验 |
| 提交真实密钥或内部地址 | 泄露且进入历史 | 先轮换，再清历史 |
| 使用共享账号提交 | 无法追溯责任人 | 每人独立身份 |

## 边界与指针

- 代码正确性、审查维度与阻塞级别归 `../review/index.md`。
- 版本号推导、CHANGELOG 与发布流程归 `release-and-tags.md`。
- 格式、lint 与类型检查的配置归 `../code-style/index.md` 与 linter；本页只写提交信息与门禁关系。
- 提交签名与平台规则的关系归 `platform-and-permissions.md`；本页写配置与要求。
- 历史改写与撤销归 `recovery-and-incidents.md`。

## 落地参考（核验日期 2026-12-05）

- `@commitlint/cli` 21.3.0 要求 Node 22.12.0 及以上；`husky` 9.1.7 长期未发新版，可评估 `lefthook`、`simple-git-hooks`。
- 工具版本与 Node 要求以当前 release feed 为准；生成规则时不把具体版本写成项目强制项。
- DCO 与 CLA 的选择属于治理决定；本页只给判断条件与落地方式。
