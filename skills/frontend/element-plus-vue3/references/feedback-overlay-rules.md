# Feedback and Overlay Rules

## 读取条件

仅在实现或修改 Dialog、Drawer、Message、MessageBox、Notification、Popover、Tooltip、Popconfirm 或 Loading 时读取。

## 选择反馈方式

- 短暂结果使用 Message；需要更醒目或更持久的提示使用 Notification；短确认、警告或输入使用 MessageBox。
- 包含复杂表单、表格或长期交互时使用 Dialog；锚定的小型确认使用 Popconfirm。
- 局部等待优先 `v-loading`，只有确实需要命令式或全屏等待时使用 Loading service。

| 需求 | 优先组件 | 关闭与状态所有者 |
| --- | --- | --- |
| 页面内、可持续阅读的提示 | `el-alert` | 页面状态决定是否展示或允许关闭。 |
| 单次、短暂成功或失败结果 | `ElMessage` | 发起动作的功能负责触发，不作为业务状态存储。 |
| 显著且可停留的系统事件 | `ElNotification` | 发起动作的功能负责触发和必要的 action。 |
| 会阻塞后续动作的确认或输入 | `ElMessageBox` | `await` 的调用方处理确认、取消和关闭。 |
| 锚定元素的简短确认 | `el-popconfirm` | 仅确认事件执行变更。 |
| 复杂编辑、预览或长内容 | `el-dialog`、`el-drawer` | 父级响应式可见性状态为唯一来源。 |
| 内容区域等待 | `v-loading` | 所属异步操作在 `finally` 中回收。 |

## 对话框与抽屉

- 用 `v-model` 管理可见性。避免嵌套；无法避免时让嵌套浮层 append 到 body。
- 浮层内容首次打开前可能尚未渲染。访问 DOM 或子组件 ref 时放在打开后的合适生命周期中。
- 自定义 Dialog 标题时保留可访问标题，使用 `title` 或 `titleId` 关联。Footer 内的关闭按钮不会自动经过 `before-close`，需要复用相同的关闭守卫。
- 只在明确的性能或状态重置需求下启用 `destroy-on-close`。关闭遮罩或 modal 时核对 append 目标和滚动行为。

### Dialog 的统一关闭守卫

让遮罩、Escape、标题关闭按钮和自定义 footer 使用相同的业务守卫。`before-close` 不会自动拦截自定义 footer 的状态修改。

```vue
<script setup>
import { ref } from 'vue'

const editorOpen = ref(false)
const saving = ref(false)
const dirty = ref(false)

async function canClose() {
  if (saving.value) return false
  if (!dirty.value) return true
  try {
    await ElMessageBox.confirm(confirmDiscardMessage, confirmDiscardTitle, { type: 'warning' })
    return true
  } catch {
    return false
  }
}

async function closeEditor() {
  if (await canClose()) editorOpen.value = false
}

async function beforeClose(done) {
  if (await canClose()) done()
}
</script>

<template>
  <el-dialog v-model="editorOpen" :before-close="beforeClose">
    <EditorForm />
    <template #footer>
      <el-button :disabled="saving" @click="closeEditor">{{ cancelLabel }}</el-button>
      <el-button type="primary" :loading="saving" @click="saveEditor">{{ saveLabel }}</el-button>
    </template>
  </el-dialog>
</template>
```

在真正关闭后再重置暂存状态。保存失败时保持 Dialog 打开并保留可修正的数据。

## 服务组件与气泡浮层

- MessageBox 的 Promise 或回调必须显式处理确认与关闭/取消路径；仅在业务确实需要区分两者时启用区分配置。
- Popover/Tooltip 的普通触发模式与受控可见性模式不能混用；受控或 virtual trigger 时由调用方维护关闭状态。
- 禁用控件上的 Tooltip 使用可接收事件的包装元素。Popconfirm 只在确认事件中执行变更，取消或隐藏不改变业务数据。
- 全屏 Loading service 在同一时刻只有一个实际实例；多个独立所有者会互相干扰，优先使用局部加载状态。

### 确认和局部加载模式

```vue
<script setup>
import { ref } from 'vue'

const isRemoving = ref(false)

async function confirmRemove(record) {
  try {
    await ElMessageBox.confirm(removeMessage(record), removeTitle, { type: 'warning' })
  } catch {
    return
  }

  isRemoving.value = true
  try {
    await removeRecord(record.id)
    ElMessage.success(removeSuccessMessage)
  } finally {
    isRemoving.value = false
  }
}
</script>

<template>
  <section v-loading="isRemoving">
    <el-popconfirm :title="removeTitle" @confirm="confirmRemove(record)">
      <template #reference>
        <el-button type="danger" link>{{ removeLabel }}</el-button>
      </template>
    </el-popconfirm>
  </section>
</template>
```

- 在应用的错误处理约定中展示删除失败；不要把用户取消确认与删除请求失败合并为同一成功路径。
- `v-loading` 的所有者应足够小，避免不相关区域因单个操作而无法交互。
- Tooltip 或 Popover 的受控模式只由一个可见性状态驱动；触发模式与受控模式不要叠加。

## 样式与安全

- Teleport 的 Dialog、Drawer、Popover 和 Tooltip 使用共享或全局样式层处理根节点样式，不依赖 scoped 根选择器穿透。
- 不把用户输入、接口 HTML 或未清洗的富文本传给 HTML 字符串选项。动态消息使用普通文本或 Vue VNode。
- 关闭、取消、遮罩点击、Escape 和异步失败都必须回收 loading 状态，并保留用户可恢复的界面状态。

## 直接官方页面

| 组件组 | 官方资料 |
| --- | --- |
| 对话与确认 | [Dialog](https://element-plus.org/en-US/component/dialog) / [Drawer](https://element-plus.org/en-US/component/drawer) / [Message Box](https://element-plus.org/en-US/component/message-box) / [Popconfirm](https://element-plus.org/en-US/component/popconfirm) |
| 消息与加载 | [Message](https://element-plus.org/en-US/component/message) / [Notification](https://element-plus.org/en-US/component/notification) / [Loading](https://element-plus.org/en-US/component/loading) / [Alert](https://element-plus.org/en-US/component/alert) |
| 气泡浮层 | [Tooltip](https://element-plus.org/en-US/component/tooltip) / [Popover](https://element-plus.org/en-US/component/popover) |

## 版本敏感项

每次核对服务函数的选项名与返回动作、Dialog/Drawer 的 teleport、modal、append、destroy 和关闭钩子，以及 Popover、Tooltip、Popconfirm、Loading 的受控与 service API。
