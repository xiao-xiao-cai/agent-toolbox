# Go

读入时机：写或改 Go 服务、库或命令，核对 `go.mod` 与工具链、gofmt 与导入分组、导出标识符的文档注释、接口与函数设计、lint 与测试入口；排查 goroutine 泄漏、context 取消、错误链断裂或路由匹配异常时。

> 来源基线：gofmt、Effective Go、Go Code Review Comments（L2）；Google Go Style（L3）。未直验：Go Doc Comments、staticcheck、golangci-lint 具体版本与规则默认。

## 适用范围

覆盖 `go` 指令与工具链、构建与静态检查、格式与排版、函数与类型设计、注释与文档、导入与文件组织、包与导出边界、命名、零值与序列化、错误包装与判定、goroutine 生命周期与 context、资源释放、依赖与配置、日志、测试与 HTTP 框架陷阱，只写语言与框架写法。

- 模块形态、`cmd/`、`internal/` 与 `pkg/` 争议归 [../../structure/stack-go-rust.md](../../structure/stack-go-rust.md)，本册不复制目录。
- 调用方可见的错误语义、日志字段与追踪归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)；事务、幂等与契约归 [../../backend/index.md](../../backend/index.md)。
- 通用命名、注释与工具基线归 [../index.md](../index.md)；测试分层与门禁归 [../../testing/index.md](../../testing/index.md)。
- 依赖治理、私服、审计与发布归 [../../operations/index.md](../../operations/index.md)；语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 语言版本 | `go` 指令 1.22 及以上（推荐） | 新模块 | `go.mod` 的 `go` 行 | 「模块按 Go 1.22 语义编译」 |
| 工具链 | CI 固定 go 版本，`go` 指令声明最低版本（推荐） | 所有模块 | CI 安装步骤、`GOTOOLCHAIN` 设置 | 「CI 用 1.22.x，不自动升级」 |
| 构建 | 静态二进制加 `-trimpath`（推荐） | 服务与 CLI | 构建脚本、Dockerfile | 「`go build -trimpath` 产出单一二进制」 |
| formatter | gofmt 统一格式（必须），goimports 或 gofumpt（可选） | 所有项目 | 编辑器配置、CI 检查步骤 | 「提交前 gofmt，CI 检查差异」 |
| 静态检查 | 编译器类型检查加 `go vet`（必须），golangci-lint 推荐 | 所有项目 | `.golangci.yml`、CI 步骤 | 「vet 与 golangci-lint 都在 CI 失败」 |
| 竞态检测 | `go test -race` 进 CI（必须） | 有并发代码 | CI 命令 | 「CI 跑 `go test ./... -race`」 |
| CI 入口 | 固定命令串，逐步失败即停（必须） | 有 CI | workflow 步骤与缓存 | 「vet、lint、test 三步都在 CI 跑」 |
| 锁定版本 | `go.sum` 加工具版本固定（必须） | 可复现构建 | `go.sum`、工具安装脚本 | 「工具版本由脚本与 `go.sum` 共同锁定」 |

- `go` 指令声明语言版本，工具链可以更高；`toolchain` 行与 `GOTOOLCHAIN` 自 1.21 提供，用于声明与切换工具链。判断语言语义看 `go` 指令，不看本机 `go version`。
- Go 1.22 起，`for` 循环声明的变量每轮新建，前提是模块 `go` 指令不低于 1.22；给循环外已有变量赋值仍共享同一实例，需单独判断。
- 静态二进制把 Go 运行时一并链接，产物无外部运行时依赖，镜像可用 scratch 或 distroless；`CGO_ENABLED=0` 时 DNS 走纯 Go 解析，行为与 libc 不同，按部署环境验证。
- 删除 `go.sum` 后重算只用于排障，会丢失已记录的校验和（惯例，不作为升级手段）。

## 格式与排版

