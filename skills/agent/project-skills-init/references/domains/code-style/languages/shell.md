# Shell 与 Bash

读入时机：写或改 `bash`、`sh` 脚本、CI 步骤、容器入口或构建脚本，核对 shebang 与语法基线、ShellCheck 豁免、退出码与失败路径时；排查引号与分词、`set -e` 失效、后台进程未收口或库文件被误当作命令运行时。

> 来源基线：Google Shell Style（L3）；ShellCheck（L4）；POSIX.1（L1，仅 sh）。未直验：ShellCheck/shfmt/bats 版本与 POSIX 条文。

## 适用范围

覆盖解释器与语法基线、是否该用 Shell 的判定、shfmt 与 ShellCheck 入口、缩进与续行、命名与文件类型、函数与 `main` 结构、引号与展开、错误处理与退出码、后台进程与信号、依赖与配置、日志、bats 测试与跨平台方言陷阱，只写脚本内写法与工具入口。

- 脚本归属、目录布局、构建产物与是否保留脚本的判断归 [../../structure/index.md](../../structure/index.md)，本册不复制目录树。
- 调度、执行权限、密钥注入与日志采集归 [../../operations/index.md](../../operations/index.md)；测试分层、覆盖率与门禁归 [../../testing/index.md](../../testing/index.md)。
- 通用缩进来源与格式化提交归 [../formatting-and-layout.md](../formatting-and-layout.md)，命名总则归 [../naming-and-visibility.md](../naming-and-visibility.md)，注释与标记归 [../comments-and-markers.md](../comments-and-markers.md)。
- 数据结构与接口取舍归 [../types-and-design.md](../types-and-design.md)，文件组织与加载顺序归 [../modules-and-files.md](../modules-and-files.md)，错误分类与并发归 [../errors-and-concurrency.md](../errors-and-concurrency.md)，工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)。
- 语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 解释器 | `bash` 4 及以上（推荐），shebang 用 `#!/usr/bin/env bash` | 需要数组、关联数组或 `pipefail` | `#!` 行、CI 镜像、容器基础层 | 「脚本按 bash 4 以上运行」 |
| 语法基线 | `bash` 脚本写 bash 语法，`sh` 脚本只写 POSIX（必须） | 交付到不同发行版或精简镜像 | shebang、`sh -n` 步骤、镜像基础层 | 「`sh` 脚本不写 bash 专有语法」 |
| POSIX 范围 | POSIX 只约束 `sh`（必须） | 声称可移植的脚本 | 目标系统、维护方声明 | 「POSIX 条款只用于 `sh` 脚本」 |
| formatter | shfmt 统一格式化（推荐） | 所有脚本 | `.editorconfig`、CI 步骤 | 「shfmt 缩进 2 空格并启用 `-ci`」 |
| 静态检查 | ShellCheck 零告警（必须） | 所有脚本 | CI 步骤、行内豁免注释 | 「ShellCheck 全量通过，豁免写原因」 |
| 语法兜底 | `bash -n` 或 `sh -n`（可选） | 无 ShellCheck 的环境 | 本地钩子、编辑器任务 | 「提交前做一次语法检查」 |
| 测试 | bats-core（推荐） | 有分支与失败路径 | `*.bats`、CI 步骤 | 「核心脚本用 bats 覆盖」 |
| CI 入口 | 格式化检查、静态检查、测试串行（必须） | 有 CI | workflow 步骤与缓存 | 「三项依次执行，失败即停」 |

- 三个依据层级不同：Google Shell Style Guide 是 L3 项目规范，给写法、命名与适用边界；ShellCheck 是 L4 工具默认值，给可机械判定的陷阱；POSIX 是 L1 语言规范，只约束 `sh` 的语义。四层来源的判定与冲突处理归 [../standards-and-sources.md](../standards-and-sources.md)。
- `bash` 与 `sh` 是两种语言：`[[ ]]`、数组、`local`、`pipefail` 都不是 POSIX；Debian 系的 `/bin/sh` 常指向 dash，BusyBox 镜像更精简，`#!/bin/sh` 配 bash 语法会在启动时直接失败（惯例）。
- shfmt 与 ShellCheck 覆盖范围不同：shfmt 只改空白、换行与重定向空格，ShellCheck 报引用、分词、可移植性与易错构造；两项都跑，不用其中一项代替另一项。
- 工具版本在 CI 固定（推荐）：本机与 CI 的 shfmt 版本不同会产生格式化差异，ShellCheck 升级会新增告警，两者都会让门禁结果不可复现。
- 描述具体参数、规则名与版本时以项目 CI 实际命令为准；本册不写死工具版本号。

