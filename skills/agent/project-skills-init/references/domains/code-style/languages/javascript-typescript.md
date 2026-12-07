# JavaScript 与 TypeScript

读入时机：核对 Node 运行时与包管理器、`tsconfig` 严格度、模块导出、边界校验、异步取消或测试入口时；确定缩进、行宽与 formatter 配置，整理导入分组与文件边界，补公共导出的 JSDoc 或 TSDoc，评审函数签名与类型设计，或排查错误契约与框架错误处理时。

> 来源基线：无官方风格标准；Google JS/TS Style（L3，厂商规范）；ESLint、Prettier（L4，工具默认）。未直验：ESLint/Prettier 具体版本与规则默认。

## 适用范围

覆盖 TypeScript 编译目标与严格选项、Node 运行时、formatter/linter/typecheck、格式与排版、包与模块可见性、命名、函数与类型设计、注释与文档、导入与文件组织、空值与边界序列化、`Error` 与 `cause`、事件循环与 `worker_threads`、依赖清单与版本语法、结构化日志、Vitest/Jest、Express/Fastify/Nest 常见陷阱。前端框架目录树归 [stack-js-ts.md](../../structure/stack-js-ts.md)；多包 workspace 归 [monorepo.md](../../structure/monorepo.md)；契约字段、错误码与事务归 [backend/index.md](../../backend/index.md)；测试分层归 [testing/index.md](../../testing/index.md)；依赖治理与密钥归 [operations/index.md](../../operations/index.md)；跨语言命名总则归 [code-style/index.md](../index.md)。语言索引见 [index.md](index.md)。

## 规范

### 1. 版本与工具链

基线取 Node 22 或 24 的 LTS 线，TypeScript 5.x 开 `strict`，包管理器统一 pnpm。三处版本必须一致：`package.json` 的 `engines`、版本管理文件（`.nvmrc` 或 `.node-version`）、CI 镜像；只改一处会让本地与流水线行为分叉。TypeScript 版本写入 `devDependencies`，CI 调用仓库内 `tsc`，不依赖全局安装。

| 项 | 基线 | 落点 |
|---|---|---|
| Node | 22 或 24 LTS（核验日期 2026-12-06） | `engines.node`、`.nvmrc`、CI 镜像 |
| TypeScript | 5.x，`strict` | `tsconfig.json`、`devDependencies` |
| 包管理器 | pnpm 10 或仓库锁定版本 | `packageManager`、`pnpm-lock.yaml` |
| 格式化 | Prettier | `prettier.config.*`、`format:check` |
| 静态检查 | ESLint flat config 加 typescript-eslint 类型感知规则 | `eslint.config.*`、`lint` 脚本 |
| 类型检查 | `tsc --noEmit`，与构建分离 | `typecheck` 脚本 |
| 测试 | Vitest 优先，Jest 兼容存量 | `vitest.config.*`、`test` 脚本 |

CI 入口按「安装 → 格式 → lint → 类型检查 → 测试 → 构建」排序，任一步失败即阻断。格式化与 lint 已能判定的规则不在评审里逐条重复，只在配置入口说明例外。

### 2. 格式与排版

JavaScript 与 TypeScript 没有官方风格标准：ECMA-262 只定义语法与语义，Google JS/TS Style 属 L3，真正被执行的是 ESLint 与 Prettier 的配置（L4 事实标准）。格式能由工具判定的，不在评审里逐条重复。

- 缩进 2 空格，禁 Tab（Google L3）；行宽 Google 取 80，项目取 100 时把 Prettier 的 `printWidth` 与 ESLint 的 `max-len` 同步到同一个值。
- 分号与引号由配置决定：Google L3 要求语句结尾加分号，Google TS 还要求单引号，Prettier 默认 `semi: true`、`singleQuote: false`；项目在 `.prettierrc` 选一种并全库一致，不混用，也不依赖 ASI。
- 大括号用 K&R：`{` 不换行，`} else` 与 `} catch` 同行；单行只写一条语句，每行只声明一个变量，禁止 `var`。
- 空行只分隔逻辑块与导入分组；导入组之间的空行由 `import/order` 的 `newlines-between` 决定，不手写多行空白。
- Prettier 是唯一格式化器，ESLint 用 flat config 管语义与质量规则，与格式冲突的规则用 eslint-config-prettier 关闭；CI 依次跑 `prettier --check`、`eslint . --max-warnings=0`、`tsc --noEmit` 与 `vitest run`。
- 文件名用 kebab-case（惯例），全库统一一种；测试文件与被测文件同名加 `.test.ts`，放同目录或 `__tests__/`。
- 文件编码 UTF-8、无 BOM、行尾 LF、末尾留一个换行，不留尾随空白。
- 缩进与换行的通用取舍、工具冲突的处理顺序归 [formatting-and-layout.md](../formatting-and-layout.md)。

