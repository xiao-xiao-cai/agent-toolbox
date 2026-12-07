# 根目录、协作文件与归档

读入时机：新建仓库、整理根目录、补协作文件与模板、决定 CI 配置位置、处理过时内容与归档时。

## 适用范围

覆盖根目录的三类文件与项数判定、最小集与推荐集、协作文件矩阵与内容规则归属、GitHub 社区健康文件的位置优先级、根目录禁放清单、归档位置与方式。`.gitignore`、`.gitattributes`、`.editorconfig` 的写法与验证归 Git 模块 `repository-hygiene.md`，本册只登记根目录位置与存在性；CODEOWNERS 的归属与审批规则归 Git 模块 `platform-and-permissions.md`；dependabot 与依赖更新归 Git 模块 `supply-chain.md`；文档内容与读者入口归 `../docs/index.md`；测试、配置模板与产物目录的内部结构归 `cross-cutting-assets.md`。

## 规范

### 1. 根目录的三类文件与项数判定

| 类别 | 典型项 | 判定 |
|---|---|---|
| 元数据 | `README.md`、`LICENSE`、`CHANGELOG.md`、`CONTRIBUTING.md`、`SECURITY.md`、`CODE_OF_CONDUCT.md`、`SUPPORT.md` | 描述仓库本身，不属于任何源码目录 |
| 入口配置 | `package.json`、`pyproject.toml`、`pom.xml`、`Cargo.toml`、`go.mod`、构建与框架配置、`Dockerfile`、`compose.yaml`、`Makefile` | 构建或运行从根读取，移动即失效 |
| 锁文件 | `pnpm-lock.yaml`、`package-lock.json`、`yarn.lock`、`uv.lock`、`Cargo.lock`、`go.sum`、`gradle.lockfile` | 由包管理器在根生成与校验 |

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 三类划分 | 根目录只放元数据、入口配置与锁文件，其余进子目录（必须） | 所有仓库 | 根目录清单 | 「根目录新增文件前，先判断是否属于三类之一」 |
| 项数上限 | 根目录直接子项不超过 25 项（推荐，经验值（非标准）） | 所有仓库 | `git ls-files` 的根级文件数与目录数 | 「根目录项数接近上限时，先合并目录再新增文件」 |
| 全局目录 | 只保留少量全局目录：源码根、`docs/`、`scripts/`、`tests/`、`.github/`（推荐） | 有文档、脚本或测试 | 目录清单与职责 | 「新增顶层目录前，确认它不属于已有目录的职责」 |
| 框架强制文件 | 平台或框架要求在根读取的文件按官方布局保留，不强行移动（必须） | Next.js、Django、Go、Cargo、Tauri 等 | 框架配置、官方布局 | 「根目录保留 `manage.py`、`go.mod` 等官方要求项，偏差单列」 |
| 理由可陈述 | 每个根级项能写出一句「为什么必须在根」（推荐） | 所有仓库 | 根目录清单与构建配置 | 「整理根目录时逐项写理由，写不出的移入子目录」 |

### 2. 最小集与推荐集

| 文件或目录 | 档位 | 放在哪 | 内容规则归谁 |
|---|---|---|---|
| 依赖清单与锁文件 | 必须 | 根，多包仓库在 workspace 根 | 入库策略归 Git 模块 `repository-hygiene.md` |
| `.gitignore` | 必须 | 根 | 写法与验证归 Git 模块 `repository-hygiene.md` |
| `.gitattributes`、`.editorconfig` | 推荐 | 根 | 写法归 Git 模块 `repository-hygiene.md` |
| `.env.example` | 有环境变量时 必须 | 根 | 内容归 `cross-cutting-assets.md`，取值与密钥归 `../operations/index.md`，位置归本册 |
| `Dockerfile`、`compose.yaml` | 有容器部署时 推荐 | 根 | 归 `../operations/index.md` |
| `docs/`、`scripts/`、`tests/` | 推荐 | 根 | 文档内容归 `../docs/index.md`，测试与脚本位置归 `cross-cutting-assets.md` |

