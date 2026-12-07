# 契约消费、Mock 与联调

读入时机：从契约生成前端类型与请求客户端；处理未知枚举、空值、金额、时间与 ID；归一化 problem+json 错误；接入 Mock、SSE 流或文件上传下载；准备前后端联调时。

## 适用范围

覆盖契约生成物与禁用手改、消费侧容错、错误归一化与按 code 分支、Deprecation/Sunset 的客户端采用、MSW 网络层 Mock、契约漂移的三道防线、SSE 断线重连与 Last-Event-ID、文件上传下载与联调准入。OpenAPI 设计、错误模型定义、版本策略与服务端实现归 [../backend/api-response-and-errors.md](../backend/api-response-and-errors.md) 与 [../backend/api-auth-and-versioning.md](../backend/api-auth-and-versioning.md)；请求缓存与状态归属归 [state-and-data.md](state-and-data.md)；组件展示归 [components-and-api.md](components-and-api.md)；错误文案与翻译键归 [i18n-keys-and-resources.md](i18n-keys-and-resources.md)；浏览器测试实现归 [../testing/index.md](../testing/index.md)；CDN、缓存头与部署归 [../operations/index.md](../operations/index.md)。

## 规范

### 1. 生成链路与生成物

- 类型与请求客户端从契约生成，不手写第二份 `interface`。生成器版本写进锁文件，生成命令进脚本，输出目录固定。
- 生成目录只读：文件头写「由契约生成，禁止手改」，评审时看到手改即退回；生成物入库或构建时生成二选一，入库时 CI 重新生成后必须无 diff。
- 生成链路至少覆盖类型与请求函数；Mock 数据、契约测试与运行时校验尽量复用同一份生成类型。
- 工具无法生成时，手写类型必须配运行时 schema 校验，并把来源与缺口写进待建立，不把「看起来一样」当契约。

### 2. 消费侧容错

| 对象 | 消费规则 | 失败表现 |
|---|---|---|
| 未知枚举 | 映射表查不到时显示原值或「其他」，不抛错、不空白；`switch` 必须有 `default` | 后端新增枚举，旧前端整页崩溃 |
| 字段缺失与 `null` | 区分缺失、`null` 与空字符串；只对明确可选字段给默认值 | 把 `null` 当空串，提交时误清空 |
| 集合 | 无数据按空数组处理，不把 `null` 当空集合 | 列表渲染报 `map of null` |
| 金额 | 整数最小单位加 `currency` 与 `scale`；十进制字符串按定点解析；展示交给格式化 | 浮点相加出现 0.30000000000000004 |
| 时间 | 按 RFC 3339 带偏移解析为时间点；只对日历日期使用纯日期；展示按读者时区 | 用本地时区解析，跨时区差一天 |
| ID | 按不透明字符串处理，不转 `Number`、不按数值排序、不参与算术 | 雪花 ID 末位被舍入，详情查不到 |
| 未知字段 | 忽略不认识的成员，不因新增字段报错；不回传未知字段 | 契约新增字段导致解析失败 |

金额只在展示层格式化，业务比较与累加使用最小单位整数或定点数；时间只在展示层转本地时区，比较与排序用同一时间基准。字段命名按契约统一，不在消费层做 `snake_case` 与 `camelCase` 的双向猜测。

### 3. 错误归一化与分支

统一错误对象至少包含 `status`、`code`、`messageKey`、`fieldErrors`、`requestId` 与 `retryable`。`code` 缺失时回退为 `HTTP_<status>`，未知码回退到状态对应的通用文案，不崩、不显示内部细节。

- 先按 `code` 分支业务语义，再按 `status` 兜底；不得按 `detail`、`message` 或 `title` 文案分支。
- 401 跳登录并保留回跳地址；403 显示无权限且不重试；404 区分资源不存在与接口路径写错；409 提示冲突并刷新数据；422 把 `errors[]` 映射到字段；429 按 `Retry-After` 退避；5xx 显示通用错误、提供重试并上报 `request_id`。
- 响应不是 problem+json 时（网关 HTML、空体、代理错误）也要归一化为同一错误对象，保留状态码与 `request_id`。
- 请求统一注入 `X-Request-ID`，错误上报、日志与响应体中的请求标识保持一致。
- 文案键由错误码映射，错误对象不存自然语言；未知码使用状态级通用键。