## 格式与排版

- 每级缩进 2 个空格，禁止 Tab（L3 项目规范）；`.editorconfig` 写 `indent_style = space` 与 `indent_size = 2`，编辑器与 CI 共用一套。
- `then`、`do` 与 `if`、`for` 同行，`fi`、`done` 独占一行；缩进交给 shfmt 固化，评审不讨论空格数。
- 管道换行时 `|` 置于行尾或行首，全仓择一；续行用反斜杠，续行缩进与首行对齐。
- 不用分号串联多条语句，`then` 前的分号与 `case` 分支的 `;;` 除外。
- 文件以单个 LF 结尾、无尾随空白、UTF-8 无 BOM；多行文本用 heredoc，需要剥离缩进时用 `<<-`，注意它只剥 Tab 不剥空格。
- 行宽不设硬上限，具体阈值属经验值（非标准）；嵌套 `case`、长 `||` 链、heredoc 超过三屏时拆函数，不压缩成一行。
- 格式差异单独提交，不与逻辑改动混在一起；shfmt 输出与手写格式冲突时以工具输出为准。
- 命令链用 `&&` 与 `||` 表达依赖关系，每个条件独占一行；混用 `&&`、`||` 与 `!` 时拆成 `if` 或加显式分组，不依赖运算符优先级。
- 缩进值与格式化提交的跨语言约定归 [../formatting-and-layout.md](../formatting-and-layout.md)。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 函数 | 小写加下划线，动词开头 | `load_config`、`rotate_logs` |
| 变量 | 小写加下划线 | `retry_count`、`config_path` |
| 常量与环境变量 | 大写加下划线，常量加 `readonly` | `MAX_RETRY`、`LOG_LEVEL` |
| 可执行脚本 | 小写加下划线，可无扩展名 | `deploy`、`rotate_logs.sh` |
| 库文件 | 必须 `.sh` 扩展名 | `lib/log.sh` |
| 循环变量 | 语义化命名，纯计数才用单字母 | `for user in ...` |
| 临时变量 | 函数内 `local` 声明 | `local tmp_dir` |
| 测试文件 | 按被测脚本或行为命名 | `deploy.bats` |

- 库文件用 `.sh` 且不设可执行位，可执行脚本可无扩展名并设可执行位：两者混同会让库被误当作命令运行，也会让入口文件失去扩展名约定（惯例）。
- 可见性是约定而非语言机制：`sh` 没有 `local`，函数内赋值默认全局；`bash` 的 `local` 只在函数内有效，只有 `export` 才影响子进程。
- 环境变量读一次并给默认值（`"${PORT:-8080}"`），不在函数里改写全局变量来传值。
- 单字母变量只用于计数循环；`i`、`x` 之外的两字母短名通常无法表达语义。
- 传给子进程的变量用大写并 `export`，脚本内部变量保持小写；同一名字不要同时承担两种角色。
- 命名层次与跨语言映射归 [../naming-and-visibility.md](../naming-and-visibility.md)。

## 函数与结构设计

- 函数定义写 `name() {`，不写 `function name`：后者不是 POSIX，在 `sh` 下不可用。
- 函数内变量一律 `local`；`sh` 没有 `local` 时，要么把逻辑放独立脚本，要么用子 shell 隔离，不留隐式全局。
- 业务逻辑放 `main()`，脚本结尾写 `main "$@"`，便于 source 后在测试里直接调用。
- 参数用 `"$1"`、`"$@"` 读取；位置参数超过 `$9` 时写 `"${10}"`，不省略花括号。
- 参数解析用 `while [ $# -gt 0 ]` 或 `while [[ $# -gt 0 ]]` 配 `case`，每个分支 `shift`；未知参数走 `usage` 并返回非 0。
- 函数只做一件事；返回值走 stdout 配合 `$(...)`，状态用 `return` 返回 0 至 255，不试图返回字符串。
- 全局状态收敛为 `readonly` 常量与显式参数，不用全局变量传递中间结果。
- 先判断该不该用 Shell：脚本超过约 100 行（阈值属经验值，非标准），或需要嵌套字典与关联结构、结构化错误处理与重试、单测覆盖分支时，改用 Python 或 Go；L3 项目规范的适用边界就在这里。
- 路径基准用脚本目录变量（由 `BASH_SOURCE[0]` 推导 `cd ... && pwd`），不依赖调用者的工作目录。
- 选项超过三个时用 `getopts`，长短选项的解析集中在一处；手写 `case` 时保证每个分支都 `shift`，否则循环不前进。
- 结构取舍与接口设计归 [../types-and-design.md](../types-and-design.md)。