### 3. 项目与模块

- `package.json` 的 `exports` 是包的公开面，子路径导出即公开子模块；`types` 条件放在 `import`/`require` 之前，`files` 只列产物与必要元数据。
- 应用统一 ESM：`"type": "module"`，`module` 与 `moduleResolution` 取 `nodenext`；存量 CJS 包单独隔离，不在同一包内混用两套模块系统。
- `import type` 显式标注仅用于类型的导入，`verbatimModuleSyntax` 会拒绝未标 `type` 却只作类型使用的导入，避免编译产物保留空模块。
- 内部实现不放进 `src/index.ts` 的 barrel；库的公共入口只导出稳定 API，内部路径靠 `exports` 封死，不靠命名约定。
- workspace 用 `pnpm-workspace.yaml` 声明，跨包依赖写 `workspace:*`，发布时由 pnpm 替换为版本号；前端目录树归 [stack-js-ts.md](../../structure/stack-js-ts.md)，本册不重复。

### 4. 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 类型、接口、类、枚举 | PascalCase | `OrderService`、`PaymentStatus` |
| 变量、函数、方法 | camelCase | `placeOrder`、`orderId` |
| 常量 | UPPER_SNAKE_CASE | `MAX_PAGE_SIZE` |
| 文件名 | kebab-case | `order-service.ts` |
| 布尔 | `is`/`has`/`can`/`should` 前缀 | `isActive`、`canRefund` |
| 缩写与 ID | 按单词处理，仅首字母大写 | `loadHttpUrl`、`customerId` |
| 测试 | 与被测文件同名加 `.test.ts` | `order-service.test.ts` |

文件名 kebab-case 属社区惯例；目录组织归 [stack-js-ts.md](../../structure/stack-js-ts.md)，本册只写文件、导出与类型命名。不加 C# 风格的 `I` 前缀，`utils.ts` 不承接无归属函数，按领域拆文件。导出名即调用方契约，改名前先查消费者与声明文件。类型可见性只在编译期生效，`private` 不构成运行时保护；需要运行时不透明时用 `#` 私有字段。

公共 API 只从入口导出，内部符号不写 `export`；库用 `declaration` 生成声明文件，`stripInternal` 可移除 `@internal` 标记，但标记不是访问控制。默认导出不利重构与按名检索，推荐具名导出；确有框架要求时在入口集中转出。

### 5. 函数与类型设计

- 导出函数标注返回类型，不依赖推断（Google L3）；禁止裸 `any`，未知输入用 `unknown` 收窄；禁止 `@ts-ignore`，确需压制用 `@ts-expect-error` 并写明原因。
- 参数超过 4 个改用选项对象（经验值，非标准）；布尔参数堆积时改枚举或选项对象，调用点不出现 `create(true, false, true)`。
- 对象形状优先 `interface`（Google L3 建议），状态用联合类型与字面量类型表达，收窄用类型守卫或 schema 解析，不用 `as` 跳过校验。
- 优先不可变：成员用 `readonly`，集合用 `ReadonlyArray` 或 `Readonly<T>`，不就地修改入参，深拷贝用 `structuredClone` 而不是展开运算符。
- 空值用可选属性与联合类型表达，`strictNullChecks` 下显式处理缺失分支，不用非空断言 `!` 跳过；边界处字段缺失与 `null` 的语义见下一章。
- 私有成员只用一种机制：`#field` 是运行时私有，TS `private` 只在编译期生效，同一类型里两者不混用；需要运行时不透明时用 `#`，需要测试与序列化可达时用 `private`。
- 类优先组合而非继承，不修改内置原型，不用 `new` 调用包装类型（`new String()`、`new Number()`）。
- 类型与设计的通用判断归 [types-and-design.md](../types-and-design.md)，本册只写语言写法。

