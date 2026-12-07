# 构建发布与运维（模块入口）

读入时机：命中配置与密钥、依赖与锁文件、构建产物、环境、迁移执行、发布与回滚、健康检查、容量、日志平台、告警、SLO 或基础设施安全时。

本模块是运维规范全集，不是项目规则。先按画像选分册，再按 `../../adaptation.md` 选条目、核证据、压缩成 5–12 条。

## 先选分册（基础三册 = `config-and-secrets`、`dependencies-and-supply-chain`、`release-and-rollback`）

| 画像信号 | 必读 | 选读 | 可跳过 |
|---|---|---|---|
| 所有需要部署的项目 | 基础三册 | `environments-and-artifacts` | 迁移、SLO、基础设施安全 |
| 单环境、内部工具、原型 | 基础三册 | — | 迁移、SLO、容量 |
| 多环境、容器、Kubernetes | 基础三册 + `environments-and-artifacts` + `health-and-capacity` | `observability-platform` | — |
| 有数据库或数据迁移 | 基础三册 + `migrations` | `environments-and-artifacts` | SLO |
| 有灰度、蓝绿、金丝雀或特性开关 | 基础三册 + `release-and-rollback` | `observability-platform` | — |
| 有 SLO、值班或事故复盘 | 基础三册 + `observability-platform` | `health-and-capacity` | — |
| 强合规、多租户、受监管 | 基础三册 + `infrastructure-security` + `observability-platform` | `migrations` | — |
| 库、SDK、CLI 发布 | `dependencies-and-supply-chain` + `environments-and-artifacts` + `release-and-rollback` | `health-and-capacity` | 迁移、SLO |
| 文档站或静态站点 | `config-and-secrets` + `environments-and-artifacts` + `release-and-rollback` | — | 迁移、容量 |
| 只有部署草案、尚无环境 | `config-and-secrets` + `dependencies-and-supply-chain` | `release-and-rollback` | 其余进待建立 |

## 管什么、不管什么

管：配置分层与取值、启动校验、密钥存放与轮换、依赖清单与锁文件、版本选择与升级节奏、SCA 与 SBOM、制品不可变与晋级、环境一致性与差异、迁移执行窗口与回填、备份与恢复演练、发布策略与灰度、回滚、健康检查与优雅停机、容量与连接池、日志采集与保留、告警与 SLO、值班与事故、CI/CD runner 与基础设施身份、网络边界与最小权限。

不管：业务规则、API 契约、错误语义、事务边界、幂等归 `../backend/index.md`；目录、产物位置、配置模板位置归 `../structure/index.md`；测试分层、命名、覆盖率与 flaky 归 `../testing/index.md`；评审流程与分级归 `../review/index.md`；读者文档归 `../docs/index.md`；分支、提交、tag、平台权限、仓库侧供应链与发布记录归 `../git/index.md`；依赖写法与工具链细节归 `../code-style/index.md` 与 `../../domains/code-style/languages/index.md`；代码内超时、重试与熔断预算归 `../backend/distributed-services.md`。

## 取证清单

| 对象 | 查什么 | 怎么查 |
|---|---|---|
| 配置 | 来源、层级、覆盖优先级、缺失行为 | 配置文件、环境变量清单、启动代码 |
| 密钥 | 存放位置、注入方式、轮换责任 | 密钥管理配置、部署清单、权限 |
| 依赖 | 清单、锁文件、私有源、升级策略 | 包清单、锁文件、依赖更新配置 |
| 供应链 | SCA、SBOM、签名、发布证明 | CI 步骤、制品仓库、签名配置 |
| 制品 | 构建产物、不可变性、晋级路径 | 构建日志、registry、部署引用 |
| 环境 | 数量、差异、staging、生产准入 | 部署描述、环境变量差异、发布单 |
| 迁移 | 序列、窗口、回填、回滚 | 迁移目录、发布记录、备份策略 |
| 发布 | 策略、灰度指标、go/no-go、回滚 | 工作流、发布单、监控面板 |
| 运行 | 探针、优雅停机、池与配额 | 部署清单、应用配置、压测记录 |
| 可观测 | 日志采集、保留、告警、SLO | 采集配置、仪表盘、告警规则、值班表 |
| 基础设施安全 | 网络、身份、runner、审计 | 云配置、CI 权限、审计日志 |