### 4. 版本与弃用的消费

- 按契约发送版本载体；使用请求头版本时，客户端不自行拼接缓存键，缓存分区由服务端的 `Vary` 保证。
- 读取 `Deprecation`（`@` 加 Unix 秒）与 `Sunset`（HTTP-date），校验 `Sunset` 不早于 `Deprecation`；解析失败时记录并忽略，不因单个头阻断页面。
- 把弃用信号接入开发告警、迁移提示与调用量统计；在 `Sunset` 前完成迁移，不把「还能用」当长期方案。
- 收到 `410 Gone` 时展示迁移入口，不用通用 404 文案；`Link rel="deprecation"` 与 `rel="successor-version"` 指向的迁移地址进入发布检查。

### 5. Mock 在网络层

- 用 MSW 拦截真实 `fetch`，请求构造、baseURL、鉴权头、重试与错误拦截器全部走真实代码；不得 `jest.mock('axios')` 或 `spyOn(global, 'fetch')`。
- 一份 `handlers` 复用到浏览器、Node 测试与 Storybook；按域拆分，`handlers/index.ts` 汇总。
- Mock 数据用契约类型的工厂函数生成，只覆盖本次需要的字段；契约变更时工厂编译报错，Mock 跟随更新。
- `onUnhandledRequest: 'error'` 必须开启；未声明的请求立即失败，不静默打到真实后端。
- Mock 至少覆盖成功、空集合、字段校验失败、权限失败、限流与 5xx；延迟要能暴露 loading 与竞态。
- 无 Service Worker 的环境（小程序、部分桌面壳）可用请求层开关加同源工厂数据，但仍以契约类型约束，不手写「看起来像」的 JSON。

### 6. 契约漂移的三道防线

| 防线 | 手段 | 拦截 |
|---|---|---|
| 编译期 | 类型与客户端由契约生成 | 字段名、类型、必填性不一致 |
| 测试期 | MSW handler 用生成类型约束，未声明请求报错 | 遗漏接口、路径或方法不一致 |
| 运行期 | 开发与预发按采样校验响应 schema | 后端实际返回与契约不符 |

契约 diff 进 CI，破坏性变更必须显式批准；前端不自行修补响应形状，发现漂移先改契约或后端，不在消费层长期兼容。

### 7. SSE 与流式响应

- 优先用 `EventSource`：浏览器自动重连，并在重连请求中携带最后收到的 `id:` 作为 `Last-Event-ID`；服务端据此续传。
- 用 `fetch` 流式读取时自行维护最后事件 ID，重连时放入 `Last-Event-ID` 请求头；按事件 ID 去重，不能假定断线期间没有重复。
- 重连使用指数退避加抖动并设上限；收到事件后重置退避；区分网络断开、服务端 `retry:` 指令与鉴权失败。
- 处理心跳与空闲超时；页面隐藏或离线时暂停或降频，恢复后先补拉快照再续流，避免只靠事件补齐状态。
- 组件卸载、路由离开或切换会话时主动关闭连接；`EventSource` 不支持自定义头时，鉴权用同源 Cookie 或短期票据，不把长期令牌放 URL。
- 事件结构按契约校验，未知事件类型忽略而不是崩溃；OpenAPI 3.2 的流式描述可用时以契约为准，旧版本用 `text/event-stream` 加文档说明。

### 8. 文件上传与下载

- 上传优先直传对象存储：服务端签发短期凭证，前端直传并回报对象键；不把大文件经应用服务器中转。
- 客户端校验类型与大小只为快速反馈，服务端仍须校验；不信任扩展名与浏览器给的 MIME。
- 上传显示进度、支持取消与失败重试；只有幂等或可断点续传的上传才自动重试；`FormData` 不手动设置 `Content-Type` 边界。
- 下载按 `Content-Disposition` 解析文件名，处理 RFC 5987 编码；大文件用分片或签名 URL，完成后释放 `blob:` URL。
- 上传、下载与 SSE 的错误都走同一错误归一化；不要把网络错误显示成业务错误。