### 6. 类型、空值与序列化

`strict` 是起点，另开 `noUncheckedIndexedAccess`、`exactOptionalPropertyTypes`、`noImplicitOverride`、`noFallthroughCasesInSwitch`。`noUncheckedIndexedAccess` 让 `arr[0]` 与 `record[key]` 的结果带上 `undefined`，越界分支必须显式处理；`exactOptionalPropertyTypes` 区分「属性缺失」与「属性值为 `undefined`」，与 JSON 契约的必填/可选语义对齐。

- 外部输入一律先收窄再使用：`unknown` 加类型守卫或 schema 解析，禁止 `any`；`as` 只用于已由其他证据证明的类型，不代替校验。
- HTTP 的 body/query/header、环境变量、队列消息、文件与第三方响应都在边界解析；schema 是类型唯一来源，类型由 `z.infer` 一类工具推导，避免「类型一套、校验一套」。
- schema 默认拒绝未知字段（如 zod 的 `.strict()`），防止批量赋值；环境变量同样用 schema 校验，缺失或类型不符在启动阶段失败。
- 空值约定在边界固定：可选字段缺失与显式 `null` 是两种语义，不互换；函数返回 `undefined` 表示无结果时，调用方必须处理该分支，不用 `!` 把空结果推进属性读取。
- JSON 没有 `Date`、`bigint` 与 `undefined`：`JSON.stringify` 会丢弃值为 `undefined` 的键并对 `bigint` 抛错，`Date` 变成字符串且无法自动还原；类实例还会丢失原型与访问器。跨边界用 DTO 显式映射，不要把 ORM 实体或领域对象直接序列化，时间统一 ISO 8601 带偏移，金额按契约用字符串或最小货币单位。
- 契约字段命名由 [principles-and-layers.md](../../backend/principles-and-layers.md) 的契约字段一节决定，本册只保证序列化不改变已定形状。

### 7. 注释与文档

- 导出的函数、类与类型写 `/** */` 形式的 JSDoc 或 TSDoc（Google L3），至少包含摘要、`@param`、`@returns` 与 `@throws`，泛型参数用 `@typeParam`。
- 公共 API 的入口由 `exports` 与入口文件决定，公共导出必须有注释与最小示例（推荐），示例最好纳入测试或文档构建。
- 废弃项用 `@deprecated` 写明替代方案与计划移除版本；内部符号可用 `@internal` 配合 `stripInternal` 从声明文件移除，但标记不是访问控制。
- 注释解释为什么，类型信息写在类型系统里；`/** @type {string} */` 只在 JS 文件里作为补充，不在 TS 里重复标注。
- `@ts-expect-error` 必须在同一行或紧邻处写清原因，`@ts-ignore` 不用于新代码。
- 待办标记带负责人或追踪号，并写清暂缓原因（惯例）；无主标记按技术债清理，不用注释掉的代码代替删除。
- 注释与标记的通用规则归 [comments-and-markers.md](../comments-and-markers.md)。

### 8. 导入与文件组织

- 导入顺序为 Node 内置 → 第三方 → 项目别名 → 相对路径，组间空一行，组内按字母序，由 `import/order` 固定；ESM 项目导入本地文件带扩展名。
- 禁止 `import * as ns` 聚合业务模块，只允许用它聚合第三方命名空间库；`import type` 显式标注仅用于类型的导入。
- 循环依赖在运行期触发 TDZ 报错，靠依赖注入、事件或下沉共享类型解耦，不用「先导入再赋值」的写法掩盖。
- 一个文件一个主要导出（惯例），类型与常量可同文件，文件名与主要导出语义一致；禁止默认导出属 Google L3 建议，新增导出优先具名，框架要求时在入口集中转出。
- 生成代码放独立目录并加 `@generated` 文件头，排除评审与格式检查，只经生成器更新。
- 测试文件与被测文件同目录或放 `__tests__/`，命名为 `*.test.ts`。
- 导入与文件布局的通用规则归 [modules-and-files.md](../modules-and-files.md)。

### 9. 错误与异常

