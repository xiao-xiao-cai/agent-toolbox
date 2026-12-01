# Layout and Navigation Rules

## 读取条件

仅在实现或修改 Container、Menu、Tabs、Breadcrumb、Steps 或 Element Plus 图标时读取。

## 组件选择

| 需求                             | 优先组件                              | 使用边界                                               |
|----------------------------------|---------------------------------------|--------------------------------------------------------|
| 应用主导航                       | `el-menu`                             | 路由状态决定活动项，菜单项使用稳定 index。             |
| 同一页面的并列内容或可关闭工作区 | `el-tabs`                             | `v-model` 管理活动 pane，切换前处理未保存状态。        |
| 当前层级与返回路径               | `el-breadcrumb`、`el-page-header`     | 每个可导航层级提供真实的路由目标。                     |
| 线性流程进度                     | `el-steps`                            | active/status 派生于真实工作流，不作为可自由跳转导航。 |
| 触发点附近的次级命令             | `el-dropdown`                         | command 映射到明确动作，不替代主导航。                 |
| 固定、吸附或页面内定位           | `el-affix`、`el-anchor`、`el-backtop` | 只在长页面中提供明确的定位价值。                       |

## 布局

- `el-container` 的直接子元素只使用 Header、Aside、Main 或 Footer；方向推断不清楚时显式设置 `direction`。
- 先用组件的布局能力表达结构，再追加最小 CSS。固定尺寸、溢出和滚动区域由单一容器负责，避免多个父级同时锁定滚动。

### 页面骨架与滚动边界

```vue
<el-container class="app-shell">
  <el-aside class="app-sidebar">
    <AppNavigation />
  </el-aside>
  <el-container>
    <el-header><AppToolbar /></el-header>
    <el-main>
      <el-scrollbar><router-view /></el-scrollbar>
    </el-main>
  </el-container>
</el-container>
```

将高度、溢出和响应式尺寸定义在应用自己的布局层。`el-scrollbar` 只包裹唯一的页面内容滚动区；侧栏或 Dialog 内确有独立滚动需求时才建立第二个明确边界。

## 导航与工作流

- 每个 Menu item 和 submenu 都使用稳定且唯一的 `index`。只有 index 确实是路由位置时才启用 router 模式，并从路由状态派生活动项。
- Tabs 用 `v-model` 和稳定 pane `name` 管理活动页；新增、关闭和重排都更新应用状态。存在未保存内容时用 `before-leave` 守卫切换。
- Breadcrumb 的导航使用 `to`；只有明确不保留历史时才使用 replace。Steps 的 active 和 status 派生自实际工作流状态，显式状态优先于自动推断。

### Menu 与 Tabs 的受控状态

```vue
<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.meta.menuIndex || route.path)
const activeTab = ref('overview')

async function beforeLeave(nextName, currentName) {
  if (!hasUnsavedChanges(currentName)) return true
  try {
    await ElMessageBox.confirm(leaveMessage, leaveTitle, { type: 'warning' })
    return true
  } catch {
    return false
  }
}
</script>

<template>
  <el-menu :default-active="activeMenu" router>
    <el-menu-item index="/articles">{{ articlesLabel }}</el-menu-item>
    <el-menu-item index="/settings">{{ settingsLabel }}</el-menu-item>
  </el-menu>

  <el-tabs v-model="activeTab" :before-leave="beforeLeave">
    <el-tab-pane :label="overviewLabel" name="overview"><OverviewPanel /></el-tab-pane>
    <el-tab-pane :label="settingsLabel" name="settings"><SettingsPanel /></el-tab-pane>
  </el-tabs>
</template>
```

- 启用 Menu 的 `router` 模式时，`index` 必须是项目路由可解析的目标；否则在应用事件处理器中完成导航。
- 动态 Tabs 使用稳定业务 ID 作为 `name`，关闭或重排时同步其数组与活动项。守卫拒绝切换时不修改当前活动状态。
- Breadcrumb 使用 `to`，不要用点击事件重建浏览器导航语义；Steps 只反映流程状态。

### 次级命令与图标

```vue
<el-dropdown @command="handleCommand">
  <el-button>
    {{ moreLabel }}<el-icon class="el-icon--right"><ArrowDown /></el-icon>
  </el-button>
  <template #dropdown>
    <el-dropdown-menu>
      <el-dropdown-item command="edit">{{ editLabel }}</el-dropdown-item>
      <el-dropdown-item command="archive">{{ archiveLabel }}</el-dropdown-item>
    </el-dropdown-menu>
  </template>
</el-dropdown>
```

`handleCommand` 只将稳定 command 映射到应用动作；危险命令仍进入确认流程。使用项目已有的图标导入或注册方式提供 `ArrowDown`。

## 图标

- 使用项目已兼容的图标包和既有导入方式；需要统一尺寸、颜色或可访问语义时用 `el-icon` 包裹。
- 全局注册图标时避免与原生 HTML 元素名冲突。仅装饰性图标不抢占焦点；交互图标仍提供可访问名称。

## 直接官方页面

| 组件组 | 官方资料 |
| --- | --- |
| 布局与滚动 | [Container](https://element-plus.org/en-US/component/container) / [Scrollbar](https://element-plus.org/en-US/component/scrollbar) / [Affix](https://element-plus.org/en-US/component/affix) / [Backtop](https://element-plus.org/en-US/component/backtop) |
| 导航 | [Menu](https://element-plus.org/en-US/component/menu) / [Tabs](https://element-plus.org/en-US/component/tabs) / [Breadcrumb](https://element-plus.org/en-US/component/breadcrumb) / [Page Header](https://element-plus.org/en-US/component/page-header) / [Steps](https://element-plus.org/en-US/component/steps) |
| 次级操作 | [Dropdown](https://element-plus.org/en-US/component/dropdown) / [Anchor](https://element-plus.org/en-US/component/anchor) / [Icon](https://element-plus.org/en-US/component/icon) |

## 版本敏感项

每次核对 Menu router 行为和 exposes、Tabs 守卫返回值、Breadcrumb 路由参数、Steps 状态值以及图标导入名称。