README、LICENSE、CHANGELOG 与协作文件见第 3 节；最小集由「许可、依赖清单与锁文件、忽略规则、配置模板」加上第 3 节的必需要项组成，推荐集按公开度、发布方式与部署形态增减，不为了齐备而建空文件。

### 3. 协作文件矩阵

| 文件 | 位置 | 公开仓库 | 私有仓库 | 内容规则归谁 |
|---|---|---|---|---|
| `README.md` | 根 | 必须 | 推荐 | `../docs/index.md` |
| `LICENSE` | 根 | 必须 | 按分发方式 | 许可选择由用户决定 |
| `CONTRIBUTING.md` | `.github/`、根或 `docs/` | 必须 | 推荐 | `../docs/index.md` |
| `SECURITY.md` | `.github/`、根或 `docs/` | 必须 | 推荐 | 报告流程归 `../docs/index.md`，支持范围与 `supply-chain.md` 对齐 |
| `CODE_OF_CONDUCT.md` | `.github/`、根或 `docs/` | 推荐 | 可选 | `../docs/index.md` |
| `SUPPORT.md` | `.github/`、根或 `docs/` | 可选 | 可选 | `../docs/index.md` |
| `CHANGELOG.md` | 根 | 有发布时 | 有发布时 | 格式归 Git 模块 `release-and-tags.md`，内容归 `../docs/index.md` |
| `CODEOWNERS` | `.github/`、根或 `docs/` | 推荐 | 可选 | Git 模块 `platform-and-permissions.md` |
| Issue 模板 | `.github/ISSUE_TEMPLATE/` | 推荐 | 可选 | `../docs/index.md` |
| PR 模板 | `.github/pull_request_template.md` | 必须 | 推荐 | Git 模块 `pull-requests.md` |
| CI 配置 | `.github/workflows/`、`.gitlab-ci.yml`、`Jenkinsfile`、`.circleci/config.yml` | 必须 | 必须 | 流水线设计归 `../operations/index.md` |
| `.editorconfig` | 根 | 推荐 | 推荐 | 写法归 Git 模块 `repository-hygiene.md` |
| `.env.example` | 根 | 必须 | 必须 | 内容归 `cross-cutting-assets.md`，取值与密钥归 `../operations/index.md`，位置归本册 |
| 锁文件 | 根，多包在 workspace 根 | 必须 | 必须 | 入库策略归 Git 模块 `repository-hygiene.md` |
| `.github/dependabot.yml` | `.github/` | 推荐 | 推荐 | Git 模块 `supply-chain.md` |

同一文件只保留一处，改名或迁移时删除旧位置；根与 `.github/` 各留一份会让平台读取其中一份、另一份长期失真。

双仓库项目中，公开文件树由显式路径清单约束：清单的维护与发行提取核对归 Git 模块 `dual-repository.md`，清单内每个路径的归位仍按本册。

### 4. GitHub 社区健康文件的位置优先级

