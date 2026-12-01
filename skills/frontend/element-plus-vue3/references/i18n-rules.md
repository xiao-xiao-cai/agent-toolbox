# Internationalization Rules

## 读取条件

仅在配置 Element Plus locale、切换应用语言，或使用日期时间选择组件时读取。

## 规则

- Element Plus 默认英文。应用拥有多语言状态时，以一个应用级 locale 作为唯一来源，并将其传给 ConfigProvider 或既有全局配置。
- 不要同时维护相互独立的 Element Plus locale 与应用 locale。语言切换时同步更新所有依赖该状态的界面。
- 日期和时间组件还需要匹配的 Day.js locale；只加载 Element Plus locale 不会本地化日期时间文本。
- 所有应用自定义按钮、确认、错误和空状态文案走应用的翻译机制，不把用户可见文本硬编码在组件逻辑中。
- 切换语言后验证日期格式、范围分隔、校验消息、浮层文本和键盘焦点没有回退到默认语言。

## 版本敏感项

核对 locale 模块路径、ConfigProvider locale prop 和所用日期时间组件的本地化行为。新增语言或自定义翻译前确认目标版本确实提供对应 locale。