| 维度 | 规则 | 依据与强度 |
|---|---|---|
| 缩进 | Tab，不用空格；显示宽度交给编辑器 | gofmt（L2，必须） |
| 行宽 | 无官方上限；超过约 100 列时拆表达式或提取变量 | Effective Go 无行宽条款；100 列为经验值（非标准） |
| 花括号 | 左花括号与声明同行；行尾不写分号与多余括号 | 分号自动插入规则、gofmt（必须） |
| 空行 | 顶层声明之间一个空行，函数内按语义分段 | gofmt 保留空行；分段为惯例 |
| 编码与行尾 | UTF-8、无 BOM、LF、末尾一个换行、无尾随空白 | 编辑器与 `.editorconfig` |
| 文件命名 | `snake_case.go`，按职责命名，不用 `utils.go` | 社区惯例 |
| 测试位置 | 与被测包同目录，后缀 `_test.go` | `go test` 约定（必须） |
| 工具 | `gofmt` 必须；`goimports`、`gofumpt` 可选；`go vet` 必须 | gofmt 与 vet 属工具链；staticcheck 未直验 |

- 格式没有第二套标准：`gofmt` 输出即规范，评审不讨论空格与括号位置；`gofmt -l .` 有输出即视为未格式化。
- 长行优先改结构而不是机械折行（经验值，非标准）；结构体标签由 gofmt 对齐，不手敲空格。
- Google Go Style Guide 属 L3，只在不与 gofmt 和项目配置冲突时参考。
- 通用格式基线与跨语言取舍归 [formatting-and-layout.md](../formatting-and-layout.md)。

## 项目与模块

- 目录即包，`go.mod` 即模块，import path 等于模块路径加包内子目录；一个目录只能一个包，包名与目录名不一致时以导入路径为准。
- 模块布局与包边界归 [../../structure/stack-go-rust.md](../../structure/stack-go-rust.md)，本册只写导出与不导出的语言语义。
- 接口定义在使用方，实现方不导出接口；接口保持小（1 至 3 个方法），大接口拆小，避免为测试造大接口。
- 多模块仓库用 `go.work` 本地协调（1.18 及以上），是否入库按团队决定；CI 用 `GOWORK=off` 复核单模块构建（推荐）。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 包 | 全小写、短、单词，不用下划线 | `billing`、`order` |
| 类型 | `MixedCaps`，导出首字母大写 | `OrderService`、`httpClient` |
| 函数与方法 | `MixedCaps`，首字母决定可见性 | `PlaceOrder`、`placeOrder` |
| 常量 | `MixedCaps`，不用全大写 | `maxPageSize`、`DefaultTimeout` |
| 缩写 | 全大写或全小写，保持一致 | `URL`、`ID`、`HTTPServer`、`userID` |
| 接收者 | 1 至 2 个字母，全文件一致 | `func (s *Server)` |
| 错误变量 | `Err` 前缀，导出并注释 | `ErrOrderNotFound` |
| 测试 | `Test<行为>` 与 `Benchmark<行为>` | `TestPlaceOrder` |

- 不使用 `Get` 前缀，`Order(id)` 优于 `GetOrder`；包名避免 `util`、`common`、`api`、`types`，也避免与导入的标识符重名。
- 导出标识符的注释以名称开头，说明契约、副作用与错误条件；注释不复述签名。
- 可见性只有导出与不导出两级，没有包内 protected，导出面即公共 API。

## 函数与类型设计

| 决策点 | 硬规则 | 依据 |
|---|---|---|
| 接口归属 | 接口由使用方定义，实现放调用侧；接口保持小，通常 1 至 3 个方法（经验值，非标准） | Code Review Comments（L2） |
| 参数与返回 | 接受接口、返回具体类型；`context.Context` 为首参并命名 `ctx`；`error` 放最后 | Effective Go、Code Review Comments |
| 可选参数 | 用函数选项或配置结构体，不用长参数列表与布尔开关 | 社区惯例 |
| 接收者 | 同一类型统一值或指针；含 `sync.Mutex` 或需改状态用指针 | 社区惯例 |
| 零值 | 设计成零值可用；构造函数只做必要校验与注入 | Effective Go |
| 依赖 | 构造函数显式注入，不用全局变量与 `init()` 装配 | 工程约定 |
| 失败 | 库代码不 `panic`，可恢复失败返回 `error` | Code Review Comments |

