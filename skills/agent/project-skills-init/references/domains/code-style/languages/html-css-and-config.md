# HTML、CSS 与配置格式

读入时机：写或改 HTML 模板、CSS 样式表、JSON 与 YAML 配置、Markdown 文档，核对缩进、命名、语义结构、注释与排版，或排查解析失败、样式覆盖与格式检查不通过时。

> 来源基线：WHATWG/W3C/RFC 8259/YAML 1.2.2/CommonMark（L1，仅语义或语法）；Google HTML/CSS（L3）；Prettier/stylelint（L4）。未直验：五个规范页与工具版本。

## 适用范围

覆盖 HTML 与 CSS 的排版、命名、语义结构、注释、引入方式与校验，JSON、YAML、Markdown 的排版、命名、写法与解析约束，以及 Prettier、stylelint、html-validate、yamllint、markdownlint 与 EditorConfig 的分工，只写格式写法与工具入口，不写设计系统、配置治理与文档内容。

- 设计令牌、主题映射、CSS 层叠与 `@layer` 层序、第三方样式覆盖归 [../../frontend/styles-and-tokens.md](../../frontend/styles-and-tokens.md)，本册不重写。
- 可访问性验收、对比度、焦点与键盘、目标尺寸与响应式断点归 [../../frontend/accessibility-and-responsive.md](../../frontend/accessibility-and-responsive.md)。
- Markdown 的读者、事实源、README 与 ADR 分工、信息架构归 [../../docs/index.md](../../docs/index.md)；本册只写 Markdown 语法与排版。
- 配置取值、环境划分、启动校验与密钥归 [../../operations/config-and-secrets.md](../../operations/config-and-secrets.md)；本册只写格式与解析约束。
- 文件与目录位置归 [../../structure/index.md](../../structure/index.md)；格式化与 lint 的推进节奏归 [../tooling-and-gates.md](../tooling-and-gates.md)。

## 版本与来源

| 规范 | 层级 | 版本或状态 | 覆盖范围 | 来源 |
|---|---|---|---|---|
| WHATWG HTML Living Standard | L1 | 持续更新的 Living Standard | HTML 语义、解析与错误恢复 | https://html.spec.whatwg.org/ |
| W3C CSS 分模块规范 | L1 | 按模块分别发布 | CSS 语法、属性语义、层叠与选择器 | https://www.w3.org/Style/CSS/ |
| Google HTML/CSS Style Guide | L3 | 滚动更新 | HTML 与 CSS 的缩进、大小写、引号与命名建议 | https://google.github.io/styleguide/htmlcssguide.html |
| RFC 8259 | L1 | 现行，取代 RFC 7159 | JSON 语法与编码 | https://www.rfc-editor.org/rfc/rfc8259 |
| YAML 1.2.2 | L1 | 现行规范 | YAML 语法与类型解析 | https://yaml.org/spec/1.2.2/ |
| CommonMark Spec | L1 | 0.31.x 系列 | Markdown 语法 | https://spec.commonmark.org/ |
| EditorConfig | L4（工具） | 以官网为准 | 编辑器侧缩进、行尾与字符集 | https://editorconfig.org/ |
| Prettier | L4（工具） | 以 Releases 为准 | HTML、CSS、JSON、YAML、Markdown 格式化 | https://prettier.io/ |
| stylelint | L4（工具） | 以 Releases 为准 | CSS 规则检查 | https://stylelint.io/ |
| html-validate | L4（工具） | 以 Releases 为准 | HTML 结构与规则校验 | https://html-validate.org/ |
| yamllint | L4（工具） | 以 Releases 为准 | YAML 排版与语法检查 | https://yamllint.readthedocs.io/ |
| markdownlint | L4（工具） | 以 Releases 为准 | Markdown 结构检查 | https://github.com/DavidAnson/markdownlint |

HTML、CSS、JSON、YAML 与 Markdown 的约束性质分四类：语义标准、风格建议、仅语法、语法加类型解析。写规则前先分清哪一层能约束到哪一步：

