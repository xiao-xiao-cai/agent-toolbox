---
name: element-plus-vue3
description: >
  为 Vue 3 项目提供版本感知的 Element Plus 组件、表单数据、反馈浮层、导航、国际化、主题和高级集成规则。
  Use when working with Element Plus, el-* components, Element Plus services, ConfigProvider, or @element-plus/icons-vue in Vue 3.
  Do NOT use for general Vue work without Element Plus, or to guess component APIs, replace an existing integration, or copy third-party API summaries.
---

# Element Plus Vue 3

## 目标

在不改变既有集成方式的前提下，交付符合已安装 Element Plus 版本、可访问且可验证的 Vue 3 界面。精确的 props、events、slots、exposes、弃用项和版本引入项必须以匹配版本的组件文档或本地类型为准。

## 官方资料

本 Skill 不是官方文档镜像。遇到精确 API、版本敏感行为、未覆盖的组件，或本地规则与实际行为不一致时，必须访问以下官方资料补充，并以其为准。

| 主题 | 官方资料 |
| --- | --- |
| 文档首页 | [中文](https://element-plus.org/zh-CN/) / [English](https://element-plus.org/en-US/) |
| 组件概览与快速开始 | [Component Overview](https://element-plus.org/en-US/component/overview) / [Quick Start](https://element-plus.org/en-US/guide/quickstart) |
| 国际化、主题、SSR、迁移 | [i18n](https://element-plus.org/en-US/guide/i18n) / [Theming](https://element-plus.org/en-US/guide/theming) / [SSR](https://element-plus.org/en-US/guide/ssr) / [Migration](https://element-plus.org/en-US/guide/migration) |
| 源码与发布记录 | [GitHub repository](https://github.com/element-plus/element-plus) / [Releases](https://github.com/element-plus/element-plus/releases) |

- 先从锁文件、已安装包或 `package.json` 解析 Element Plus 的精确版本。
- 需要历史或版本专属文档时，优先访问匹配 Git tag 的文档目录：`https://github.com/element-plus/element-plus/tree/<version>/docs`。
- 不要把 `dev` 分支文档当作已安装版本的行为；它可能包含尚未发布的 API 或变更。

## 工作流

### 1. 确认版本与集成

先定位目标代码附近的 `package.json`、锁文件、入口文件和构建配置。优先采用锁文件或已安装包解析出的精确版本；`package.json` 中的版本范围不足以证明具体 API 可用。

```powershell
rg -n '"element-plus"' --glob package.json --glob '*lock*'
```

- 未找到 Element Plus 且用户没有明确要求安装时，说明缺少前置条件，不要自行添加依赖或注册代码。
- 已存在全量注册、按需 resolver、自动导入或 CDN 集成时，沿用它；不要混入另一套注册、样式或手动组件导入方式。
- 无法确定版本时，先说明不确定性并核对当前稳定资料；不要把开发分支内容当作已安装版本的行为。

### 2. 选择最小组件方案

- 文本、数字、单选、多选、层级选择、日期时间、数据表格、反馈浮层和导航分别优先使用语义对应的内置组件；具体选择和组合模式读取相应补充规则。
- 使用现有 Vue 响应式状态作为可见性、选中值、分页和加载状态的唯一来源；优先 `v-model` 或受控接口，不要直接操作浮层 DOM。
- 先选择最贴近交互语义的内置组件，再自定义样式或组合；避免为了一个标准控件引入额外依赖。
- 保留原生语义与键盘操作。无可见标签的控件提供可访问名称；复杂组合控件分别标记其内部输入。
- 只有确实需要稳定的全局策略时才设置组件默认值。默认值必须在首次组件初始化前设置、仅作用于声明式组件，并且不得修改其他组件内部依赖的基础组件默认值。

### 3. 按任务读取补充规则

| 任务 | 读取文件 |
| --- | --- |
| 任意 `el-*`、`El*` service 或 `v-*` directive 的精确 API、示例或版本标记 | `{baseDir}/references/component-api-lookup.md` |
| ConfigProvider、Button、Icon、Card、Space、Divider、状态展示、媒体或常用展示组件 | `{baseDir}/references/common-component-recipes.md` |
| 表单、输入、上传、表格、分页、树、日期时间 | `{baseDir}/references/form-data-rules.md` |
| 对话框、抽屉、消息、确认、加载、气泡浮层 | `{baseDir}/references/feedback-overlay-rules.md` |
| 布局、菜单、标签页、面包屑、步骤、图标 | `{baseDir}/references/layout-navigation-rules.md` |
| Element Plus 语言或日期时间本地化 | `{baseDir}/references/i18n-rules.md` |
| CSS 变量、暗色模式、SCSS 主题 | `{baseDir}/references/theming-dark-rules.md` |
| 服务端渲染、hydrate、Teleport | `{baseDir}/references/ssr-rules.md` |
| Element UI 迁移、命名空间或内置过渡 | `{baseDir}/references/migration-namespace-transitions-rules.md` |

只读取与当前任务匹配的文件。每次使用精确 API 前，再核对该组件的匹配版本文档。

### 4. 实现与验证

- 保持组件只负责视图与交互，按所属项目的既有数据流处理 API、状态和副作用。
- 不把不可信内容传给 `dangerouslyUseHTMLString`、Tooltip 的 `raw-content` 或 Loading 的 HTML/SVG 字符串入口；动态内容使用普通文本或 Vue VNode。
- 运行目标项目既有的相关检查。对交互改动至少验证键盘路径、错误状态、关闭/取消路径和窄屏布局。
- 完成前核对弃用警告、组件引入版本、受控状态回写和样式作用域。

## Gotchas

- 不要凭记忆或第三方片段猜测组件 API；同名 API 可能在版本间新增、弃用或改变行为。
- 不要把完整导入、按需 resolver 与手动样式导入叠加使用。
- 不要用 `accept`、前端校验或隐藏按钮替代服务端的文件类型、权限和业务校验。
- Teleport 到 `body` 的浮层不能假定受 scoped 根节点样式控制；按项目的共享样式层处理。
