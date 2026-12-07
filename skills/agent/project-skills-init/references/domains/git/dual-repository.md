# 双仓库：公开发行与私有开发

读入时机：同一项目同时有公开与私有两个远端，需要定公开范围、发行提取、推送目标、工作区隔离或处理误推时。

## 适用范围

覆盖「一个本地仓库、两个远端」的组织方式：拓扑选型、远端与推送默认值、公开范围清单、私有候选到公开发行的提取与回合、失败与事故边界。公开路径的目录归属与根文件清单归 `../structure/index.md` 与 `../structure/root-and-metadata.md`；公开 README、CHANGELOG 的内容与同步归 `../docs/index.md`；CI 设计与制品发布执行归 `../operations/index.md`；保护规则与绕过归 `platform-and-permissions.md`；tag 语义与不可变发布归 `release-and-tags.md`；历史清理与凭据泄露归 `recovery-and-incidents.md`；个人本地文件排除归 `local-excludes.md`。

本册只处理「哪些内容可以公开、怎么送到公开仓」；不规定业务分支名、版本号与发布节奏。

## 规范

### 1. 拓扑选型

| 拓扑 | 适用条件 | 主要成本 | 不适用 |
|---|---|---|---|
| 单克隆 + 双远端（推荐） | 公开内容是私有内容的安全子集；一个人或小团队维护；公开发行频率低于开发频率 | 推送目标靠配置保障；一个工作区只能停在一个基线；发行要独立工作树 | 公开与私有几乎没有共享文件，或两边由不同团队维护 |
| 两个独立克隆 | 权限边界清晰；公开与私有各自长期演进；本地不需要同时看到两边 | 跨仓搬运提交与核对；双份依赖、环境与工作区 | 大量共享文件、需要频繁对照两边 |
| 公开上游 + 私有补丁 | 公开仓是上游，私有仓只放内部补丁、部署与私有资料 | 同步上游与补丁冲突；补丁不能回推公开上游 | 公开内容是私有内容的子集（方向相反） |

判定问题只有一个：公开内容是不是私有内容的安全子集。是则用单克隆双远端并按第 4 节提取；否则用两个独立克隆，或公开上游加私有补丁。

不把自动镜像当默认方案：filter-repo、subtree 之类的持续同步会重写提交 SHA、需要机器人身份，过滤清单一变就重写整段公开历史，下游按 SHA 引用会失配，tag 也要重打。发布频率低、公开范围稳定时，显式提取比自动镜像更可控。

### 2. 远端、分支与推送默认值

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 远端命名 | 公开远端 `<public>`、私有远端 `<private>`（推荐） | 双远端 | `git remote -v` | 「公开推送写 `<public>`，开发推送写 `<private>`」 |
| 克隆来源 | 从私有仓克隆时用 `--origin private`，再 `git remote add origin <公开地址>`（必须） | 新开发环境 | `git remote -v` | 「私有先入，公开后加；不让 `origin` 同时承担拉取与推送」 |
| 默认推送远端 | `remote.pushDefault` 指向私有（必须） | 双远端 | `git config --get remote.pushDefault` | 「裸 `git push` 只落入私有仓」 |
| 分支推送目标 | 公开基线用 `branch.<name>.pushRemote` 指公开；开发分支指私有（必须） | 双远端 | `git config --get branch.<name>.pushRemote` | 「每条长期分支单独声明推送目标」 |
| push.default | `simple` 或 `current`，不设 `matching`（必须） | 双远端或单远端 | `git config --get push.default` | 「只推当前分支，不批量推同名分支」 |
| 公开推送形式 | 一律写远端与 refspec（必须） | 双远端 | 推送记录、发布文档 | 「`git push <public> <branch>:<branch>`，不省远端」 |
| 批量推送 | 公开远端禁止 `--all`、`--tags`、`--mirror`（红线） | 双远端 | 推送记录 | 「只推经审核的发行分支与版本 tag」 |
| 命令行工具 | 仓库级操作用 `--repo <owner>/<repo>` 指定目标（推荐） | GitHub CLI | 命令记录 | 「不依赖工具从多个 remote 猜仓库」 |
| 可见性判定 | 读平台设置，不按远端地址或仓库名推断（必须） | 双远端 | 平台设置、`gh repo view <owner>/<repo> --json visibility` | 「公开或私有以平台为准；读不到标待确认」 |