业务失败与编程缺陷都抛 `Error` 实例或其子类，禁止抛字符串、普通对象或 `null`。自定义错误至少携带稳定的 `code`、调用方可见的 `status` 与可选的 `retryable`；包装时用 `cause` 保留原始错误，日志记录 `err` 而不是只记 `message`。`Error.captureStackTrace` 只在 V8 环境按需使用，不作为可移植契约。

```ts
class ServiceError extends Error {
  readonly code: string;
  readonly status: number;

  constructor(code: string, status: number, message: string, cause?: unknown) {
    super(message, { cause });
    this.name = "ServiceError";
    this.code = code;
    this.status = status;
  }
}
```

- `async` 函数的 Promise 必须 `await` 或显式 `.catch()`；浮空的 rejection 至少由 `process.on("unhandledRejection")` 记录，`uncaughtException` 只作最后兜底并退出，不带着未知状态继续服务。
- 禁止空 `catch`、捕获后返回 `null` 或默认值；捕获点必须处理、包装或重抛，重抛保留原因链。
- 框架边界统一收口：Express 错误中间件必须保留四个参数并放在路由之后；Fastify 用 `setErrorHandler`；Nest 用 `ExceptionFilter` 或全局过滤器。Express 4 不自动接住 async 处理器的 rejection，Express 5 会转交错误中间件，升级时逐路由核对。
- 取消与超时是正常终止，不按业务失败记录；`AbortError` 与业务错误分开映射。
- 对外状态码、错误结构与错误码表归 [errors-and-observability.md](../../backend/errors-and-observability.md)，本册只写异常类型与原因链。

### 10. 并发、异步与资源

Node 在单线程事件循环上执行 JavaScript，同步阻塞会停住同一进程内的所有请求。请求路径禁用 `fs.*Sync`、`crypto.pbkdf2Sync`、同步压缩与大对象 `JSON.parse`；CPU 密集任务交给 `worker_threads` 或独立服务，不靠加大内存绕过。

| 陷阱 | 后果 | 修正 |
|---|---|---|
| 请求路径里的同步 IO 或 CPU 循环 | 全进程排队，延迟整体抬升 | 异步 API、`worker_threads`、独立队列 |
| `Promise.all` 无上限 | 下游被打爆，内存上涨 | `p-limit` 或分批，上限按下游容量定，经验值（非标准） |
| 出站请求没有超时 | 连接被悬挂请求占满 | `AbortSignal.timeout()` 或 `AbortController` |
| `Promise.all` 的一个任务拒绝 | 其余任务不会自动取消 | 共享 `AbortController`，在 `finally` 中清理 |
| 模块级可变状态存请求上下文 | 并发请求互相污染 | `AsyncLocalStorage` 或显式传参 |

- 每个出站调用都带超时与取消信号；超时值来自下游预算，不写死在调用点。
- 批量并发有上限；`Promise.allSettled` 只用于需要逐项结果的场景，不代替取消。
- 资源释放放在 `finally`：清定时器、移除监听、释放 `AbortController`、关闭游标与流；`FinalizationRegistry` 不用于确定性清理。
- 进程收到 `SIGTERM` 后停止接收新连接，等待在途请求，再关闭数据库、队列与缓存客户端；优雅关闭的探针与超时归 [operations/index.md](../../operations/index.md) 与 [backend/index.md](../../backend/index.md)。

### 11. 依赖与配置

`package.json` 声明直接依赖与脚本，`pnpm-lock.yaml` 记录解析结果；版本写法用精确版本或 `^` 兼容范围。依赖治理、私有源、审计与升级节奏归 [dependencies-and-supply-chain.md](../../operations/dependencies-and-supply-chain.md)，本册只写清单字段与版本语法。

前端构建只暴露 `VITE_`、`NEXT_PUBLIC_` 一类公开前缀变量，服务端密钥不得进入客户端 bundle；配置来源与启动校验归 [operations/index.md](../../operations/index.md)。

### 12. 日志

- 用 pino、winston 等输出 JSON 结构化日志；每个请求建 child logger，异步链路用 `AsyncLocalStorage` 传递追踪上下文，不靠模块级变量。
- 禁止 `console.log` 写业务日志，脚本与 CLI 例外。
- 字段、级别、采样、内容红线与单一记录点归 [errors-and-observability.md](../../backend/errors-and-observability.md)，日志采集与保留归 [operations/index.md](../../operations/index.md)。