- 不返回指向接口的指针，不为单一实现预造接口；接口变大或由实现方定义时，先检查包边界。
- 不可变优先：字段不导出，通过构造函数与只读方法暴露；Go 没有对象级 `const`，用不导出字段加边界复制表达不可变，导出可变全局是并发与测试问题的来源。
- 参数与返回值按所有权约定：保留 slice 或 map 时复制，借用的入参不改写；布尔参数改用选项或具名类型，调用点可读。
- 可选与缺失用指针或 `sql.Null*` 表达，不用哨兵零值兼作「未设置」；接口持有 typed nil 时在边界判动态类型，类型细节见下节。
- 函数长度与参数个数无官方上限；超过约 40 至 60 行或 4 至 5 个参数时拆分（经验值，非标准），通用判断归 [types-and-design.md](../types-and-design.md)。

## 类型、空值与序列化

- 设计使零值可用：`nil` slice 可 `append`，`nil` map 可读不可写；`sync.Mutex` 的零值可用，但含锁结构体不可拷贝，方法用指针接收者。
- 可选字段用指针或 `sql.Null*`；接口持有 typed nil 时整体不等于 nil，判断前先看动态类型，返回接口时避免返回 nil 具体指针。
- 泛型（1.18 及以上）用约束表达能力，不为单一类型抽象；类型参数命名短，导出 API 慎用复杂约束。
- 序列化用 `encoding/json` 结构体标签，字段名与契约一致；`omitempty` 会省略零值（0、false、空串、nil），需要区分「未提供」与「零值」时用指针。
- 时间用 `time.Time` 并输出 RFC 3339；大整数用 `json.Number` 或字符串，避免 `float64` 精度丢失；金额用最小货币单位整数或十进制库。
- 入站解码用 `Decoder.DisallowUnknownFields` 拒未知字段（推荐），`json.Unmarshal` 不报多余字段；不把 `map[string]any` 当 DTO，内部结构不导出即不参与序列化。

## 注释与文档

- 文档注释紧邻声明上方，中间不留空行；以被描述标识符的名称开头，写成完整句子，句子以句号结尾。包注释写在 `package` 子句上方，以 `// Package <名称> ...` 开头。
- 每个导出标识符都要有文档注释，说明契约、副作用与错误条件；`go doc` 与 pkg.go.dev 直接渲染这些注释，缺失即公开 API 没有文档。
- 废弃项用 `// Deprecated: 替代方案与迁移路径` 标注，替代路径写清楚；待办标记注明负责人与原因，不留无归属条目。
- 注释解释为什么，不复述签名或逐行翻译代码；注释掉的代码直接删除，历史交给版本控制；改实现时同步改注释。
- 注释内的代码片段用 Tab 缩进，gofmt 会格式化文档注释中的代码。
- 通用注释类型、废弃与待办规则归 [comments-and-markers.md](../comments-and-markers.md)；Go Doc Comments 的细节未直验，引用前按官方页面复核。

## 导入与文件组织

| 维度 | 规则 | 依据 |
|---|---|---|
| 导入分组 | 标准库一组，第三方与本模块一组，组间空行 | goimports 或手工分组（惯例） |
| 路径 | 一律用 module path，禁止相对导入 | 语言机制 |
| 点导入 | 禁止 `import . "pkg"`，测试包例外需说明 | 社区共识 |
| 别名 | 仅在包名冲突或可读性需要时起别名，别名要有意义 | Code Review Comments |
| 循环依赖 | 编译器拒绝；出现即包边界划错，拆包或下沉类型 | 语言机制 |
| 包边界 | 内部实现放 `internal/`，由编译器限制外部导入 | 语言机制 |
| 生成代码 | `*.pb.go`、`*_gen.go` 标注 `// Code generated ... DO NOT EDIT.` | Go 工具链约定 |