`remote.pushDefault` 只决定默认值，不改变显式 refspec 的结果。把默认推送设为私有，是为了让手误少一条路径；真正防止误推公开的，是第 4 节的基线核对与显式 refspec，两者都要有。

### 3. 公开范围清单

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 清单形式 | 一份显式路径清单，写在项目文档里（推荐发布手册） | 双远端 | 发布文档、发行提交 | 「公开路径逐条列出，新增或调整须审核并同步清单」 |
| 清单覆盖面 | 同时约束提取路径、公开文件树、公开 README/CHANGELOG/LICENSE 与公开 CI | 双远端 | 发行提交、CI 配置 | 「提取与核对都按同一份清单」 |
| 私有开发资料 | 随私有远端跟踪，保持版本控制（必须） | 双远端 | `git ls-files`、目录内容 | 「`AGENTS.md`、`.agents/`、内部 `docs/` 留在私有仓，不进公开发行」 |
| 忽略规则 | 忽略规则不是公开隔离手段（必须） | 双远端 | `.gitignore`、`info/exclude` | 「公开范围由清单与提取控制，不靠 ignore」 |
| 敏感内容 | 公开范围不得出现凭据、真实数据、个人路径、私网地址、内部工单链接（红线） | 双远端 | 暂存差异、扫描结果 | 「发行前核对完整候选树，发现即停止公开」 |
| 第三方资产 | 核对第三方代码与资产的许可证、归属声明与再分发条件（必须） | 有第三方内容 | 依赖清单、许可文件 | 「不满足公开条件的内容不进清单」 |

`.gitignore` 与 `.git/info/exclude` 只影响未跟踪文件是否出现在 `git status` 与能否被 `git add`，对已跟踪文件无效，也不参与 `git push`；推送送出的是该引用可达的提交与对象，不会按路径筛选。把私有文件写进忽略规则、再把它从索引删掉，只解决了「下一次提交」，历史里仍然有它。所以公开与私有之间必须有清单加提取这道工序。

私有开发资料也不该靠本地排除隐藏：它们本来就该在版本控制里，只是归属私有仓。把它们排除出跟踪，等于开发资料只剩本机一份。

### 4. 私有到公开的提取

1. **定候选**：在私有开发分支完成功能与验证，记 `<candidate>`。发行内容与版本决策都在这一侧完成。
2. **取公开基线**：`git fetch <public>`，记 `<base>`（`<public>/main` 的提交）。用 `git merge-base --is-ancestor <base> <candidate>` 确认退出码为 0；公开有新提交时先回合开发分支，再重新定候选，不在旧基线上发行。
3. **建发行工作树**：在开发仓库根目录执行，替换实际版本与路径。

   ```bash
   git worktree add -b release/v<version> ../<repo>-release-v<version> <base>
   ```

4. **提取公开路径**：清单里的路径逐条带入，含新增、修改与删除。

   ```bash
   git restore --source=<candidate> --staged --worktree -- <公开路径>...
   ```

5. **核对推送前状态**：

   ```bash
   git rev-parse HEAD^                      # 应等于 <base>
   git rev-list --count <base>..HEAD        # 应为 1
   git ls-tree -r --name-only HEAD          # 应与公开清单一致，无清单外路径
   git diff --exit-code <candidate> HEAD -- <公开路径>...
   ```

   公开侧能跑的检查（类型检查、测试、链接检查、打包）都在发行工作树跑一遍；只依赖公开文件，不引用私有仓的脚本或数据。