### 13. 测试

| 项 | 规则 |
|---|---|
| 框架 | Vitest 优先；Jest 只用于存量或已有生态绑定 |
| HTTP | `supertest` 直接调应用实例，不占真实端口 |
| 隔离 | 单测不连网；`vi.mock` 只替身边界（HTTP、数据库、时钟） |
| 集成 | Testcontainers 起 Postgres、Redis 等真实依赖 |
| 时间 | `vi.useFakeTimers()` 或注入时钟，避免真实等待 |

测试命令写入 `package.json` 脚本，CI 用非交互模式（如 `vitest run`）；本地监听模式不进入流水线。测试分层、契约测试、fixture 与 flaky 治理归 [testing/index.md](../../testing/index.md)；后端必须验证的行为归 [backend-verification.md](../../backend/backend-verification.md)。

### 14. 框架陷阱

| 框架 | 陷阱 | 修正 |
|---|---|---|
| Express | 错误中间件写成三个参数，框架不识别 | 保留 `(err, req, res, next)` 四参并放在最后 |
| Express 4 | async 处理器抛错不会自动进入错误中间件 | 包一层 `catch(next)` 或升级 Express 5 并核对行为 |
| Fastify | 响应用 schema 序列化，未声明字段被丢弃 | 序列化 schema 与响应 DTO 同步维护 |
| Nest | `ValidationPipe` 默认放过未声明字段 | 开 `whitelist` 与 `forbidNonWhitelisted`，配合 DTO |
| Nest | 单例中直接注入 REQUEST，作用域冒泡 | 把请求数据作为参数传入，或接受请求作用域并核对性能 |
| ESM | `__dirname`、`require` 在 ESM 中不存在 | 用 `import.meta.url` 与 `createRequire` |
| 双栈 | CJS 与 ESM 混用触发 `ERR_REQUIRE_ESM` | 统一模块系统，或在边界做互操作封装 |

## 项目化示例

场景（示意）：`order-service.ts` 的 `placeOrder` 连续 `await` 三个下游调用，未设超时；路由在 `catch` 后返回 `null`。

修正形状：
- 三个调用共享 `AbortSignal.timeout()` 预算，批量请求经 `p-limit` 限流，取消信号在 `finally` 清理。
- 业务失败抛 `ServiceError` 并保留 `cause`，由 Express 错误中间件按 `code` 映射响应，路由不再捕获后返回空值。
- `vitest run` 在 CI 非交互执行，`supertest` 直接调应用实例，断言取消后没有残留写入。

