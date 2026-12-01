# Migration, Namespace, and Transition Rules

## 读取条件

仅在从 Element UI/Vue 2 迁移、升级 Element Plus、修改 namespace，或使用内置过渡时读取。

## 迁移与升级

- 官方迁移路径针对 Element UI/Vue 2 到 Vue 3 Element Plus；普通 Element Plus 2.x 升级不要误用该迁移流程。
- 升级前锁定目标版本，逐项核对弃用项、移除项和版本引入项。保留可运行检查，不要全局机械替换模板、事件或值类型。
- 组件标记为 deprecated 时，优先改为同一版本推荐的替代接口；没有匹配版本证据时先停下核对。

## Namespace

- 自定义 namespace 时，同时配置 ConfigProvider 的 `namespace` 与主题 Sass 的 `$namespace`；只改一侧会导致模板类名和生成样式不匹配。
- namespace 会影响浮层和 popper 容器选择器。修改后验证所有 Teleport、Popover、Tooltip、Select 与 DatePicker 的定位和样式。

## 过渡

- 优先使用内置 fade/zoom 过渡名称或 `ElCollapseTransition`，仅在交互需要时添加自定义动画。
- 按需导入项目必须保留相应基础与过渡样式；不要用 JS 手动驱动可由 Vue transition 处理的显示动画。
- 尊重用户的减少动画偏好，并确认打开、关闭、焦点管理和销毁时机没有被动画打断。

## 版本敏感项

核对迁移目标、弃用替代 API、namespace 配置入口、过渡名称和按需样式支持。不要把开发分支或未来主版本的弃用提示当作当前版本已经移除。