6. **提交与推送**：创建单条 `release: v<version>` 提交；再 `git fetch <public>` 确认 `<base>` 未变；`git push <public> release/v<version>:release/v<version>` 只推这一条发行分支。
7. **合并与回合**：在公开仓建 PR，通过必需检查后 squash 合并。回到开发工作区，`git fetch <public> main:main` 快进未被检出的本地 `main`，在开发分支合并 `main`，确认私有资料与开发历史完整后推私有。
8. **打 tag**：在公开合并后的 `main` 提交上创建 tag，只推该 tag；语义与不可变性按 `release-and-tags.md`。
9. **清理**：确认工作树干净后 `git worktree remove`。

发行分支只承担一次发行：合并后公开 `main` 与私有开发历史是两份不同的历史，同一改动在两边的 SHA 不同，不能指望互相 fast-forward。

### 5. 其他内容通道

| 通道 | 做法 | 适用 | 代价 |
|---|---|---|---|
| 发行提取（默认） | 按第 4 节从候选提取公开路径，单条发行提交 | 公开发行频率低于开发频率 | 每次发行一次人工核对 |
| 按内容回合 | cherry-pick 或反向 `git restore`，把公开侧修复带回开发 | 已发布版本的缺陷修复 | 两处都要验证；容易漏回合 |
| 双仓独立维护 | 两边各写一次共享文件 | 共享文件很少 | 重复维护与漂移，需要登记 |

公开仓上的贡献走公开侧 PR；合并后同样要回合开发分支，否则下一个发行候选缺少这些修复。私有补丁不回推公开上游，除非转成上游 PR 并获接受。

### 6. 失败与事故

| 现象 | 先查什么 | 处理 |
|---|---|---|
| 私有分支或完整历史被推到公开 | 推送记录、公开仓引用与对象 | 立即停止后续公开操作；按 `recovery-and-incidents.md` 确认影响范围、请求平台清理、必要时轮换凭据 |
| 公开树出现清单外路径 | `git ls-tree -r --name-only`、清单 | 补清单或修正发行工作树，重新提交；不直接往公开 `main` 追加修补提交 |
| 公开与私有分叉 | `git log --left-right`、`merge-base` | 先回合开发分支再重新发行；不在公开 `main` 上 rebase 或强推 |
| 发行后未回合开发 | 开发分支是否包含公开合并提交 | 立即回合并验证，再继续开发 |
| 公开 CI 依赖私有脚本 | 工作流引用的路径 | 把脚本纳入公开清单，或让公开 CI 只依赖公开文件 |
| 发行工作树有未提交改动 | `git status --short` | 提交、stash 或确认放弃，再 `git worktree remove` |
| 认证或权限错配 | 实际推送 URL、凭据范围 | 公开推送用有公开写权限的身份，私有推送用私有权限；不把凭据写进 URL |
| 平台可见性与预期不符 | 平台设置、`gh repo view` | 先改设置或停止外发；不按仓库名假定可见性 |

### 7. 项目化示例

**S 单人双仓库工具或插件**：单克隆；`main` 跟踪公开、`develop` 跟踪私有；`remote.pushDefault` 指私有；发行用独立工作树提取；个人资料进 `info/exclude`。规则 5–7 条。

**M 团队双仓库产品**：公开 `main` 开规则集（PR、必需检查、squash、禁强推与删除），私有开发分支不设保护；发行 PR 由维护者合并；公开仓只跑公开侧 CI。规则引用平台设置与检查名。

**公开上游 + 私有补丁**：`upstream` 指公开上游、`origin` 指私有仓；从 `upstream` 同步后在私有补丁分支回合；私有提交不回推上游，改动以上游 PR 形式提交。

### 8. 核对

```bash
git remote -v
git config --get remote.pushDefault
git config --get-regexp '^branch\..*\.(remote|pushRemote|merge)$'
git branch -vv
git worktree list
git merge-base --is-ancestor <base> <candidate>
git rev-list --count <base>..<candidate>
git ls-tree -r --name-only <ref>
git diff --exit-code <candidate> <ref> -- <公开路径>...
gh repo view <owner>/<repo> --json visibility,defaultBranchRef
```