可观察结果（示意）：出站调用在预算内结束，悬挂连接不再堆积；失败响应带稳定错误码，原始错误留在原因链。错误语义见 [errors-and-observability.md](../../backend/errors-and-observability.md)，测试分层见 [testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 用 TS 类型当运行时校验 | 非法数据穿过边界进入业务 | 边界用 schema 解析，类型由 schema 推导 |
| `as any` 或 `@ts-ignore` 绕过检查 | 运行期崩溃且无编译期线索 | `unknown` 加收窄，必要时写明例外原因 |
| 请求路径调用同步 IO | 事件循环停转，所有请求排队 | 异步 API 或 `worker_threads` |
| `Promise.all` 无上限 | 下游雪崩、内存上涨 | `p-limit` 或分批 |
| `catch (e) {}` | 失败被静默吞掉 | 记录、包装或重抛，保留 `cause` |
| 直接返回 ORM 实体 | 泄露内部字段与关联数据 | 响应 DTO 白名单映射 |
| 让 ESLint 与 Prettier 同时管格式 | 两边互相打回，格式化循环 | 只保留 Prettier，冲突规则用 eslint-config-prettier 关闭 |
| 同一模块混用默认导出与具名导出 | 导入方各自命名，重构无法按名检索 | 新增导出用具名，框架要求时在入口集中转出 |

## 核对清单

- [ ] `strict`、`noUncheckedIndexedAccess`、`exactOptionalPropertyTypes` 已开，代码中无未说明的 `any`
- [ ] 所有外部输入在边界经 schema 校验，schema 是类型唯一来源
- [ ] 错误为 `Error` 子类，带稳定错误码与 `cause`，框架有统一处理器
- [ ] 无浮空 Promise；`unhandledRejection` 有记录与退出策略
- [ ] 出站请求有超时与取消，批量并发有上限，CPU 密集任务不占主线程
- [ ] 公共导出经 `exports` 与入口收敛，内部符号未被导出
- [ ] `packageManager` 与 `engines` 已固定，`package.json` 版本写法为精确版本或 `^` 兼容范围
- [ ] 日志经 pino、winston 输出结构化 JSON，业务代码无 `console.log`
- [ ] 缩进 2 空格，行宽与 `printWidth` 一致，分号与引号由配置统一
- [ ] 导入按内置、第三方、别名、相对分组，业务模块无用通配符导入，循环依赖已解耦
- [ ] 公共导出有 JSDoc 或 TSDoc，废弃项带 `@deprecated` 与替代方案，压制检查写明原因

## 边界与指针

- 语言索引与语言对照表归 [index.md](index.md)；跨语言命名、注释与公共接口总则归 [code-style/index.md](../index.md)。
- 目录、包布局与前端框架树归 [structure/index.md](../../structure/index.md) 与 [stack-js-ts.md](../../structure/stack-js-ts.md)；多包 workspace 归 [monorepo.md](../../structure/monorepo.md)。
- 错误分类、错误码、日志字段与追踪归 [errors-and-observability.md](../../backend/errors-and-observability.md)；契约、事务与幂等归 [backend/index.md](../../backend/index.md)。
- 测试分层、覆盖率口径与 flaky 治理归 [testing/index.md](../../testing/index.md)；依赖治理、密钥与发布归 [operations/index.md](../../operations/index.md)。
- 格式与排版口径、工具冲突与例外归 [formatting-and-layout.md](../formatting-and-layout.md)；命名与可见性的通用判断归 [naming-and-visibility.md](../naming-and-visibility.md)；类型、空值与函数设计归 [types-and-design.md](../types-and-design.md)。
- 注释、废弃与待办标记归 [comments-and-markers.md](../comments-and-markers.md)；导入与文件组织归 [modules-and-files.md](../modules-and-files.md)。
- 分号、引号与禁止默认导出属 Google L3 建议，本册按项目配置与既有框架写法处理；与配置冲突时按配置执行，并在规则文件写明例外。
- 本册不重复目录树、API 契约、事务边界、测试策略与依赖治理，只写语言与框架写法。

## 落地参考（核验日期 2026-12-06）

- TypeScript《TSConfig Reference》：`strict`、`noUncheckedIndexedAccess`、`exactOptionalPropertyTypes`、`verbatimModuleSyntax` 的语义与默认值。https://www.typescriptlang.org/tsconfig/
- TypeScript《Modules Reference》：`exports`、`moduleResolution: nodenext` 与 ESM/CJS 互操作。https://www.typescriptlang.org/docs/handbook/modules/reference.html
- Node.js《The Node.js Event Loop》：事件循环阶段与阻塞的后果。https://nodejs.org/learn/asynchronous-work/event-loop-timers-and-nexttick
- Node.js《Worker threads》与《Async context》：CPU 任务转移与请求上下文传递。https://nodejs.org/api/worker_threads.html
- Express《Error handling》与《Migrating to Express 5》：四参错误中间件、async rejection 的行为差异。https://expressjs.com/en/guide/error-handling.html
- Fastify《Errors》与 NestJS《Exception filters》《Validation》：错误处理器、序列化 schema、白名单校验。https://docs.nestjs.com/exception-filters
- Vitest《Test API》与《Coverage》：`vitest run`、fake timers、覆盖率口径。https://vitest.dev/api/
- Google JavaScript Style Guide 与 Google TypeScript Style Guide：2 空格、80 列、分号、单引号与具名导出等条目属 L3 建议。https://google.github.io/styleguide/jsguide.html · https://google.github.io/styleguide/tsguide.html
- Prettier 配置项：`printWidth`、`semi`、`singleQuote` 与 ESLint flat config 的分工。https://prettier.io/docs/options

版本以各项目 `engines`、`packageManager` 与 `typescript` 依赖为准；框架行为随主版本变化，生成前按项目锁定版本复核。
