# Form and Data Rules

## 读取条件

仅在实现或修改表单、输入、选择、日期时间、上传、表格、分页、树或树选择时读取。

## 组件选择

| 数据与交互 | 优先组件 | 不要替代为 |
| --- | --- | --- |
| 短文本或多行文本 | `el-input`，多行时用其 textarea 模式 | 手写内容可编辑 `div` |
| 有边界的数字 | `el-input-number` | 文本 Input 加手工数字解析 |
| 少量互斥选项 | `el-radio-group` | 把多个 Button 拼成单选控件 |
| 多项独立选择 | `el-checkbox-group` | 把多个 Switch 当作选择列表 |
| 中等规模的扁平选项 | `el-select` | 可滚动的 Radio 长列表 |
| 输入即建议或远程匹配 | `el-autocomplete` 或 remote `el-select` | 每次按键手写浮层 |
| 层级选项 | `el-cascader` 或 `el-tree-select` | 将路径拼进扁平 Select 文本 |
| 日期、时间或范围 | `el-date-picker`、`el-time-picker`、`el-time-select` | 多个未同步的原生文本框 |
| 多文件或带进度的文件流程 | `el-upload` | 隐藏原生文件 input 加自制列表 |
| 结构化列表 | `el-table`；层级列表用 `el-tree` | 用普通表格模拟选择、懒加载和展开 |

## 表单与校验

- 将 `el-form` 的 `model` 与表单状态绑定；每个需要校验、重置或定位的 `el-form-item` 都提供对应的 `prop`。
- 提交前等待表单校验完成。自定义校验器必须在所有分支调用回调或完成返回的 Promise。
- 需要数值校验时，在输入绑定上使用 `.number`；不希望单字段 Enter 触发表单提交时，在表单上阻止原生 submit。
- 只在确实由外部流程驱动校验时禁用组件自身的校验事件；重置、清理和局部校验都以已定义的 `prop` 为边界。
- 单个控件会继承表单项标签关联。一个表单项内有多个控件时，为每个控件提供独立可访问标签。
- 动态修改 `rules` 可能按目标版本的 `validate-on-rule-change` 行为触发整表单重校验；不要在每次输入时重建规则对象。动态字段挂载或卸载后，先让 model、prop 和规则稳定，再主动校验需要的字段。
- `resetFields()` 依赖组件记录的初始字段值。异步加载编辑数据后，先核对目标版本支持的初始值设置方式；不要假定后续替换 model 会自动成为新的重置基线。

### 标准表单模式

让 `model`、`rules` 和每个 `prop` 使用同一数据路径。提交前调用 Form expose；校验失败时保持原有输入和焦点，不要清空表单。

```vue
<script setup>
import { reactive, ref } from 'vue'

const formRef = ref()
const model = reactive({ title: '', ownerId: null })
const rules = {
  title: [{ required: true, trigger: 'blur' }],
  ownerId: [{ required: true, trigger: 'change' }],
}

async function submit() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }
  // 将已校验数据交给所属功能的数据流。
}

function reset() {
  formRef.value.resetFields()
}
</script>

<template>
  <el-form ref="formRef" :model="model" :rules="rules" @submit.prevent="submit">
    <el-form-item :label="titleLabel" prop="title">
      <el-input v-model="model.title" />
    </el-form-item>
    <el-form-item :label="ownerLabel" prop="ownerId">
      <el-select v-model="model.ownerId">
        <el-option v-for="owner in owners" :key="owner.id" :label="owner.name" :value="owner.id" />
      </el-select>
    </el-form-item>
    <el-button native-type="submit">{{ submitLabel }}</el-button>
    <el-button @click="reset">{{ resetLabel }}</el-button>
  </el-form>
</template>
```

将示例中的标签、选项和提交流程替换为应用自身状态与翻译；不要在可复用展示组件内发起提交请求。

## 输入、选择与日期时间

- 无可见标签的输入、选择、开关和单选/复选组使用 `aria-label`，不要把已弃用的 `label` 当作值或标签替代品。
- 选择对象值时提供稳定的 `value-key`；远程选择同时配置可筛选、远程方法和稳定的选项 key。允许创建选项时也必须启用筛选。
- 复选框与单选框的值使用 `value`。开关状态必须与 `active-value` / `inactive-value` 的类型一致；变更前钩子必须显式允许才继续。
- `format` 只控制日期时间显示，`value-format` 控制绑定值。未指定 `value-format` 时按 Date 值处理；范围选择值按两个元素的数组处理。

### 远程选择与日期模型

```vue
<el-select
  v-model="model.ownerId"
  filterable
  remote
  :remote-method="searchOwners"
  :loading="isSearchingOwners"
  :placeholder="ownerPlaceholder"
>
  <el-option v-for="owner in owners" :key="owner.id" :label="owner.name" :value="owner.id" />
</el-select>

<el-date-picker
  v-model="model.publishRange"
  type="daterange"
  value-format="YYYY-MM-DD"
  :start-placeholder="startLabel"
  :end-placeholder="endLabel"
/>
```

