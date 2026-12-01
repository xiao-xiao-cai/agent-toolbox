# Component API Lookup

## 读取条件

仅在新增或修改 `el-*`、`El*` service、`v-*` directive，且需要确认 props、events、slots、exposes、默认值、示例、版本引入项或弃用项时读取。

## 证据优先级

按以下顺序确定 API 行为：

1. 已安装包的类型与实际锁定版本。
2. 同一版本 Git tag 的官方文档。
3. 同一版本 Git tag 的源码类型。
4. 当前官网仅用于发现组件页面和最新变更，不能证明旧版本 API。

## 使用 Context7

Context7 可用时，先解析官方 Element Plus 库，再按单个组件或单个交互流程查询当前示例、弃用信息和遗漏项。记录返回资料的来源版本；若结果来自 `dev`、未标版本或与已安装版本不一致，只能用于定位页面和提出待核对项，随后仍按下面的同版本 Git tag 或本地类型链路确认。

## 检索链路

1. 先解析精确版本。优先读取 `node_modules/element-plus/package.json`，其次读取锁文件；只有 `package.json` 写入精确版本时才可作为证据。
2. 将对象规范为组件页 slug：`<el-foo-bar>` 或 `ElFooBar` 对应 `foo-bar`。子组件优先查父组件页，例如 `el-table-column` 查 `table`，`el-option` 查 `select`。
3. 服务和指令按官方名称定位：`ElMessageBox` 对应 `message-box`，`ElLoading` 和 `v-loading` 对应 `loading`。无法从名称确定归属时，在同版本目录中搜索，不要猜测。
4. 用当前官网发现页面和交互示例：`https://element-plus.org/en-US/component/<slug>`。
5. 用锁定版本核实 API：`https://github.com/element-plus/element-plus/blob/<version>/docs/en-US/component/<slug>.md`。中文路径为 `docs/zh-CN/component/<slug>.md`。
6. 同时阅读该页的 Basic Usage 与 API 表，提取需要的 Attributes、Events、Slots、Exposes、类型和版本标记；不要只从示例推断事件参数或受控状态。
7. 文档未列出、语义模糊或与本地类型冲突时，检查同 tag 的 `packages/components/<component>/src`，或检查已安装包的 `.d.ts`。仍无法证实时，说明缺少版本证据并停止猜测。

## 常见页面映射

| 对象 | 官方页面 slug | 重点核对 |
| --- | --- | --- |
| `el-form`、`el-form-item` | `form` | `model`、`rules`、校验 exposes、嵌套字段路径 |
| `el-input`、`el-input-number` | `input`、`input-number` | 模型类型、清空值、输入事件、数字边界 |
| `el-select`、`el-option`、`el-autocomplete` | `select`、`autocomplete` | `v-model` 值类型、远程搜索、选项 key |
| `el-date-picker`、`el-time-picker` | `date-picker`、`time-picker` | `format`、`value-format`、范围模型 |
| `el-upload` | `upload` | `file-list`、`http-request`、钩子返回值 |
| `el-table`、`el-table-column` | `table` | `row-key`、选择、排序、筛选、slots |
| `el-pagination` | `pagination` | 受控页码、页大小与更新事件 |
| `el-dialog`、`el-drawer` | `dialog`、`drawer` | `v-model`、关闭守卫、Teleport、slots |
| `ElMessage`、`ElMessageBox`、`ElLoading` | `message`、`message-box`、`loading` | 命令式 options、返回动作、关闭与清理 |
| `el-menu`、`el-tabs`、`el-breadcrumb` | `menu`、`tabs`、`breadcrumb` | 路由模式、活动项、守卫返回值 |
| `el-config-provider` | `config-provider` | locale、namespace、全局默认值与版本范围 |

## 回查结果的使用

- 将读取到的 API 限定在目标精确版本；不要以官网最新页补全旧版本缺少的 prop 或 expose。
- 示例中出现的类型、样式入口或导入方式必须与目标项目已有集成兼容；不要因为官方示例使用另一种集成方式而重配项目。
- 组件页未覆盖的业务校验、权限、文件内容验证和数据转换仍由应用负责，不要把组件 props 当作业务安全边界。