| 位置 | 识别顺序 | 适用文件 | 说明 |
|---|---|---|---|
| `.github/` | 第一 | `CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`SECURITY.md`、`SUPPORT.md`、`GOVERNANCE.md` | 同仓库有多份时优先这里，根目录可保持干净 |
| 仓库根 | 第二 | 同上 | 只有一份仓库级文件、且不设 `.github/` 时使用 |
| `docs/` | 第三 | 同上 | 文档站集中在 `docs/` 时使用 |

| 项 | 位置 | 依据 |
|---|---|---|
| Issue 模板 | `.github/ISSUE_TEMPLATE/` | 平台只识别此处 |
| PR 模板 | `.github/pull_request_template.md` | 本模块统一取一处，兼容位置不采用 |
| dependabot 配置 | `.github/dependabot.yml` | 平台固定位置 |
| Actions 工作流 | `.github/workflows/` | 平台固定位置 |
| 赞助配置 | `.github/FUNDING.yml` | 平台只识别此处 |

只放 `.github/` 的项不要散落到根目录：Issue 模板放到根目录等于没有，PR 模板出现多份时只有一处生效。平台还支持在组织级 `.github` 仓库放默认社区健康文件，团队级复用时按平台文档核对。

### 5. 根目录禁放清单

| 类别 | 例子 | 处置 |
|---|---|---|
| 业务源码 | `user.py`、`OrderService.java` | 移入源码根，根目录只留装配入口 |
| 构建产物 | `dist/`、`build/`、`target/`、`.next/`、`out/` | 移出索引并忽略，规则归 Git 模块 |
| 日志与数据文件 | `*.log`、`*.sqlite`、`dump.csv` | 删除或移出仓库，需要共享时走对象存储 |
| 个人内容 | 笔记、草稿、临时待办清单 | 放 `docs/` 或本地忽略 |
| 真实密钥与本地配置 | `.env`、`*.pem`、`*.key`、`secrets.*` | 轮换后清理，处置顺序归 Git 模块 |
| 并列启动脚本 | `run.py`、`server.py`、`app.py` | 收敛为一个装配入口，其余改薄壳或删除 |
| 归档副本 | `old/`、`bak/`、`final/`、`copy/` | 用 `archive/` 加指向说明，或直接删除 |
| 编辑器个人目录 | `.idea/`、`.vscode/` 的个人配置 | 忽略，只提交团队共享的 settings |

### 6. 归档

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 归档位置 | 过时内容移入 `archive/`，并在目录内写指向说明（推荐） | 旧实现或旧文档仍有参考价值 | `archive/` 目录、引用它的链接 | 「`archive/<主题>/README.md` 写保留原因、替代位置与删除条件」 |
| 禁止副本 | 不用 `old/`、`bak/`、`final`、`copy` 等目录承载副本（必须） | 所有仓库 | 目录清单 | 「按日期或主题归档，不建 `final2`、`old_new`」 |
| 移动方式 | 用 `git mv` 移动，保留历史，不复制后删除（必须） | 归档与改名 | 提交历史 | 「归档单独成一次提交，便于回溯与回滚」 |
| 构建隔离 | 归档目录不进入构建、测试与文档站导航（必须） | 有构建链或站点 | 构建配置、测试配置、导航配置 | 「构建与测试不引用 `archive/`，站点导航排除该目录」 |
| 删除优先 | 无参考价值的内容直接删除，历史留在 Git（推荐） | 临时脚本、实验代码 | 引用情况与未合并分支 | 「删除前确认无引用，删除方式归 Git 模块」 |
| 归档清单 | `archive/README.md` 列出条目与删除条件（推荐） | 归档条目超过 3 个 | `archive/` 目录 | 「每条写原位置、归档日期、替代物」 |

归档不是第二个源码区：保留是为了可检索，不是为了继续维护；仍在演进的内容放回正式目录，需要长期保留的实验放分支或独立仓库。

## 项目化示例

**S 单人私有工具仓**：根目录 10–14 项，`README.md`、`LICENSE`（按分发方式）、依赖清单与锁文件、`.gitignore`、`.gitattributes`、`.editorconfig`、`.env.example`、`src/`、`tests/`、`docs/`、`scripts/`；`.github/` 只放 `workflows/ci.yml`；不建 `CODE_OF_CONDUCT.md`、`SUPPORT.md`、`CODEOWNERS`。归档只留 `archive/` 与说明。规则 3–5 条。

**M 公开库**：根目录不超过 20 项；`.github/` 下放 `CONTRIBUTING.md`、`SECURITY.md`、`ISSUE_TEMPLATE/`、`pull_request_template.md`、`dependabot.yml`、`CODEOWNERS`；根目录保留 `README.md`、`LICENSE`、`CHANGELOG.md`、`.env.example`；同一文件只留 `.github/` 一处。规则 6–8 条，含社区文件三处取一、归档不改历史。

**L 组织级多包仓库**：根目录只放 workspace 清单、锁文件、`README.md`、`LICENSE`、`CODEOWNERS`、`.github/` 与少量全局目录；每个包的 `README.md` 放包内；`SECURITY.md` 写支持范围；归档按包内 `archive/`。规则 8–12 条，含根目录项数、协作文件归属、归档指向与构建隔离。

## 核对

```bash
git ls-files | awk -F/ 'NF==1' | sort
git ls-files | awk -F/ 'NF==1' | wc -l
git ls-files | grep -E '(^|/)(CONTRIBUTING|SECURITY|SUPPORT|CODE_OF_CONDUCT)\.md$'
git ls-files .github
git ls-files | grep -E '(^|/)(old|bak|backup|final|copy)(/|$)'
git ls-files | grep -E '(^|/)archive/'
```

人工步骤：

- 逐项写根目录每个直接子项的存在理由，写不出的移入子目录或删除。
- 统计根目录项数，超过 25 项时合并目录，而不是逐个判断。
- 对照公开与私有列确认必需文件齐备，并确认同一文件只有一处。
- 归档目录检查指向说明、删除条件与构建引用；文档站导航不含 `archive/`。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 根目录 40 项以上 | 导航成本高，新人无法判断入口 | 按三类文件归并，其余移入子目录 |
| 临时脚本与笔记放根 | 根目录退化为草稿区 | 放 `scripts/` 或本地忽略 |
| 同一文件同时存在根与 `.github/` | 平台只读一处，另一份长期失真 | 只保留 `.github/` 一处，删除副本 |
| Issue 模板放根目录 | 平台不识别，等于没有 | 移到 `.github/ISSUE_TEMPLATE/` |
| 归档用 `old/`、`final/` | 无法判断保留原因与删除条件 | 用 `archive/` 加指向说明 |
| 归档内容进入构建 | 构建变慢，旧代码混入产物 | 构建与测试排除 `archive/` |
| 私有仓库不写 `SECURITY.md` | 转为对外分发时缺报告渠道 | 按公开度补齐，或写内部报告入口 |
| 应用未提交锁文件 | 依赖漂移，CI 与本地不一致 | 应用提交锁文件，库按生态决定 |

## 边界与指针

- `.gitignore`、`.gitattributes`、`.editorconfig` 的写法与验证归 Git 模块 `repository-hygiene.md`；本册只登记根目录位置与存在性。
- CODEOWNERS 的归属、审批与保护规则归 Git 模块 `platform-and-permissions.md`；本册只登记可放位置。
- dependabot、依赖更新与密钥扫描归 Git 模块 `supply-chain.md`。
- 文档内容、导航与站点构建归 `../docs/index.md`；文档仓库的目录组织归 `document-repo.md`。
- 测试目录、配置模板的键、产物与生成代码归 `cross-cutting-assets.md`，键的取值归 `../operations/index.md`。
- CHANGELOG 的格式与版本语义归 Git 模块 `release-and-tags.md`，内容归 `../docs/index.md`；本册只登记文件位置。
- 删除方式、历史清理与密钥泄露处置归 Git 模块 `recovery-and-incidents.md`。
- 根目录项数上限与「三类文件」划分是工程经验（非标准），写成项目规则时保留标注。

## 落地参考（核验日期 2026-12-05）

- GitHub 社区健康文件的位置优先级为 `.github/` 高于根、根高于 `docs/`，见 GitHub Docs 的默认社区健康文件页。
- Issue 模板、`FUNDING.yml` 与 dependabot 配置只识别 `.github/`；PR 模板的平台兼容位置包含根与 `docs/`，本模块只取 `.github/` 一处。
- `CHANGELOG.md` 的文件名依据 Keep a Changelog 1.1.0 的建议，格式细节以该规范当前版本为准。
- 根目录不超过 25 项、三类文件划分来自 2026-12-05 版目录结构调研稿，不是标准，不写成硬门槛。
- 平台识别位置与默认社区文件能力会变化，生成项目规则前复核平台当前文档。