- HTML 的语义由 WHATWG Living Standard 定义，风格只由 Google 的 L3 文档给出，后者是建议而非官方标准。
- CSS 的语义由 W3C 分模块规范定义，Google 只补排版与命名建议；层叠属于规范内容，样式分层属于工程约定。
- JSON 由 RFC 8259 定义，标准只约束语法，不含风格；注释、尾随逗号与重复键都不成立。
- YAML 由 1.2.2 定义语法与类型解析，键序与缩进风格没有标准依据。
- Markdown 由 CommonMark 定义语法，标题层级、摘要与目录属可访问性与文档惯例，不是语法要求。

这几类格式都没有官方风格规范。项目写入规则时，HTML 与 CSS 引 Google 的 L3 并标为建议，JSON、YAML 与 Markdown 引语法标准并标为语法约束，其余细则写工具的配置入口。

## 格式与排版

| 对象 | 规则 |
|---|---|
| HTML 缩进 | 每级 2 个空格，禁用 Tab |
| HTML 大小写 | 标签名、属性名与属性值全小写，文本内容除外 |
| HTML 引号 | 属性值用双引号，不用单引号或无引号 |
| HTML 行尾 | 删除行尾空白，文件末尾保留换行 |
| CSS 缩进 | 每级 2 个空格，禁用 Tab |
| CSS 声明 | 每条声明独占一行并以分号结尾，最后一条也写分号 |
| CSS 标点 | 属性名后的冒号加一个空格，选择器与左花括号之间一个空格 |
| CSS 选择器 | 多个选择器每个独占一行 |
| CSS 顺序 | 声明按定位、盒模型、排版、视觉、动画排列（推荐） |
| CSS 颜色 | 十六进制用小写，可缩写时缩写为 `#fff` |
| JSON | 缩进 2 空格，键与值之间为 `": "`，数组元素换行缩进 |
| YAML | 缩进 2 空格，禁用 Tab，列表项写作 `- `，键后冒号加空格 |
| Markdown | 围栏代码块标注语言，表格用管道对齐，列表续行与首行内容对齐 |
| EditorConfig | 只写缩进、行尾、字符集与末尾换行，不写语义规则 |

- 省略多余的 `type`：`<link rel="stylesheet">` 与 `<script>` 不再写 `type="text/css"`、`type="text/javascript"`；`type="module"` 表达模块语义，保留。
- 可选闭合标签（`<li>`、`<p>`）是否省略全库统一，同一文件内不混用两种写法。
- 长属性列表在列宽处换行，每行一个属性，标点与缩进按换行后的层级重排。
- CSS 规则块之间用空行分隔，同一块内的声明之间不夹空行；嵌套写法按所用预处理器或原生嵌套的层级缩进。
- Markdown 行尾两个空格表示强制换行，`*.md` 在 EditorConfig 中关闭尾随空白清理，否则换行语义被格式化工具吃掉。
- JSON 数字不接受前导零，也不接受 `NaN` 与 `Infinity` 字面量，这三类写法在严格解析器中直接失败。
- YAML 块标量用 `|` 保留换行、用 `>` 折叠换行，两者不混写；需要精确字符串时加引号。

## 命名

| 对象 | 规则 | 示例 |
|---|---|---|
| HTML class | kebab-case，语义化，不用表现性名称 | `order-list` |
| class 分隔符 | 只用连字符，不用下划线或驼峰 | `error-status` |
| HTML id | kebab-case 且含连字符，只用于锚点、`label for` 与脚本定位 | `user-profile` |
| CSS 自定义属性 | `--` 前缀加 kebab-case | `--color-bg-surface` |
| 样式文件 | kebab-case，与组件或页面同名 | `order-list.css` |
| JSON 键 | 全库统一 camelCase 或 snake_case，不混用 | `createdAt` 或 `created_at` |
| YAML 键 | 与所用工具链一致，同一文件内不混用两种风格 | `log_level` |
| Markdown 文件 | kebab-case | `code-style-guide.md` |

- `id` 含连字符来自 Google 的建议，目的是避免 `id="userProfile"` 被浏览器暴露为 `window` 上的同名属性，与脚本变量冲突；带连字符的标识不是合法 JS 标识符，不会被挂上去。
- 表现性类名（`.red`、`.mt-20`）只在工具类体系内使用，业务样式用语义名。
- BEM 的 `block__element--modifier` 是可选的社区惯例，不是标准；采用时全库一致，不与其他拼法混用。
- CSS 自定义属性的三层划分与主题映射归 [../../frontend/styles-and-tokens.md](../../frontend/styles-and-tokens.md)，本册只约束书写形态。
- 环境变量用大写加下划线，键名、单位与取值规则归 [../../operations/config-and-secrets.md](../../operations/config-and-secrets.md)。