## 生成步骤

0. 证据不足时读 [questions.md](questions.md)，按 3 轮推进，每轮 1–3 个。
1. 写画像：部署单元、环境、制品形态、迁移、发布方式、合规、值班能力、存量状态。
2. 按上表选分册；简单项目 2–3 个，多环境或多服务通常 5–7 个。
3. 对选中条目找项目证据；有 E1/E2 才写 `[强制]`；平台能力不可读时标 `[待确认]`，不按本地配置推断平台强制。
4. 压缩成 5–12 条；发布、生产写入、恢复演练只核对定义，不假装执行。
5. 把模块、分册、选中条目、未选理由、决定 ID 写进 `ACCEPTANCE.md` 选型表与索引台账。

## 分册导航

| 分册 | 何时读 |
|---|---|
| [config-and-secrets.md](config-and-secrets.md) | 定配置来源、优先级、启动校验、密钥轮换时 |
| [dependencies-and-supply-chain.md](dependencies-and-supply-chain.md) | 定依赖版本、锁文件、升级、SCA、SBOM、签名时 |
| [environments-and-artifacts.md](environments-and-artifacts.md) | 定环境、制品、仓库、晋级路径时 |
| [migrations.md](migrations.md) | 定迁移窗口、回填、备份、回滚时 |
| [release-and-rollback.md](release-and-rollback.md) | 定发布策略、灰度、go/no-go、回滚时 |
| [health-and-capacity.md](health-and-capacity.md) | 定探针、优雅停机、池、容量、扩缩时 |
| [observability-platform.md](observability-platform.md) | 定采集、保留、告警、SLO、值班时 |
| [infrastructure-security.md](infrastructure-security.md) | 定网络、身份、runner、审计、基础设施合规时 |

## 建 Skill 判定

- 只有一两句「发布前跑迁移」「密钥走环境变量」：写进 AGENTS.md，不建 Skill。
- 多环境、迁移、灰度、SLO、强合规，且误判代价高：建 Skill；把发布检查、回滚演练与告警核对写进完成条件。
- 只有云产品选型、没有实际配置：列为待建立，不生成空壳规则。
- 模块再完整也不构成建 Skill 的理由；先过 `../../necessity-gate.md` 四问。

## 常见误用

| 误用 | 后果 | 改法 |
|---|---|---|
| 把云厂商最佳实践当项目事实 | 规则与部署不符 | 只写可观察配置与证据 |
| 把平台能力当永久事实 | 平台改版即失效 | 标核验日期，生成前复核 |
| 把发布流程写进后端模块 | 与 operations 双重维护 | 流程归运维，后端口径用指针 |
| 在 Skill 里写生产密钥或内网地址 | 泄露风险 | 只写键名、来源与注入方式 |
| 把回滚写成「重新部署旧版」 | 数据不兼容时失败 | 分开验证应用回滚与数据回退 |
| 把经验容量阈值当硬门槛 | 无依据 | 标经验值，按实测调整 |

## 来源与核验

整理自 12-Factor、OWASP ASVS 5.0、OpenTelemetry 语义约定、Google SRE 工作手册、Kubernetes 探针与优雅停机文档、SLSA 与 Sigstore 公开文档、GitHub Actions 安全指南，以及 2026-12-06 版后端开发规范调研稿的配置、发布与质量门禁章节。平台能力、探针语义、签名与制品仓库特性以分册「落地参考」的核验日期为准；生成前复核当前文档。经验阈值标「经验值（非标准）」，社区做法标「惯例」。