## 注释与文档

- 文件头注释写四类信息：用途、用法、依赖、退出码；缺任意一项，接手者都只能读完全文才能用。
- 非平凡函数上方一行说明用途与副作用；参数形状、读写的文件、是否改全局状态写进注释。
- 注释解释为什么，不复述命令；复杂 `sed`、`awk` 与正则必须写匹配目标与失败表现。
- 待办标记带责任人与触发条件，不写裸标记；到期条件写清，避免长期悬挂。
- ShellCheck 豁免只在确认误报时使用，行内指令后写原因；无理由的批量豁免等于关闭检查。
- 不用注释屏蔽整段脚本，历史留在版本控制里；调试代码要么删除，要么由开关控制。
- 文件头的用法与 `usage()` 输出保持一致；改参数时两处同时改，避免帮助文本与实现不符。
- 注释层次、待办标记与文档注释归 [../comments-and-markers.md](../comments-and-markers.md)。

## 引用与文件组织

- 变量展开必须加引号：`"${var}"`；裸 `$var` 在含空格、通配符或空值时拆词或吞参数，`rm -rf $dir` 是典型事故。
- 优先 `"${var}"` 而非 `"$var"`，花括号明确边界，避免变量名与相邻字符粘连。
- 数组展开用 `"${arr[@]}"`，不用 `${arr[*]}`，也不用未加引号的 `${arr[@]}`。
- `bash` 用 `[[ ]]` 做条件判断，`sh` 用 `[ ]` 且变量必须加引号；`[[ ]]` 是 bash 扩展，不是 POSIX。
- 命令替换用 `$(...)`，不用反引号；嵌套时 `$()` 仍可读，反引号需要层层转义。
- `read` 必须加 `-r`，否则反斜杠被吞；按行读文件写 `while IFS= read -r line`。
- 禁止 `eval`；需要动态执行时用数组传参或白名单分支，不拼接命令字符串。
- 遍历文件用 glob 或 `find ... -print0` 配 `while read -d ''`，不用 `for f in $(ls)`；文件名含空格时用 `xargs -0`。
- 不做 `cat file | grep x`，直接 `grep x file`；连续管道超过三段时先确认是否该改写为脚本函数。
- 库通过 `source "${SCRIPT_DIR}/lib/log.sh"` 显式加载，不靠 `PATH` 查找；加载前检查文件存在并给出明确错误。
- 修改 `IFS` 时限定在最小作用域并恢复，或写进子 shell；全局改 `IFS` 会让 `read`、`for` 与命令替换的行为一起漂移。
- heredoc 的分隔符加引号（`<<'EOF'`）可禁用变量展开与命令替换；需要插值时去掉引号，并确认插入内容不来自不可信输入。
- 目录约定：`bin/` 放可执行入口，`lib/` 放被 source 的库，`test/` 放 bats 用例；容器入口放镜像内固定路径。
- 文件组织、加载顺序与循环依赖归 [../modules-and-files.md](../modules-and-files.md)。

## 错误与校验

- 可执行脚本开头写 `set -euo pipefail`：遇错退出、未定义变量报错、管道任一环失败即失败；它是兜底，不是错误处理机制。
- 三个盲区必须知道：命令处于 `if`、`&&`、`||` 的条件位置时 `-e` 不触发；函数内的失败是否终止调用方取决于调用上下文；命令替换 `$(...)` 中的失败不向父 shell 传播。关键步骤一律显式判断返回值。
- 允许失败的检查用 `if ! cmd` 或 `cmd || true`，不靠 `set +e` 全局关闭检查。
- 清理逻辑用 `trap cleanup EXIT`，信号用 `trap 'on_sig' INT TERM`；清理函数要可重复执行，并对未初始化变量用 `"${tmp_dir:-}"`。
- 错误信息写 stderr，成功输出走 stdout；文案写清操作、对象与下一步。
- 退出码约定：`0` 成功，`1` 一般失败，`2` 用法错误；126 与 127 由 shell 保留给「不可执行」与「命令不存在」，不自造其他含义。
- 调用外部命令前用 `command -v` 检查存在性，缺失时给出安装提示并返回非 0。
- `cd` 失败必须处理（`cd "${dir}" || exit 1`），否则其余命令在错误目录执行。
- `set -u` 下引用可能未定义的变量写 `"${var:-}"`；空值合法与变量未定义是两种状态，不靠 `-u` 区分。
- 临时文件与重定向的失败同样要判断：`mktemp` 失败、磁盘写满都会让结果静默为空；写入临时文件再用 `mv` 原子替换，不原地改配置。
- 失败分类、重试与取消语义归 [../errors-and-concurrency.md](../errors-and-concurrency.md)。

