# 推送、同步与冲突边界

读入时机：推送、拉取同步、fork 同步、force push、分叉处理、冲突、认证失败或 hook 拒绝时。

## 适用范围

覆盖本地与远端之间的移动：远端与跟踪关系、fetch/pull/rebase/merge 的选择、force push 与共享历史、推送前核对、常见失败模式、子模块与 LFS 推送、认证与权限。撤销与历史修复归 `recovery-and-incidents.md`；平台保护与权限配置归 `platform-and-permissions.md`；冲突中的代码语义归 `../review/index.md` 与各领域卡。

## 规范

### 1. 远端与跟踪

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 远端命名 | 同仓用 `origin`；fork 场景加 `upstream`（推荐） | 有远端 | `git remote -v` | 「从 `upstream/main` 同步，推到 `origin`」 |
| 多远端命名 | 公开远端 `<public>`、私有远端 `<private>`，不按 `origin` 猜角色（推荐） | 同一项目双远端 | `git remote -v`、推送记录 | 「公开推送写 `<public>`，开发推送写 `<private>`」 |
| 默认推送 | `remote.pushDefault` 指向私有远端（必须） | 双远端 | `git config --get remote.pushDefault` | 「裸 `git push` 只落入私有仓」 |
| 公开推送范围 | 只推经审核的发行分支与版本 tag，显式写远端与 refspec（必须） | 双远端 | 推送记录、发布文档 | 「`git push <public> <branch>:<branch>`，不省远端」 |
| 跟踪关系 | 新分支首次推送用 `-u` 建立跟踪（推荐） | 主题分支 | `git branch -vv` | 「首次推送后确认 `@{u}`」 |
| push.default | 用 `simple` 或 `current`，不设 `matching`（推荐） | 多分支仓库 | `git config --get push.default` | 「只推当前分支，不批量推所有同名分支」 |
| 浅克隆 | 浅克隆或部分克隆要记录补齐方式（可选） | CI、大仓库 | `git rev-parse --is-shallow-repository` | 「需要历史时先 `fetch --unshallow`」 |
| 远端清理 | 定期 `git fetch --prune`，清理已删除分支的追踪引用（推荐） | 长期仓库 | 分支列表 | 「合并后清理追踪引用」 |

### 2. 同步策略

| 场景 | 推荐做法 | 禁止或避免 | 核对 |
|---|---|---|---|
| 更新本地默认分支 | `git fetch` 后 `git pull --ff-only` | 在 `main` 上产生本地合并提交 | `git status -sb` |
| 更新个人主题分支 | `git fetch` 后在分支上 rebase 到 `origin/main` | rebase 共享分支 | `git log --oneline @{u}..` |
| 更新多人共享分支 | merge，并说明原因 | rebase 后强推 | 历史形态、评审记录 |
| 本地与远端分叉 | 先看 ahead/behind，再选 merge 或 rebase | 盲目 `pull` 制造合并提交 | `git log --left-right` |
| 工作区有改动 | stash、WIP 提交或 worktree | 带未提交改动切换或 rebase | `git status --short` |
| fork 同步 | `fetch upstream` 后 rebase 到 `upstream/main`，推 `origin` | 从陈旧 fork 直接提 PR | 上游提交、PR base |

`git pull` 默认可能产生合并提交。默认分支优先 `--ff-only`，个人分支优先 `fetch` + `rebase`；选择写进贡献指南，避免同一仓库出现多种同步方式。

### 3. Force push 与共享历史

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 共享分支 | 禁止 force push 或改写已推送历史（红线） | `main`、release、多人分支 | 保护规则、分支所有者 | 「共享分支只追加提交」 |
| 个人分支 | 可用 `--force-with-lease`，不用裸 `--force`（必须） | 改写自己的 PR 分支 | 分支归属、评审记录 | 「改写前通知评审者，改写后重跑检查」 |
| 改写前备份 | 打备份分支或记录原 SHA（推荐） | 交互式 rebase、filter-repo | reflog、备份分支 | 「改写前留 `backup/<name>`」 |
| 保护分支 | 平台拒绝时走 PR 或紧急绕过流程（必须） | 分支受保护 | 平台规则 | 「不尝试绕过保护；按绕过流程留痕」 |
| 推送 tag | 只推目标 tag，不用 `git push --tags`（推荐） | 发布 | tag 列表 | 「显式 `git push origin <tag>`」 |
| 公开远端批量推送 | 禁止 `--all`、`--tags`、`--mirror`（红线） | 双远端 | 推送记录、远端引用 | 「只推单个发行分支与目标 tag」 |

`--force-with-lease` 只能降低覆盖他人提交的风险，不能把共享分支的改写变成安全操作。改写已推送提交后，所有协作者都要重新同步；未通知就强推，等于让他人基于旧历史继续工作。

### 4. 推送前检查

- 确认没有密钥、调试输出、临时文件与无关改动。
- 确认测试与检查已在本地通过；未运行的写「环境受限未验证」。
- 确认大文件、LFS、子模块状态；LFS 未安装时推送会失败或只推指针。
- 确认目标远端与分支；fork 场景别把上游当 `origin`。
- 确认 hook 已安装；本地 hook 失败不跳过，除非用户同意。

### 5. 失败模式