- remote 方法只更新建议数据和 loading 状态；请求的取消、竞态和错误处理由所属数据流负责。
- 对连续输入做节流或防抖；空查询按产品规则清空候选或恢复默认项。为每次请求保留标识或取消前一请求，避免较晚返回的旧结果覆盖新关键词。
- 选择值与 `el-option` 的 `value` 保持同一类型。将 ID 转换、空值语义和接口参数转换放在数据边界，不要让模板隐式转换。
- 若模型应保存 Date，省略 `value-format`；若模型应保存字符串，明确写 `value-format` 并在服务端约定同一格式。

## 上传

- 使用默认上传流时提供 `action`；由应用接管请求时明确实现对应请求行为。
- 应用拥有文件状态时受控绑定 `file-list`。手动上传使用 `auto-upload=false` 后再显式提交。
- `before-upload` 或 `before-remove` 返回 false 或拒绝时应终止相应操作；用 `limit` 与超限处理共同实现用户可见的数量限制。
- `accept` 只影响文件选择器，不是安全边界；在服务端重新校验类型、大小、内容和权限。

### 受控上传模式

```vue
<el-upload
  v-model:file-list="fileList"
  :http-request="uploadAsset"
  :before-upload="validateFile"
  :limit="5"
  @exceed="handleExceed"
>
  <el-button>{{ chooseFilesLabel }}</el-button>
</el-upload>
```

当应用接管请求时，让 `uploadAsset` 遵守当前 API/composable 的错误、进度和取消约定。需要先校验整个表单再上传时设置 `auto-upload="false"`，并且仅在 `await formRef.validate()` 成功后调用 Upload expose 的 `submit()`。

- 由应用拥有 `fileList` 时，清空、移除和恢复操作首先更新该状态，再按目标版本调用组件 expose。不要在 `before-upload` 内调用 `clearFiles()`。
- 编辑区域关闭、路由离开或用户取消时，决定正在进行的上传是继续后台完成还是通过目标版本的 `abort()` expose 取消；不要留下无所有者的 loading 或回调。

## 表格、分页与树

- 树形或懒加载表格、以及需要保留选择状态的表格，使用稳定的 `row-key`。
- 服务端排序使用自定义排序流并从排序事件请求数据；需要区分筛选列时设置稳定的列 key。
- 分页必须提供 `total` 或 `page-count`。应用控制页码或页大小时，双向同步状态及其更新事件，优先使用受控绑定而非旧事件组合。
- 只有在测量证明普通表格不足时使用仍属 beta 的 Table V2；仍需在应用层完成筛选、分页和稳定尺寸管理。
- 树的 `node-key` 全局唯一；过滤提供节点过滤函数，懒加载完整处理 resolve/reject。TreeSelect 使用非默认值字段时同样需要稳定节点 key，且不把对象作为选择值。

### 表格与服务端分页

```vue
<el-table :data="records" row-key="id" @selection-change="handleSelectionChange">
  <el-table-column type="selection" width="48" />
  <el-table-column prop="title" :label="titleLabel" />
  <el-table-column :label="actionsLabel" fixed="right">
    <template #default="{ row }">
      <el-button link type="primary" @click="edit(row)">{{ editLabel }}</el-button>
    </template>
  </el-table-column>
</el-table>

<el-pagination
  v-model:current-page="query.page"
  v-model:page-size="query.pageSize"
  :total="total"
  @current-change="loadPage"
  @size-change="changePageSize"
/>
```

- `loadPage` 使用当前受控查询状态；页大小改变时通常先将页码重置为第一页，再请求一次数据。
- 筛选或排序条件改变时同样先重置页码；为请求保留查询版本或取消旧请求，避免旧响应回写到新条件的列表。
- 将列表 loading 绑定到 `el-table` 或其明确的内容容器。使用受控 Pagination 事件加载数据时，不要再用独立 watcher 对同一页码变化重复请求。
- 跨页保留选择项时，以稳定 `row-key` 和应用拥有的 ID 集合为准；启用组件的保留选择能力前先核对目标版本的具体语义。
- 排序、筛选、选中项和展开项使用稳定 ID 映射到应用状态。不要把可见行下标作为业务主键。
- 大数据量先在服务端分页、排序和筛选；只有在已测量普通 Table 不足时评估 Table V2。

## 直接官方页面

| 组件组 | 官方资料 |
| --- | --- |
| 表单与基础输入 | [Form](https://element-plus.org/en-US/component/form) / [Input](https://element-plus.org/en-US/component/input) / [Input Number](https://element-plus.org/en-US/component/input-number) |
| 选择与时间 | [Select](https://element-plus.org/en-US/component/select) / [Autocomplete](https://element-plus.org/en-US/component/autocomplete) / [Cascader](https://element-plus.org/en-US/component/cascader) / [Date Picker](https://element-plus.org/en-US/component/date-picker) |
| 上传与数据 | [Upload](https://element-plus.org/en-US/component/upload) / [Table](https://element-plus.org/en-US/component/table) / [Pagination](https://element-plus.org/en-US/component/pagination) / [Tree](https://element-plus.org/en-US/component/tree) |

## 版本敏感项

每次核对表单 exposes、校验返回/错误语义、选择器空值与清除语义、日期时间模型类型、Upload 自定义请求参数、Table V2 列定义和树的 exposes。凡是标有版本引入、弃用或 beta 的接口都不得跨版本照搬。