推送、创建远端分支与改平台设置属于写操作；生成阶段只核对定义与本地可读状态，不实际推送。`git merge-base --is-ancestor` 用退出码 0 表示「是祖先」，1 表示「不是」，不要把任何非 0 都当成环境错误。

### 9. 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 用 `.gitignore` 或 `info/exclude` 隔离私有文件 | 已跟踪文件仍随推送送出，历史也仍在 | 公开范围用清单加发行提取控制 |
| 把 `develop` 或完整开发历史推向公开 | 私有资料与提交历史公开，不可撤回 | 只推从公开基线提取的单条发行分支 |
| 对公开远端 `git push --mirror` 或 `--tags` | 全部引用与历史外发 | 只推经审核的单个分支与 tag |
| 在私有 `main` 上直接提交并推公开 | 公开历史混入开发提交 | 公开发行走独立工作树与 PR |
| 在公开 `main` 上 rebase 或强推 | 公共历史被改写，下游断链 | 公开侧只追加合并提交 |
| 公开清单与实际文件树不一致 | 公开仓缺文件或多出私有文件 | 每次发行核对 `git ls-tree` 与 `git diff` |
| 把私有开发资料加入本地排除 | 开发资料只剩本机一份，公开范围并未改变 | 随私有仓跟踪，不进公开清单 |
| 公开 CI 调用私有仓脚本 | 公开侧流水线必然失败或越权 | 公开 CI 只依赖公开文件 |
| 发行后不回合开发 | 下个候选缺少公开修复，发布回退 | 合并后立即回合并验证 |
| 按仓库名判断公开或私有 | 把私有仓当公开仓推送 | 读平台设置，读不到标待确认 |

### 10. 边界与指针

- 公开路径的目录归属、根文件清单与协作文件位置归 `../structure/index.md` 与 `../structure/root-and-metadata.md`；本册只管清单的核对与提取。
- 公开 README、CHANGELOG 的内容与同步归 `../docs/index.md`；版本号与 `CHANGELOG` 格式归 `release-and-tags.md`。
- CI 设计、制品构建与发布执行归 `../operations/index.md`；公开仓保护规则、必需检查与绕过名单归 `platform-and-permissions.md`。
- 撤销、历史改写、凭据泄露与公开事故处置归 `recovery-and-incidents.md`。
- 个人本地文件与 `.git/info/exclude` 归 `local-excludes.md`；fork 场景仍用 `origin` 与 `upstream`，不按双仓库处理。
- 分支命名、提交格式与合并方式分别归 `branching.md`、`commits.md`、`pull-requests.md`。

## 落地参考（核验日期 2026-12-07）

- `remote.pushDefault` 决定所有分支的默认推送远端，`branch.<name>.pushRemote` 按分支覆盖，`push.default=simple` 只推当前分支到其上游；显式 refspec 始终优先于默认值。
- 忽略规则只影响未跟踪文件，不参与推送内容筛选；推送送出的是该引用可达的提交与对象，因此发行提交的父提交必须是公开基线。
- `git worktree` 自 Git 2.5 提供，`git restore --source` 自 Git 2.23 提供；旧版本用 `git checkout <candidate> -- <路径>` 等价提取，但删除需要额外处理。
- `git clone --origin <name>` 用于让私有仓先成为 `origin`，再加公开远端；克隆后核对 `git remote -v` 与分支跟踪关系。
- 平台可见性、Rulesets、必需检查与合并方式随套餐变化，生成前按当前文档复核；`gh` 的仓库级命令用 `--repo` 显式指定目标。
- 持续镜像（filter-repo、subtree split）会重写提交 SHA，过滤清单变化会重写整段历史；只在确有稳定同步需求且能接受 SHA 变更时采用。