- 目录即包，一个目录一个包；不要求一文件一类型，按包聚合，文件名表达职责，`order_service.go` 优于 `utils.go`。
- Go 没有 `import *` 形式的通配符导入；点导入是唯一把包内符号注入当前包的方式，按表中规则限制。
- `internal/` 是编译器强制的可见性边界，不是命名习惯；模块入口与 `cmd/` 布局归 [stack-go-rust.md](../../structure/stack-go-rust.md)。
- 生成代码不手改，评审与 lint 按配置跳过；`_` 空导入只用于副作用注册并写理由。
- 通用导入分组、文件组织与生成代码规则归 [modules-and-files.md](../modules-and-files.md)。

## 错误与异常

- `error` 是最后一个返回值，判定用 `errors.Is` 与 `errors.As`，不比较字符串，不靠类型断言猜。
- 包装用 `fmt.Errorf("...: %w", err)` 保留链；需要隐藏实现细节时用 `%v` 并在注释说明；错误字符串小写、无结尾标点，因为它会被拼进上层上下文。
- 哨兵错误 `var ErrX = errors.New("...")` 导出并注释；需要携带字段时定义类型并实现 `Error()` 与 `Unwrap()`。
- 禁止 `_ = err`、以 `-1` 或空串表示失败、用 `panic` 处理可恢复错误；`panic` 只用于初始化失败与不可恢复的编程错误。
- 边界翻译一次：`AppError{Code, Status, Retryable, Err}` 实现 `Unwrap`，驱动栈、SQL 与内部地址不透传；四个边界、状态码映射与记录点归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md) 与 [../../backend/api-response-and-errors.md](../../backend/api-response-and-errors.md)。
- 多错误合并用 `errors.Join`（1.20 及以上），多个 `%w` 也可；`errors.Is` 与 `errors.As` 会遍历整条链。

## 并发、异步与资源

- 每个 goroutine 有明确退出路径，阻塞在 channel 上不会被回收；启动方负责等待，用 `errgroup.Wait` 或 `WaitGroup`。
- `context.Context` 作首参，不存 struct 字段，不传业务数据；所有出站调用带 ctx，`WithTimeout` 在调用方设置，`cancel` 必须调用（`defer cancel()`）。
- 取消传播：handler 用 `r.Context()`，不用 `context.Background()`；客户端断开时 ctx 取消，下游调用随之终止；后台任务用独立 ctx 并显式管理生命周期。
- 有界并发：`errgroup.SetLimit(n)` 或信号量，禁止循环里无限制起 goroutine；并发度按下游容量设（经验值，非标准）。
- channel 由发送方关闭，接收方关闭会 panic；用 `select` 加 `ctx.Done()` 防泄漏；不拷贝含 `sync.Mutex` 的结构体。
- 资源：`defer resp.Body.Close()`、`rows.Close()`、`file.Close()`；循环内 `defer` 到函数返回才执行，改用具名函数或显式关闭。
- `http.Server` 设四类超时并优雅关闭：`ReadHeaderTimeout`、`ReadTimeout`、`WriteTimeout`、`IdleTimeout`，收到终止信号后 `Shutdown(ctx)`，再关闭连接池与队列。

## 依赖与配置

- 清单与锁文件为 `go.mod` 与 `go.sum`，版本选择由 MVS 完成。
- MVS 选最低满足版本，升级用 `go get`；`replace` 只改本模块的解析结果，不改依赖声明的版本。
- 私服用 `GOPROXY`、`GOPRIVATE`、`GONOPROXY`、`GONOSUMDB` 控制。
- 版本策略、锁定、私服、审计与升级节奏归 [../../operations/dependencies-and-supply-chain.md](../../operations/dependencies-and-supply-chain.md)。
- 配置从环境变量解析到结构体，启动时校验并 fail-fast；不在 `init()` 读配置或连库，依赖由 `main` 显式装配。
- 密钥只从环境变量或密钥管理注入，不写入仓库、镜像与命令行参数；配置结构体按依赖传递，不用全局变量。
- 环境差异用环境变量或分层配置文件表达，默认值集中在解析处；测试用显式构造，不读真实环境。