## 并发与进程控制

- 后台任务用 `&` 启动后必须 `wait` 收口，否则退出码丢失；需要逐个判失败时把 PID 存入数组逐个 `wait`。
- 并发度按下游容量设，具体数值属经验值（非标准）；用 `xargs -P`、`wait -n` 或分批循环限流，禁止在循环里无限制起后台进程。
- 外部调用加超时（`timeout 30 cmd`，必要时配 `--kill-after`）；没有超时的网络命令会挂住整条流水线。
- 信号处理与清理顺序固定：先停新任务，再通知子进程，最后删临时目录；需要保留 `EXIT` 陷阱时不 `exec` 替换进程。
- 子 shell 里的变量修改不回流父 shell；需要共享结果时用临时文件、命名管道或 `mapfile` 读入。
- 需要互斥时用 `flock` 加锁文件，锁粒度按资源定；锁文件放临时目录，不用固定全局路径。
- 不把密码放在命令行参数里（进程列表可见），改从环境变量或 stdin 传入。

## 依赖与配置

- 运行时依赖限定为 POSIX 工具加少数常用命令（`grep`、`sed`、`awk`、`jq`），在文件头列出；缺依赖时提前失败，不在中途报错。
- GNU 与 BSD 工具参数不同（`sed -i`、`readlink -f`、`date -d`）；跨 macOS 与 Linux 的脚本写分支或改用可移植写法，不假设 GNU 语义。
- 配置用环境变量或参数注入并给默认值，`usage` 里列出全部选项；不把主机名、路径与凭据硬编码进脚本。
- 敏感值从密钥管理或环境注入，不写进仓库、镜像层与日志；`.env` 只用于本地开发，不入库。
- 依赖最低版本写进文件头注释（例如某个选项只在 `jq` 1.6 起可用），启动时探测版本并给出可读错误，不只判断命令是否存在。
- 依赖版本治理、私服与镜像构建归 [../../operations/index.md](../../operations/index.md)，本册只写脚本侧的读取与校验。
- 脚本入口参数视为对外接口：新增选项保持向后兼容，删除选项先给弃用提示。

## 日志

- 生产脚本分 stdout 与 stderr 两条流，不自行写日志文件；采集、轮转与保留归 [../../operations/index.md](../../operations/index.md)。
- 行首带级别与 UTC 时间戳；需要结构化时输出一行 JSON（用 `jq -c` 生成），不手拼引号与转义。
- 调试输出走 stderr 或由 `DEBUG` 开关控制，默认安静；`set -x` 只在本地排障时开启，它会打印展开后的参数，可能带出密钥。
- 不打印令牌、密码与完整请求体；需要定位时打印长度、哈希前缀或脱敏后的标识。
- 成功路径少输出，一步一条关键结果；循环里逐条打印会淹没失败信息。
- 用户可见输出与诊断输出分开：前者简洁稳定，后者可有详细程度开关；两者都不写死颜色与终端控制符。

## 测试

- 静态检查是第一道测试：ShellCheck 零告警，本地与 CI 使用同一命令与版本。
- 有分支与失败路径的脚本用 bats 写用例，文件后缀 `.bats`；`setup` 建 `mktemp -d`，`teardown` 清理，用例不污染真实目录。
- 至少覆盖三类路径：帮助输出、非法参数的退出码、`--dry-run` 不产生副作用；破坏性脚本再加「缺权限时提前失败」。
- 断言退出码与输出片段，不比对整段文案；外部命令用 PATH 前置的假脚本替身，不打真实网络与生产库。
- 用例不依赖执行顺序与工作目录，路径从 `BATS_TEST_DIRNAME` 推导。
- ShellCheck 用 `-x` 跟随 `source` 的库，否则库内问题漏检；`lib/` 与 `bin/` 一起进检查范围。
- 测试分层、覆盖率口径与 CI 门禁归 [../../testing/index.md](../../testing/index.md)，本册只写 bats 写法与断言对象。