## 结构与设计

- 结构用语义标签（`<nav>`、`<main>`、`<article>`、`<button>`），不用多层 `<div>` 模拟语义。
- 交互元素用原生控件，不用 `<div onclick>`；原生元素自带键盘与焦点行为，替代写法需要逐项补齐。
- 文档首行写 `<!DOCTYPE html>`，根元素声明 `lang`，语言值与文本实际语言一致。
- 图片必须有 `alt`，装饰性图片写 `alt=""`；替代文本属结构要求，对比度与焦点可见性归可访问性分册。
- 表单控件与 `label` 关联，错误提示与控件通过属性关联，不用占位符顶替标签。
- 禁止行内 `style`；确需按运行期数据计算样式时，把静态部分落回样式表，并在代码处说明计算来源。
- CSS 选择器保持低位特异性，禁止用 `id` 写样式，`!important` 不用于日常层级冲突；层叠与层序的裁决归 frontend 分册。
- JSON 与 YAML 的结构变化同步更新 schema 或消费方类型定义，不用字段名承载说明性文字。
- YAML 跨文件复用改用模板或构建期合并，不在多个文件里维护同一段锚点与别名。
- Markdown 文档开头给一句话摘要，长文档给目录；这两条属文档惯例，不来自 CommonMark。

## 注释与文档

- HTML 用 `<!-- -->` 标注区块用途，不注释掉废弃代码，历史交给版本控制。
- CSS 用 `/* */`，说明取舍原因与约束条件，不复述属性名。
- JSON 不允许注释，RFC 8259 只定义语法；需要说明时改用独立 README，或消费方明确约定的 `_comment` 字段。
- JSONC 与 JSON5 的扩展语法只在消费方确认支持时使用，生产接口与公共契约按严格 JSON 输出。
- YAML 用 `#`，置于被说明键的上一行；行内注释与值之间留两个空格。
- 配置项注释写单位、取值范围与默认值，注释不记录具体取值与密钥，治理归 operations 分册。
- Markdown 的代码围栏标注语言，供高亮与 lint 使用；没有语言时写 `text`，不留空围栏。
- 注释与文档不同步视为缺陷，改行为时同批改注释。

## 引用与模块

| 对象 | 规则 |
|---|---|
| CSS 引入 | 用 `<link rel="stylesheet">` 从入口引入，引入位置与层序服从 frontend 分册 |
| 脚本加载 | 用 `<script src>` 配 `defer`，模块脚本用 `type="module"` |
| 资源路径 | 站点内用相对路径或站点根路径，绝对 URL 只用于外部 CDN |
| 样式表复用 | `@import` 的位置与层的归属见 [../../frontend/styles-and-tokens.md](../../frontend/styles-and-tokens.md)，本册不重写 |
| JSON 复用 | 用 `$ref` 或构建期合并，不在运行期拼接字符串 |
| Markdown 链接 | 用相对路径，跨目录链接在提交前确认可达 |

- `defer` 让脚本在文档解析完成后按顺序执行；只有不依赖 DOM 且允许乱序的统计脚本才用 `async`。
- 静态资源加内容哈希并配长缓存，产物与缓存策略归 [../../operations/index.md](../../operations/index.md)。
- 第三方样式的层归属按 frontend 分册处理，本册只要求引入语句集中在入口，不散落在业务样式里。

## 文件组织

| 对象 | 位置（推荐） | 约束 |
|---|---|---|
| 页面与模板 | 按功能域就近 | 一个模板一个入口文件 |
| 样式表 | `styles/tokens`、`styles/base`、`styles/components` | 分层与层名归 frontend 分册 |
| 配置文件 | 仓库根或 `config/` | 按能力拆分，不按环境复制整份 |
| 文档 | `docs/`，配图放 `docs/images/` | 用相对路径引用 |
| 生成物 | 构建输出目录 | 不入库 |