## 日志

- `log/slog`（1.21 及以上）或 zap，结构化键值；错误用 `slog.Any("err", err)` 或键值对，不拼字符串。
- 请求级 logger 从 ctx 取，不用全局变量；字段口径、级别与记录点归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)。
- 不用 `fmt.Println` 与 `log.Printf` 输出业务日志；库代码接受 `*slog.Logger` 或从 ctx 取，不预设 handler。
- 启动与关闭各记一条，含版本、监听地址与关闭原因。

## 测试

- `testing` 加表驱动与 `t.Run`，失败信息含输入、实际、期望；用例名描述场景，不用序号。
- `t.Parallel` 用于独立用例，共享状态需隔离；`t.Cleanup` 释放资源，避免 `defer` 在子测试里的执行时机错位。
- HTTP 用 `httptest.NewServer` 或 `httptest.NewRecorder`；数据库用 testcontainers-go 或临时 schema；对外调用用接口替身。
- 命令：`go test ./... -race -covermode=atomic`；基准用 `-bench`，模糊测试用 `-fuzz`（1.18 及以上）。
- 时间与随机数注入接口（clock、`rand.Source`），不 sleep 等异步结果，用 channel 或带超时的轮询。
- 测试文件与被测包同目录，后缀 `_test.go`；只验证公开面时用 `_test` 外部测试包。
- 覆盖率口径、测试分层与 CI 门禁归 [../../testing/index.md](../../testing/index.md)。

## 框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| Gin handler 用 `context.Background()` | 丢失请求取消与超时 | 用 `c.Request.Context()` |
| `net/http` 未设超时 | 慢连接耗尽文件描述符 | 四类超时齐全，加 `Shutdown` |
| `ShouldBindJSON` 忽略返回错误 | 绑定失败后继续用零值 | 检查 err 并返回 400 |
| 中间件在 `c.Next()` 之后写响应 | header 已发送，写入无效 | `Next` 前设置 header，之后只记录 |
| panic 未 recover | 连接中断，无线索 | `gin.Recovery()` 或自写 recover 中间件记堆栈 |
| 错误未包装或直接回显 `err.Error()` | 判定链断裂，状态码与文案泄漏内部细节 | 用 `%w` 包装，边界按类型映射状态码 |
| 后台 goroutine 复用请求 ctx | handler 返回后 ctx 取消，任务中断 | 独立 ctx 与显式生命周期 |
| Go 1.22 路由模式与旧式注册混用 | 匹配优先级与预期不符 | 统一注册风格，测试覆盖路径 |

## 项目化示例

场景（示意）：`internal/order/handler.go` 的 `Handler.PlaceOrder` 在循环里直接 `go notify(...)` 且不传 ctx，服务层用 `%v` 包装冲突错误。

修正形状：
- 循环内的通知发送改由 `errgroup.Group` 启动并绑定 `r.Context()`，`SetLimit(2)` 限并发，`Wait` 返回首个错误。
- 服务层改用 `fmt.Errorf("place order: %w", err)`，保留 `errors.Is(err, ErrOrderConflict)` 的判定链。
- `handler_test.go` 用 `httptest.NewRecorder` 断言 409 与错误码，取消请求后通知调用不发生。