## 方言与跨平台陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| `sh` 脚本使用 `[[ ]]`、数组或 `local` | dash 与 BusyBox 不支持，运行即语法错误 | 改 shebang 为 `bash`，或改写 POSIX 语法 |
| 变量未加引号 | 空格拆词、空值吞参数、通配符展开 | 一律 `"${var}"`，数组用 `"${arr[@]}"` |
| 把 `set -e` 当异常机制 | 条件位置、函数体与命令替换都不触发 | 关键步骤显式判断，`set -e` 只兜底 |
| `pipefail` 配 `grep` 提前退出 | 上游收到 SIGPIPE，管道整体判失败 | 该段单独处理预期无匹配，或临时关闭 `pipefail` |
| `cd` 失败未处理 | 其余命令在错误目录执行 | `cd ...` 失败则显式退出 |
| `read` 缺 `-r` | 反斜杠被转义，路径与 JSON 被改写 | `read -r`，循环用 `while IFS= read -r` |
| `echo -e` 跨平台不一致 | BSD 与 GNU 行为不同，参数被当选项 | 用 `printf` |
| `trap` 在子 shell 或 `exec` 后失效 | 信号与清理函数不在预期进程 | 需要清理时不 `exec`，子 shell 内单独设陷阱 |
| GNU 与 BSD 参数差异 | `sed -i` 与 `readlink -f` 在另一端失败 | 写分支或改用可移植写法 |
| 后台任务未 `wait` | 失败不影响退出码，流水线仍绿 | 收集 PID 后 `wait` 并判状态 |
| glob 无匹配 | 未匹配的模式原样传给命令 | 先判 `[[ -e ]]`，或开 `nullglob` |
| 全局修改 `IFS` | `read`、`for` 与命令替换的分词行为改变 | 最小作用域修改并恢复 |
| 关联数组未声明 | `declare -A` 缺失时按索引数组解释，键被当作算式 | 显式声明，并按 bash 版本判断可用性 |
| 解析 `ls` 输出 | 文件名与列对齐无法可靠切分 | glob 或 `find -print0` |

## 项目化示例

场景（示意）：`scripts/bin/rotate_logs` 用 `for f in $(ls *.log)` 遍历日志，删除时变量不加引号，并指望 `set -e` 保证失败即停。

修正形状：
- 遍历改为 glob 或 `find . -name '*.log' -print0`，删除写 `rm -- "${f}"`；`cd` 与 `mktemp` 的失败显式处理。
- 开头 `set -euo pipefail` 配 `trap cleanup EXIT`，关键步骤用 `if ! ...` 判断，不指望 `set -e` 兜住函数与命令替换。
- 参数解析集中到 `main`，未知参数走 `usage` 并返回 2；bats 用例断言帮助输出、退出码与 dry-run 无副作用。
- 文件头的用法与 `usage()` 同步更新，新增选项补一条 bats 用例，退出码写进两处文档。