- 文件名 kebab-case，扩展名与内容一致；压缩或生成的 `.min.css` 与源码样式表不并列入库。
- 配置目录、模板与示例文件的物理位置归 [../../structure/index.md](../../structure/index.md)；本册只写文件命名与相对引用。
- 文档站目录、源与产物的分离归 [../../structure/index.md](../../structure/index.md)；文档内容与同步归 [../../docs/index.md](../../docs/index.md)。

## 校验与错误

| 格式 | 失败条件 | 检查入口 |
|---|---|---|
| HTML | 未闭合标签、非法嵌套、重复 `id`、图片缺 `alt` | html-validate 或 W3C 校验器 |
| CSS | 未知属性、非法值、语法错误、重复声明 | stylelint |
| JSON | 注释、尾随逗号、重复键、单引号、前导零数字 | 严格解析器 |
| YAML | Tab 缩进、重复键、类型歧义、未闭合引号 | yamllint 加解析器 |
| Markdown | 围栏未闭合、标题跳级、表格列数不符 | markdownlint |

- 浏览器对 HTML 与 CSS 的容错极强，写错的选择器与未闭合标签往往静默丢弃，运行期看不到报错，校验必须前置到 CI。
- JSON 的编码为 UTF-8 且不带 BOM；带 BOM 的文件在部分解析器中直接失败，输出端也不得添加 BOM。
- 对象内的键名唯一；重复键在标准中属于应避免的情况，各实现行为不一致，一律按禁止处理。
- YAML 的歧义值一律加引号：`NO`、`yes`、`on`、`1.10`、`08:30`、`007`；部分实现按 1.1 处理，会把国家代码读成布尔值、把版本号读成数字、把时间读成六十进制数。
- 配置结构的 schema 校验与启动即失败归 operations 分册，本册只要求格式层可解析。

## 检查与测试

| 工具 | 职责 | 入口 |
|---|---|---|
| Prettier | HTML、CSS、JSON、YAML、Markdown 统一格式化 | `prettier --check .` |
| stylelint | CSS 规则与语法 | `stylelint "**/*.css"` |
| html-validate | HTML 结构与规则 | `html-validate "**/*.html"` |
| yamllint | YAML 排版与语法 | `yamllint .` |
| markdownlint | Markdown 结构 | `markdownlint-cli2 "**/*.md"` |
| EditorConfig | 编辑器侧缩进、行尾与字符集 | 编辑器与 CI 各自读取 |

- EditorConfig 与 Prettier 分工不同：前者让编辑器在输入时符合缩进与行尾，后者在提交前统一格式；只有 Prettier 时，编辑过程仍会产生大量无意义 diff。
- 格式化与 lint 的严重级别、存量棘轮与失败处理归 [../tooling-and-gates.md](../tooling-and-gates.md)，本册只列命令入口。
- 可访问性自动检查（axe-core、Lighthouse）与视觉回归、截图基线归 [../../testing/index.md](../../testing/index.md) 与 frontend 可访问性分册。
- 门禁只在 CI 跑而不在本地跑时，提交前用同一命令自检，避免格式往返。

## 依赖与工具链

- 工具版本以各自 Releases 为准，配置里固定主版本，升级与配置改动同批提交。
- 共享配置只保留一份基线，包级配置显式继承并只写差异；配置归属与继承的规则见 [../tooling-and-gates.md](../tooling-and-gates.md)。
- Prettier 的插件与解析器跟随工具版本，Markdown 与 YAML 的格式化范围由配置中的文件匹配决定。
- stylelint 继承共享配置（如 `stylelint-config-standard`），项目只追加与业务相关的规则。
- html-validate 与 markdownlint 的规则集按项目证据启用，不照搬默认全集。
- 编辑器插件不替代 CI；插件与项目版本不一致时，以 CI 结果为准。
- 工具经项目依赖清单安装，不在仓库内提交可执行文件或下载缓存。

## 常见反模式