| 现象 | 先查什么 | 处理 |
|---|---|---|
| `non-fast-forward` | 远端是否有新提交 | fetch 后 rebase 或 merge；共享分支不 force |
| 保护分支拒绝 | 平台规则、必需检查、批准 | 走 PR；紧急绕过按流程留痕 |
| hook 拒绝 | 具体 hook 与输出 | 修复问题；不默认 `--no-verify` |
| 认证失败 | 远端 URL、凭据、令牌范围、SSH key | 修正认证；不把凭据写进 URL |
| LFS 推送失败 | LFS 是否安装、配额、远端支持 | 安装 LFS、核对配额；不绕过 |
| 子模块权限失败 | 子模块 URL、访问权限 | 修正权限或改用包依赖 |
| 网络中断 | 已推送的 ref 与对象 | 重试前核对远端状态，不重复强推 |
| tag 已存在 | 本地与远端 tag 指向 | 不移动已发布 tag；必要时发新版本 |
| 误推私有分支到公开远端 | 推送记录、公开远端引用与对象 | 停止后续公开操作；按 `recovery-and-incidents.md` 确认影响范围并清理 |

### 6. 子模块与 LFS 推送

- 子模块先提交子模块内变更，再提交父仓库的 gitlink；顺序反了会指向不存在的提交。
- 克隆后执行 `git submodule update --init --recursive`；CI 检出也要显式开启。
- 推送子模块用 `git push --recurse-submodules=check` 或 `on-demand`，确保父仓库引用的提交可达。
- LFS 文件先 `git lfs track` 并提交 `.gitattributes`；推送普通 `git push` 会一并推 LFS 对象，前提是本地已安装 LFS。
- 迁移或重写包含 LFS 的历史前先备份，并确认远端保留策略。

### 7. 认证与权限

| 主体 | 推荐 | 约束 |
|---|---|---|
| 个人 | SSH key 或 HTTPS + 凭据管理器 | 私钥不写进仓库；口令不进命令行历史 |
| 自动化 | 细粒度 PAT 或 GitHub App / OIDC | 设过期时间，按仓库授权，不共用个人令牌 |
| CI | 平台临时令牌 | 最小权限；发布 job 单独提权 |
| fork 贡献者 | 推自己的 `origin`，向上游提 PR | 不要求上游写权限 |

不要在远端 URL 中嵌入令牌；不要把凭据写入 `.git/config` 后提交或分享。令牌泄露的处置见 `recovery-and-incidents.md`。

## 项目化示例

**S 单人私有工具仓**：`origin` + `main`；本地 `main` 用 `pull --ff-only`；主题分支 rebase 后用 `--force-with-lease`；推送前核对暂存。规则 3–4 条。

**M 团队仓库**：`main` 受保护；主题分支从 `origin/main` 切出；PR 更新用 rebase；禁用共享分支强推；合并后 `fetch --prune`。规则引用平台规则与检查名。

**Fork 贡献**：`origin` 为个人 fork，`upstream` 为上游；从 `upstream/main` 同步；PR base 指向上游 `main`；不向上游直推。

**双远端（公开发行 + 私有开发）**：`<public>` 与 `<private>` 各司其职；默认推送指私有；开发分支只推私有；公开发行只推提取后的单条发行分支与之对应的 tag；提交与推送核对见 `dual-repository.md`。

## 核对

```bash
git status -sb
git log --oneline @{u}..
git diff --check
git diff --stat
git diff --cached
```

推送、强推与删除远端分支属于写操作；生成阶段只核对定义与本地可读状态，不实际推送。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 对 `main` 执行 `git push --force` | 覆盖他人提交，历史不可恢复 | 共享分支只追加；改写个人分支用 `--force-with-lease` |
| 带未提交改动切分支 | 改动丢失或带错分支 | stash、WIP 提交或 worktree |
| 盲目 `git pull` | 产生无意义合并提交与冲突 | 先 fetch，按分支类型选 ff-only 或 rebase |
| `git push --tags` 批量推 | 推送未准备或不应发布的 tag | 只推目标 tag |
| 把令牌写进远端 URL | 泄露到配置、日志、截图 | 用凭据管理器或环境注入 |
| 子模块先推父仓库 | 父仓库指向不存在的提交 | 先推子模块，再推父仓库 |
| 忽略 LFS 安装 | 远端只收到指针，克隆缺文件 | 安装 LFS，核对配额与 `.gitattributes` |
| 用 `git clean -fdx` 清理 | 删除未跟踪的本地文件，不可恢复 | 先 `-n` 预览，取得确认 |
| 双远端项目只配一个默认推送目标 | 手误把开发分支推到公开远端 | 默认推送指私有；公开推送写远端与 refspec |
| 把开发分支或完整历史推向公开 | 私有资料外发，删引用也收不回对象 | 只推从公开基线提取的单条发行分支 |

## 边界与指针

- 撤销、回滚、历史改写与事故处置归 `recovery-and-incidents.md`。
- 分支保护、必需检查、权限与绕过归 `platform-and-permissions.md`。
- 冲突涉及的代码语义、契约与测试归 `../review/index.md`、`../testing/index.md` 与各领域卡；本页只写操作边界。
- 提交信息与签名归 `commits.md`。
- 发布 tag 与不可变发布归 `release-and-tags.md`。
- 公开与私有两个远端的推送默认值、公开范围与发行提取归 `dual-repository.md`；本页只写推送与同步操作。

## 落地参考（核验日期 2026-12-05）

- `--force-with-lease` 在远端引用被他人更新时会拒绝；比裸 `--force` 安全，但不改变「共享分支禁止改写」的结论。
- 部分托管平台对 LFS、子模块检出与 protected branch 的推送限制不同；以当前平台文档为准。
- 认证方式（SSH、HTTPS、PAT、OIDC）的可用范围随平台与组织策略变化，生成前复核。