可观察结果（示意）：文件名含空格时不再误删或漏删；失败步骤返回非 0 并中断流水线；ShellCheck 与 shfmt 在 CI 无差异。脚本是否值得保留见 [../../structure/index.md](../../structure/index.md)，测试分层见 [../../testing/index.md](../../testing/index.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `rm -rf $dir` | 目录名含空格或为空时误删 | `rm -rf -- "${dir}"`，先判非空 |
| `for f in $(ls)` | 文件名含空格即拆错 | glob 或 `find -print0` |
| `eval "$input"` | 命令注入 | 数组传参或白名单 |
| `cat file` 再管道给 `grep x` | 多余进程，`pipefail` 下语义变化 | 直接 `grep x file` |
| 反引号嵌套 | 转义混乱 | `$(...)` |
| `[ $x == "a" ]` | 空值或含空格时语法错误 | `[[ "${x}" == "a" ]]` |
| `set +e` 包住整段 | 全局关闭检查 | 局部 `if ! cmd` |
| 无理由的行内豁免 | 等于关闭静态检查 | 写原因，能改则改代码 |
| 库文件设可执行位 | 被误当作命令运行 | 库不设执行位，入口放 `bin/` |
| 后台任务不 `wait` | 失败被吞，退出码为 0 | 收集 PID 并 `wait` |
| 把密钥写进脚本或参数 | 泄漏到仓库、进程列表与日志 | 从环境变量或密钥管理注入 |
| 全局修改 `IFS` | 分词行为改变，路径被拆开 | 作用域内修改并恢复 |
| 解析 `ls` 或 `find` 的文本输出 | 文件名与时间列不可靠 | glob 或 `find -print0` |

## 核对清单

- [ ] shebang 与语法基线一致：`bash` 脚本不声称可移植，`sh` 脚本不写 bash 语法
- [ ] 是否该用 Shell 有明确结论，超过约 100 行或需要结构化错误时已评估迁移
- [ ] 每级缩进 2 个空格，shfmt 与 CI 一致，无 Tab 与尾随空白
- [ ] 变量展开全部加引号，数组用 `"${arr[@]}"`，条件判断按 shell 选 `[[ ]]` 或 `[ ]`
- [ ] 用 `$(...)`，无 `eval`，`read` 带 `-r`
- [ ] 可执行脚本有 `set -euo pipefail` 与 `trap`，关键步骤显式判失败
- [ ] 函数用 `name() {`，变量 `local`，结尾 `main "$@"`
- [ ] 退出码符合 `0`、`1`、`2` 约定，错误写 stderr
- [ ] 库文件为 `.sh` 且不可执行，可执行入口在 `bin/` 或镜像固定路径
- [ ] ShellCheck 零告警，豁免写原因；bats 覆盖帮助、非法参数与 dry-run
- [ ] 未全局修改 `IFS`，`cd`、`mktemp` 与重定向的失败都已判断
- [ ] 帮助文本与文件头用法一致，退出码在两处都写明

## 边界与指针

- 脚本归属、目录布局、构建产物与是否保留脚本归 [../../structure/index.md](../../structure/index.md)；本册只写脚本内写法与文件类型。
- 调度、执行权限、密钥注入、镜像构建与日志采集归 [../../operations/index.md](../../operations/index.md)；本册只写脚本侧读取与输出。
- 测试分层、覆盖率口径与 flaky 治理归 [../../testing/index.md](../../testing/index.md)；本册只写 bats 用法与断言对象。
- 通用排版归 [../formatting-and-layout.md](../formatting-and-layout.md)，命名归 [../naming-and-visibility.md](../naming-and-visibility.md)，类型与数据设计归 [../types-and-design.md](../types-and-design.md)，注释与标记归 [../comments-and-markers.md](../comments-and-markers.md)，文件与加载顺序归 [../modules-and-files.md](../modules-and-files.md)，错误与并发归 [../errors-and-concurrency.md](../errors-and-concurrency.md)，工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)。
- 语言对照与选读顺序见 [index.md](index.md)；本册不重复目录树、部署流程与测试策略。

## 落地参考（核验日期 2026-12-06）

- Google Shell Style Guide：缩进 2 空格、函数命名、变量引用、`local`、`main "$@"`、文件名与适用边界（L3 项目规范，已直验上述结论）。https://google.github.io/styleguide/shellguide.html
- ShellCheck：检查项与行内豁免形式（L4 工具默认值，未直验具体编号与版本行为）。https://www.shellcheck.net/
- shfmt：缩进、重定向空格与 `case` 的格式化参数（未直验版本行为）。https://github.com/mvdan/sh
- bats-core：`setup`、`teardown` 与 `run`、`status`、`output` 断言（未直验具体版本）。https://github.com/bats-core/bats-core
- POSIX.1 Shell Command Language：`sh` 语义与可移植子集（L1 语言规范，未直验条文，只按通行结论引用）。https://pubs.opengroup.org/onlinepubs/9699919799/
- GNU Bash Reference Manual：`[[ ]]`、`set -e`、`pipefail`、数组与 `wait` 的语义（未直验条文）。https://www.gnu.org/software/bash/manual/
- GNU Coreutils 手册：`printf`、`readlink`、`timeout` 与 `mv` 的可移植性差异（未直验条文）。https://www.gnu.org/software/coreutils/manual/
- 版本变化：`set -e` 盲区与 `pipefail` 行为随 bash 版本和调用上下文变化，生成前按目标解释器复核；`/bin/sh` 指向的实现（dash、BusyBox）按目标镜像确认。