### 9. 联调准入

联调开始前逐项确认：契约已合入主干且 CI 通过；每个接口至少一个成功与一个错误示例；错误体为 problem+json 并含 `code` 与 `request_id`；分页、排序、过滤、幂等与并发控制按契约实现；预发环境可访问且数据可重置；契约变更通知已建立。缺项时先补契约或示例，不用「先联调再补」跳过。

## 决策表

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 类型来源 | 必须从契约生成 | 有 OpenAPI、proto 或 schema | 生成脚本、生成目录、CI | 「接口类型只从契约生成，不手写」 |
| 生成物手改 | 必须禁止 | 生成目录入库或构建生成 | 文件头、CI 重新生成 diff | 「生成目录只读，改动回契约」 |
| 未知枚举 | 必须降级显示原值或「其他」 | 后端可能新增枚举 | 映射表、`default` 分支 | 「未知状态显示原值，不崩溃」 |
| 空值与缺失 | 必须区分三态 | 字段可空或可缺省 | 契约、表单、提交逻辑 | 「缺失不提交，`null` 才清空」 |
| 金额与时间 | 必须按契约类型消费 | 涉及金额或时间 | 生成类型、格式化函数 | 「金额用最小单位，时间按偏移解析」 |
| 错误分支 | 必须先 `code` 后 `status` | 所有接口错误 | 错误归一化模块 | 「按 code 分支，未知码回退状态文案」 |
| 弃用信号 | 推荐接入监控与迁移提示 | 响应带 Deprecation/Sunset | 响应头、发布记录 | 「弃用告警进开发待办，Sunset 前迁移」 |
| Mock 层 | 必须在网络层 | 浏览器或 Node 测试 | MSW 配置、handlers | 「MSW 拦截 fetch，不 mock 模块」 |
| 未声明请求 | 必须报错 | 使用 MSW | `onUnhandledRequest` | 「未声明请求立即失败」 |
| 运行时校验 | 推荐开发与预发开启 | 契约频繁变更 | schema 校验配置 | 「预发采样校验响应并上报」 |
| SSE 重连 | 必须携带 Last-Event-ID | 使用 SSE 或流式响应 | 事件 ID、重连逻辑 | 「重连带最后事件 ID，按 ID 去重」 |
| 文件上传 | 推荐直传对象存储 | 有文件上传 | 签名接口、上传组件 | 「短期凭证直传，进度与取消可见」 |
| 联调准入 | 必须逐项确认 | 开始联调 | 契约、示例、预发地址 | 「准入清单未过不联调」 |

## 项目化示例

订单列表页从 `openapi.yaml` 生成 `Order` 类型与 `getOrders` 客户端。页面用生成类型约束查询参数，金额以 `amount`、`currency`、`scale` 渲染，时间按偏移解析后转读者时区，订单号保持字符串。请求层把 problem+json 归一化为 `{ status, code, messageKey, fieldErrors, requestId, retryable }`；`INSUFFICIENT_BALANCE` 显示余额不足并给充值入口，未知码回退到 `error.http.422`。MSW handler 用 `makeOrder` 工厂返回空列表、成功列表与 422 三种场景，`onUnhandledRequest: 'error'`；预发环境另开响应 schema 采样校验。