| 反模式 | 问题 | 改法 |
|---|---|---|
| `<div>` 套 `<div>`（div soup） | 无结构语义，读屏与抓取都难定位 | 换成语义标签 |
| 行内 `style` | 无法复用，覆盖关系不可预测 | class 加样式表 |
| 用 `id` 写样式 | 特异性过高，样式无法复用 | 改用 class |
| `!important` 解决层级冲突 | 权重战争，覆盖成本持续上升 | 用层序与低特异性选择器 |
| `<div onclick>` | 无键盘可达性，无原生语义 | 用 `<button>` 或 `<a>` |
| JSON 里写注释 | 严格解析器报错，契约不可解析 | 独立 README 或 `_comment` 字段 |
| YAML 用 Tab 缩进 | 解析直接失败 | 2 空格 |
| YAML 歧义值不加引号 | 类型被误判，`NO` 读成布尔值 | 加引号并补用例 |
| 表现性类名进业务样式 | 改设计即改类名 | 语义化命名，工具类单独成层 |
| Markdown 标题跳级 | 目录与读屏层级错乱 | 逐级递增 |
| 围栏代码块不标语言 | 无高亮，lint 无法判断内容 | 标注语言 |
| 图片缺 `alt` | 读屏拿不到替代文本 | 必有 `alt` |

## 与其他格式的差异

| 维度 | HTML、CSS 与配置文档 | 与编程语言的差别 |
|---|---|---|
| 缩进 | 2 空格，HTML 与 CSS 一致 | 多数后端语言按 4 空格，与前端约定不同 |
| 命名 | 类与 id 用 kebab-case | 多数编程语言不用连字符，JS 中 `-` 是减号 |
| 注释 | HTML 与 CSS 有，JSON 没有 | 注释能力由语法标准决定，不能自创 |
| 类型 | CSS 值与 YAML 标量有隐式类型 | YAML 的隐式类型是误判高发区 |
| 复用 | 无函数与导入系统，靠链接、包含与构建合并 | 不能按模块导入的思路组织 |
| 错误 | 解析器容错强，错误往往静默 | 缺少运行期异常可供定位 |
| 执行 | 声明式，没有控制流 | 调试依赖浏览器工具与校验器 |

## 项目化示例

场景（示意）：订单列表页新增可折叠的筛选区，配套一份服务配置与一篇使用说明。

- HTML：`<section class="order-filter">` 包住标题与控件，折叠按钮用 `<button type="button" aria-expanded="false">`，图标图片写 `alt=""`，脚本从入口以 `defer` 引入。
- CSS：样式写进 `styles/components/order-filter.css`，每条声明独立成行并以分号结尾，颜色引用语义令牌，十六进制值只在令牌文件中出现；折叠态依赖状态属性选择器，不新增行内 `style`。
- 配置：`config/base.yaml` 增加筛选值上限，键名带单位，版本号与枚举加引号，注释写取值范围；结构、默认值与 schema 校验归 operations 分册。
- 文档：`docs/order-filter.md` 用一句话摘要开头，标题逐级递增，命令示例标注语言，图片放 `docs/images/` 并相对引用。
- 校验：提交前依次跑 `prettier --check`、`stylelint`、`html-validate`、`yamllint` 与 `markdownlint-cli2`，CI 用同一组命令。
- 越界项：折叠交互的键盘与读屏验收归可访问性分册，筛选值的环境差异归 operations 分册。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `id="userProfile"` 且用作样式钩子 | 暴露为 `window.userProfile`，与脚本变量冲突 | 改为 `id="user-profile"`，样式钩子换 class |
| 内联 `style` 与样式表混写 | 覆盖关系不可预测，改版漏改一处 | 全部落样式表，按层引入 |
| CSS 最后一条声明漏分号 | 追加声明时语法被吞，样式整块失效 | 每条声明都写分号 |
| JSON 残留尾随逗号 | 严格解析器整体失败 | 交给 Prettier 收口 |
| `country: NO` 未加引号 | 被部分解析器读成布尔值 | 写 `country: "NO"` |
| Markdown 从 `#` 直跳 `###` | 目录与读屏层级断裂 | 补 `##` 或调整层级 |
| 表格行多一列 | 渲染错位，lint 报列数不符 | 对齐表头列数 |
| 未闭合的围栏代码块 | 其余内容被当成代码 | 成对闭合，并让 markdownlint 拦截 |

## 核对清单