可观察结果（示意）：客户端断开后后台写入停止，`go test -race` 未报数据竞争；冲突经 `errors.Is` 识别，状态码不退化为 500。错误语义见 [../../backend/index.md](../../backend/index.md)，测试见 [../../testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `_ = err` | 静默失败 | 处理或返回 |
| `%v` 包装错误 | 丢失 `errors.Is` 链 | 改用 `%w` |
| 字符串比较错误 | 重构即失效 | 哨兵错误加 `errors.Is` |
| `panic` 处理业务错误 | 进程崩溃 | 返回 error |
| goroutine 无退出路径 | 泄漏、内存上涨 | ctx 取消加 errgroup |
| 无限制起 goroutine | 打爆下游 | `SetLimit` 或信号量 |
| `http.Server` 无超时 | 慢连接耗尽 | 四类超时加优雅关闭 |
| `init()` 做重活 | 隐式依赖、难测 | 显式装配 |
| 空格缩进或 `{` 换行 | gofmt 全文件重排，评审噪声大 | 交给 gofmt，Tab 缩进、左花括号同行 |
| 相对导入或点导入 | 构建失败或命名空间被污染 | 用 module path 与显式限定名 |

## 核对清单

- [ ] `go` 指令与 CI 工具链一致，未依赖本机版本
- [ ] 一个目录一个包，包名与导入路径一致，可见性只有导出与不导出两级
- [ ] 接口定义在使用方，包名短且无 `util`
- [ ] 错误用 `%w` 包装，判定用 `errors.Is` 与 `errors.As`
- [ ] 无 `_ = err`，错误字符串小写无标点
- [ ] context 首参、不入 struct、不传业务数据、`cancel` 必调
- [ ] 每个 goroutine 有退出路径，并发有上限，CI 跑 `-race`
- [ ] `http.Server` 四类超时齐全，优雅关闭与 recover 中间件
- [ ] 结构化日志，无 `fmt.Println`；`go.mod` 与 `go.sum` 一致
- [ ] `gofmt` 无差异，Tab 缩进，`{` 不换行，未手工对齐
- [ ] 导入分标准库与其他两组，无相对导入、点导入（例外已说明）与未使用导入
- [ ] 导出标识符有以名称开头的文档注释，废弃项给出替代路径

## 边界与指针

- 模块形态、命令入口、`internal` 语义与 `pkg/` 争议归 [../../structure/stack-go-rust.md](../../structure/stack-go-rust.md)；本册只写包可见性与语言写法。
- 错误语义、日志字段、追踪与指标归 [../../backend/errors-and-observability.md](../../backend/errors-and-observability.md)；事务、幂等与 API 契约归 [../../backend/index.md](../../backend/index.md)。
- 测试分层、覆盖率与 flaky 归 [../../testing/index.md](../../testing/index.md)；依赖治理、私服、审计与发布归 [../../operations/index.md](../../operations/index.md)。
- 通用格式与排版基线归 [formatting-and-layout.md](../formatting-and-layout.md)；命名与可见性总则归 [naming-and-visibility.md](../naming-and-visibility.md)；模块入口见 [code-style/index.md](../index.md)。
- 类型、不可变与空值的通用判断归 [types-and-design.md](../types-and-design.md)；注释、废弃与待办标记归 [comments-and-markers.md](../comments-and-markers.md)。
- 导入分组、文件组织与生成代码归 [modules-and-files.md](../modules-and-files.md)；语言对照与选读顺序见 [index.md](index.md)。

## 落地参考（核验日期 2026-12-06）

- Go Modules Reference：`go` 指令、`toolchain`、最小版本选择与 `GOPRIVATE` 系列变量。https://go.dev/ref/mod
- Go 1.22 版本说明：循环变量逐轮新建、ServeMux 方法与通配符模式。https://go.dev/doc/go1.22
- Go 1.20 与 1.21 版本说明：`errors.Join`、多个 `%w`、`log/slog` 与 `GOTOOLCHAIN`。https://go.dev/doc/go1.20 · https://go.dev/doc/go1.21
- Effective Go：命名、接口、并发与错误处理惯用法。https://go.dev/doc/effective_go
- Go Code Review Comments：错误字符串、context、接收者与接口大小。https://go.dev/wiki/CodeReviewComments
- `net/http` 的 `Server` 字段与 `Shutdown` 语义。https://pkg.go.dev/net/http#Server
- 版本变化：循环变量语义自 1.22 生效，取决于模块 `go` 指令；工具链切换规则以 CI 实际版本复核。
- 未直验与基线说明：Go Doc Comments、staticcheck 未直验；参考稿以 Go 1.21 为下限，本册保留 `go` 指令 1.22 的既有基线；参考稿把 goimports 分组与 `snake_case.go` 记为必须，本册保留 gofmt 必须、goimports 可选的既有配置，文件名按社区惯例处理。