订单状态用 SSE 推送：`EventSource` 收到 `id:` 与 `order.updated` 事件后按订单号合并；断线重连由浏览器携带 `Last-Event-ID`，页面同时对同一 `id` 去重。附件上传先取签名 URL，直传对象存储，进度与取消可用；下载按 `Content-Disposition` 取名并释放 `blob:` URL。联调前按准入清单核对契约、示例、分页与幂等。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 手写 `interface Order` 与生成类型并存 | 两份契约漂移，编译不报错 | 删除手写类型，只保留生成类型 |
| 直接修改 `generated/` 下的类型 | 下次生成被覆盖，改动丢失 | 改契约后重新生成 |
| `switch (status)` 没有 `default` | 后端新增枚举，页面崩溃 | 映射表加原值兜底 |
| `amount` 用浮点相加 | 金额精度丢失，对账不平 | 用最小单位整数或定点数 |
| `new Date('2026-12-06 15:14:38')` | 按本地时区解析，跨时区错 | 用带偏移的 RFC 3339 解析 |
| `if (error.message.includes('余额'))` | 文案一改分支失效 | 按 `code` 分支 |
| `jest.mock('axios')` 或 mock `fetch` | 绕过鉴权、重试与错误拦截，假通过 | MSW 拦截网络层 |
| 不开 `onUnhandledRequest` | 未 mock 请求静默打真实后端 | 设为 `error` |
| SSE 重连不带最后事件 ID | 断线期间事件丢失或重复 | 维护 ID 并携带 `Last-Event-ID` |
| 只按扩展名校验上传 | 伪造类型进入存储 | 服务端校验魔数与类型 |
| 把长期令牌放 SSE URL | 令牌进日志与代理记录 | 同源 Cookie 或短期票据 |

## 核对清单

- [ ] 类型与请求客户端由契约生成，生成器版本已锁定
- [ ] 生成目录有禁止手改标识，CI 重新生成无 diff
- [ ] 未知枚举、缺失/null、空集合都有兜底
- [ ] 金额、时间、ID 按契约类型消费，无隐式转换
- [ ] 错误对象含 status、code、messageKey、fieldErrors、requestId、retryable
- [ ] 错误分支先 code 后 status，未知码有通用文案
- [ ] 请求统一注入 X-Request-ID，错误上报可关联
- [ ] Deprecation/Sunset 已解析并接入迁移提示
- [ ] MSW 在网络层，handlers 按域拆分，工厂数据来自契约
- [ ] `onUnhandledRequest` 为 `error`
- [ ] 开发或预发开启响应 schema 校验
- [ ] SSE 重连带 Last-Event-ID，按事件 ID 去重，离开页面关闭连接
- [ ] 上传直传对象存储，进度、取消与失败重试可用
- [ ] 下载按 Content-Disposition 取名并释放 blob URL
- [ ] 联调准入清单逐项通过

## 边界与指针

- 契约设计、错误体成员、错误码登记、版本策略与服务端实现归 [../backend/api-response-and-errors.md](../backend/api-response-and-errors.md) 与 [../backend/api-auth-and-versioning.md](../backend/api-auth-and-versioning.md)；本册只写消费侧最小条件。
- 请求缓存、失效、查询键与竞态归 [state-and-data.md](state-and-data.md)；错误展示与重试归 [state-and-data.md](state-and-data.md) 与 [forms-and-validation.md](forms-and-validation.md)，可访问名称归 [accessibility-and-responsive.md](accessibility-and-responsive.md) 与 [components-and-api.md](components-and-api.md)。
- 错误文案与翻译键归 [i18n-keys-and-resources.md](i18n-keys-and-resources.md)；测试实现、契约测试与 E2E 归 [../testing/index.md](../testing/index.md)。
- CDN、缓存头、压缩与部署归 [../operations/index.md](../operations/index.md)；本册只写客户端可见行为。

## 落地参考（核验日期 2026-12-06）

- OpenAPI 3.2.0 已发布，3.1 仍是生成工具的安全默认；以项目生成器实际支持为准。
- RFC 9457 定义 problem+json；扩展成员名以字母开头、只含字母数字与下划线，消费方忽略未知成员。
- RFC 9745 定义 `Deprecation`（`@` 加 Unix 秒），RFC 8594 定义 `Sunset`（HTTP-date），`Sunset` 不早于 `Deprecation`。
- MSW 2.x 提供 `http`、`HttpResponse`、`delay` 与 `setupWorker`、`setupServer`；版本以锁文件为准。
- `Last-Event-ID` 与 `EventSource` 重连语义按 HTML 标准；OpenAPI 3.2 的流式 `itemSchema` 是否可用取决于工具链。
- 文件上传的签名直传与 `Content-Disposition` 解析按服务端与浏览器实现核对；平台差异未直验。