- [ ] HTML 缩进 2 空格，标签、属性与属性值全小写，属性值用双引号
- [ ] 未写多余的 `type`，脚本用 `defer` 或 `type="module"`
- [ ] 结构用语义标签与原生控件，无行内 `style`，图片有 `alt`
- [ ] class 与 id 为 kebab-case，id 含连字符且只用于锚点、`label for` 与脚本定位
- [ ] CSS 每条声明独占一行并以分号结尾，冒号后空格，多选择器分行
- [ ] 十六进制颜色小写，可缩写时缩写
- [ ] `@import`、层序、令牌与主题的归属服从 frontend 分册，本册无重复定义
- [ ] JSON 为 2 空格缩进、UTF-8 无 BOM，无注释、无尾随逗号、无重复键
- [ ] YAML 用 2 空格与 `- ` 列表写法，无 Tab，歧义值已加引号
- [ ] Markdown 围栏标注语言，表格列数对齐，标题逐级递增
- [ ] EditorConfig 只含缩进、行尾与字符集，未混入语义规则
- [ ] 五个格式工具与 EditorConfig 在 CI 可运行，版本以 Releases 核对

## 边界与指针

- 设计令牌、主题映射、CSS 层叠与 `@layer` 层序、第三方样式覆盖归 [../../frontend/styles-and-tokens.md](../../frontend/styles-and-tokens.md)；本册只写书写形态与引入位置。
- 可访问性验收、对比度、焦点与键盘、目标尺寸与响应式断点归 [../../frontend/accessibility-and-responsive.md](../../frontend/accessibility-and-responsive.md)。
- Markdown 的读者、事实源、README 与 ADR 分工、文档站与同步归 [../../docs/index.md](../../docs/index.md)；本册只写 Markdown 语法与排版。
- 配置取值、环境划分、启动校验与密钥归 [../../operations/config-and-secrets.md](../../operations/config-and-secrets.md)；本册只写格式与解析约束。
- 文件与目录位置、模板与配置文件的物理归属见 [../../structure/index.md](../../structure/index.md)。
- 可访问性自动检查、视觉回归与截图基线归 [../../testing/index.md](../../testing/index.md)。
- 通用排版、行宽与尾随空白归 [../formatting-and-layout.md](../formatting-and-layout.md)；通用命名与可见性归 [naming-and-visibility.md](../naming-and-visibility.md)。
- 注释、文档与标记归 [comments-and-markers.md](../comments-and-markers.md)；导入、模块与文件组织归 [modules-and-files.md](../modules-and-files.md)；工具门禁归 [tooling-and-gates.md](../tooling-and-gates.md)。
- 语言对照与选读顺序见 [index.md](index.md)，本册不复制索引表。

## 落地参考（核验日期 2026-12-06）

- Google HTML/CSS Style Guide：2 空格、全小写、双引号、class 连字符、id 含连字符、省略 `type`、分号与声明顺序、十六进制小写。https://google.github.io/styleguide/htmlcssguide.html
- WHATWG HTML Living Standard：语义元素、可选闭合标签与解析容错。https://html.spec.whatwg.org/
- W3C CSS 分模块规范：语法、属性定义与层叠。https://www.w3.org/Style/CSS/
- RFC 8259：JSON 语法、UTF-8 编码要求与重复键处理。https://www.rfc-editor.org/rfc/rfc8259
- YAML 1.2.2：缩进、块标量、锚点与类型解析。https://yaml.org/spec/1.2.2/
- CommonMark Spec：语法范围，不含标题层级与目录要求。https://spec.commonmark.org/
- EditorConfig：`root`、缩进、行尾与字符集键。https://editorconfig.org/
- Prettier：格式化范围与默认值。https://prettier.io/
- stylelint：规则集与共享配置。https://stylelint.io/
- html-validate：HTML 规则与预设。https://html-validate.org/
- yamllint：YAML 规则与预设。https://yamllint.readthedocs.io/
- markdownlint：Markdown 规则与默认行为。https://github.com/DavidAnson/markdownlint
- 版本状态：Google 风格指南与 WHATWG Living Standard 持续更新，W3C CSS 按模块发布，工具版本以 Releases 为准。
- 未直验：WHATWG、W3C、RFC 8259、YAML 1.2.2 与 CommonMark 页面按来源汇总稿引用，条款细节未逐页复核；Google 风格指南的相关条目已直验。
