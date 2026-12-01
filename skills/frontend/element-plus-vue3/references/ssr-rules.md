# SSR Rules

## 读取条件

仅在 Vue SSR、hydrate、服务端渲染浮层或处理 Element Plus 服务组件时读取。

## 规则

- 让服务端和客户端使用相同的 Element Plus 版本、locale、namespace 和确定性注入配置；不要在渲染期间生成不稳定 ID 或 z-index 初始状态。
- 按匹配版本的 SSR 指南配置 `ID_INJECTION_KEY`，需要稳定层级时再配置 `ZINDEX_INJECTION_KEY`。
- Teleport 内容要么仅在客户端渲染，要么将服务端生成的 teleport 内容注入靠近 `body` 的正确位置；不要让 hydrate 在未知目标中寻找浮层节点。
- 将 `window`、`document`、测量和命令式 service 调用限制在客户端生命周期。服务端只生成可确定的初始状态。
- SSR 首屏与客户端首次渲染必须使用相同的可见性、语言和数据占位状态，避免 hydration mismatch。

## 版本敏感项

每次核对 SSR 注入 key、teleport 容器、service 组件和自定义 namespace 对 popper/overlay 容器的影响。SSR 配置是版本和框架适配相关路径，不能从纯 CSR 示例推断。
