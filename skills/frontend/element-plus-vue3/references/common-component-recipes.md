# Common Component Recipes

## 读取条件

仅在实现或修改 ConfigProvider、Button、Link、Icon、Card、Space、Divider、Scrollbar、Empty、Skeleton、Result、Alert、Image、Avatar、Badge、Tag、Descriptions 或 Progress 时读取。

## 全局配置

使用 `el-config-provider` 承载确实属于全应用的 Element Plus 策略，例如 locale、默认 control size、namespace 或 z-index 基线。局部设计差异放在局部组件，不要把一次性视觉调整设为全局默认值。

```vue
<template>
  <el-config-provider :locale="elementLocale" :size="controlSize">
    <slot />
  </el-config-provider>
</template>
```

- locale 与应用语言状态共用一个来源；日期时间组件还按 [i18n-rules.md](i18n-rules.md) 配置 Day.js locale。
- 自定义 namespace 时同步更新主题 Sass namespace，并验证 Teleport 浮层；详细规则见 [migration-namespace-transitions-rules.md](migration-namespace-transitions-rules.md)。
- 不要用 ConfigProvider 掩盖每个组件都应显式拥有的业务状态、禁用条件或可访问名称。

## 操作与排版

| 需求 | 组件与用法 |
| --- | --- |
| 执行命令 | `el-button`；视觉 `type` 与原生提交行为分开，表单提交时显式设置 `native-type="submit"`。 |
| 导航链接 | `el-link` 或项目既有路由链接；不要将普通操作伪装成链接。 |
| 纯图标操作 | 在可聚焦的 Button 内使用 `el-icon`，并提供 `aria-label` 或等价可见文字。 |
| 一行内的相关操作 | `el-space`；需要换行时启用其换行能力，不用手写不稳定间距。 |
| 内容分组 | `el-divider` 分隔平级区域，`el-card` 仅包裹独立、可辨认的内容单元。 |
| 可滚动内容 | `el-scrollbar` 只负责一个明确滚动根；避免父子元素同时锁定滚动。 |

```vue
<el-space wrap>
  <el-button type="primary" native-type="submit">{{ submitLabel }}</el-button>
  <el-button :disabled="isSaving" @click="reset">{{ resetLabel }}</el-button>
  <el-button aria-label="Refresh" circle @click="refresh">
    <el-icon><Refresh /></el-icon>
  </el-button>
</el-space>
```

用项目已有图标注册或导入方式提供 `Refresh`；装饰性图标不应产生额外焦点或可访问名称。

## 内容、状态与媒体

| 界面状态 | 优先组件 | 状态边界 |
| --- | --- | --- |
| 首次内容尚未知 | `el-skeleton` | 仅在初始加载或骨架确实比 spinner 更符合布局时显示；加载结束后切换到真实内容。 |
| 查询成功但无结果 | `el-empty` | 区分“无数据”与“加载失败”，必要时提供清筛选或重试操作。 |
| 独立流程结束 | `el-result` | 用于成功、失败或未授权等终态；不要将它用作短暂提示。 |
| 页面内持续提示 | `el-alert` | 提示应与关联区域相邻，关闭后是否持久化由应用状态决定。 |
| 任务完成比例 | `el-progress` | 数值来自真实进度；未知时使用 loading 而不是伪造百分比。 |
| 图像与预览 | `el-image` | 提供可理解的 `alt`，加载失败要有 fallback；预览列表保持稳定 URL。 |
| 人物或实体缩略图 | `el-avatar` | 图片不可用时提供文字或其他确定性 fallback。 |
| 紧凑状态或计数 | `el-tag`、`el-badge` | Tag 文本表达状态；Badge 不替代可访问的通知说明。 |
| 只读键值概览 | `el-descriptions` | 用于有限、稳定的字段；大量或可排序数据使用 Table。 |

```vue
<template>
  <el-skeleton v-if="isInitialLoading" animated :rows="3" />
  <el-empty v-else-if="items.length === 0" :description="emptyText" />
  <section v-else>
    <el-card shadow="never">
      <el-descriptions :column="1">
        <el-descriptions-item :label="ownerLabel">{{ ownerName }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
  </section>
</template>
```

保持 loading、empty、error、content 互斥，避免加载遮罩与 Empty/Result 同时展示。

## 直接官方页面

| 组件组 | 官方资料 |
| --- | --- |
| 全局配置 | [Config Provider](https://element-plus.org/en-US/component/config-provider) |
| 操作与布局 | [Button](https://element-plus.org/en-US/component/button) / [Link](https://element-plus.org/en-US/component/link) / [Icon](https://element-plus.org/en-US/component/icon) / [Space](https://element-plus.org/en-US/component/space) / [Scrollbar](https://element-plus.org/en-US/component/scrollbar) |
| 容器与展示 | [Card](https://element-plus.org/en-US/component/card) / [Descriptions](https://element-plus.org/en-US/component/descriptions) / [Image](https://element-plus.org/en-US/component/image) / [Avatar](https://element-plus.org/en-US/component/avatar) |
| 状态反馈 | [Alert](https://element-plus.org/en-US/component/alert) / [Empty](https://element-plus.org/en-US/component/empty) / [Skeleton](https://element-plus.org/en-US/component/skeleton) / [Result](https://element-plus.org/en-US/component/result) / [Progress](https://element-plus.org/en-US/component/progress) |
| 标记 | [Tag](https://element-plus.org/en-US/component/tag) / [Badge](https://element-plus.org/en-US/component/badge) |

精确 props、slots、events 和版本标记按 [component-api-lookup.md](component-api-lookup.md) 回查匹配版本的官方文档。
