# SQL

读入时机：写或改 DDL、DML、迁移脚本与分析查询，核对 dialect 声明、SQLFluff 配置、命名与分页形状时；排查 `SELECT *`、逗号连接、索引列套函数、金额精度、迁移头注释缺失或模式限定遗漏时。

> 来源基线：ISO/IEC 9075（L1，仅语义）；无官方风格；SQLFluff（L4）。未直验：SQLFluff/pgTAP/dbt 与数据库条文。

## 适用范围

覆盖方言声明与工具入口、大小写与子句排版、标识符与约束命名、查询形状与分页、注释与迁移头、模式限定与引用、类型与金额、约束与失败判定、事务语句写法、配置与日志、数据断言与方言陷阱，只写语言与写法层面的判断。除引用工具规则外，本册条款都是团队约定，落成项目规则时按证据写 `[强制]`、`[建议]` 或 `[待确认]`。

- SQL 没有官方风格标准：ISO/IEC 9075 只定义语法、数据类型与语义，大小写、换行、别名与约束命名都不在其范围；可执行的依据是 SQLFluff 规则集（L4 工具默认值）与团队约定。四层来源的判定归 [../standards-and-sources.md](../standards-and-sources.md)。
- schema 设计与兼容窗口归 [../../backend/schema-change-and-compatibility.md](../../backend/schema-change-and-compatibility.md)；迁移执行、窗口、回填与回滚操作归 [../../operations/migrations.md](../../operations/migrations.md)；迁移、种子与报表文件的放置归 [../../structure/cross-cutting-assets.md](../../structure/cross-cutting-assets.md)。
- 数据断言、回归与门禁归 [../../testing/index.md](../../testing/index.md)；通用排版归 [../formatting-and-layout.md](../formatting-and-layout.md)，命名归 [../naming-and-visibility.md](../naming-and-visibility.md)，类型与设计归 [../types-and-design.md](../types-and-design.md)。
- 注释与标记归 [../comments-and-markers.md](../comments-and-markers.md)，文件组织归 [../modules-and-files.md](../modules-and-files.md)，错误与并发归 [../errors-and-concurrency.md](../errors-and-concurrency.md)，工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)；语言对照与选读顺序见 [index.md](index.md)。

## 版本与工具链

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 数据库版本 | PostgreSQL 14 及以上或 MySQL 8.0 及以上（推荐） | 新库与新功能 | 版本号、托管服务参数、CI 镜像 | 「目标库按 PostgreSQL 14 以上」 |
| dialect 声明 | 必须声明具体方言（必须） | 所有 SQL 文件 | `.sqlfluff` 的 `dialect`、CI 命令 | 「SQLFluff 启用 postgres 方言」 |
| 语法基线 | 以目标库版本的官方文档为准（必须） | 写法存在方言差异 | 版本文档、扩展清单 | 「语法按目标版本核对」 |
| formatter 与 lint | SQLFluff 统一 lint（推荐），sqlfmt 可选 | 多人协作与迁移脚本 | `.sqlfluff`、CI 步骤 | 「SQLFluff 在 CI 阻断」 |
| 命名与约束 | 团队约定写进仓库（必须） | 所有表与索引 | 命名规范、评审记录 | 「标识符小写加下划线」 |
| 数据断言 | dbt tests 或 pgTAP（可选） | 关键表与迁移 | `dbt test`、`pg_prove` | 「唯一性与非空有断言」 |
| 执行计划 | 性能敏感查询附 `EXPLAIN`（推荐） | 分析查询与索引变更 | 执行计划输出 | 「慢查询附执行计划」 |
| 迁移校验 | 空库与生产结构快照各跑一次（推荐） | 有迁移目录 | CI 迁移任务 | 「两种库都跑迁移」 |
| 字符集与排序 | 库与连接统一 UTF-8，排序规则显式声明（推荐） | 多语言数据、跨库迁移 | 建库语句、连接参数 | 「库级与列级排序规则写清」 |

- 依据分三层：ISO/IEC 9075 是 L1 语言规范，回答什么合法、什么行为确定；SQLFluff 是 L4 工具默认值，给出可执行的规则集；具体写法是团队约定，回答本仓库怎么统一。把团队约定写成官方要求，评审时无法裁决。
- 方言必须显式声明：SQLFluff 不声明 `dialect` 就无法正确解析，`postgres`、`mysql`、`bigquery` 的合法语法互不相同；声明之后规则集也要显式选择，默认全开会在迁移脚本上产生大量噪声。
- 关键字大小写、逗号位置、缩进宽度都由团队约定决定，选一种并让 SQLFluff 与评审同口径；多库混用时按库分别配置，不在一份配置里切方言。
- 版本、规则名与工具参数以项目实际配置为准；本册不写死工具版本号。

## 格式与排版

- 标识符小写加下划线；关键字大小写全库统一，推荐全大写，同一仓库不混用两种写法。
- 每个子句独占一行：`SELECT`、`FROM`、`WHERE`、`GROUP BY`、`HAVING`、`ORDER BY`、`LIMIT`，`WITH` 与 `UNION` 同样另起一行。
- 缩进用 4 个空格或 2 个空格，按仓库择一并写进 SQLFluff 配置，禁止 Tab；嵌套子查询每层加一级缩进。
- `JOIN` 的 `ON` 条件单独成行，每个连接条件一行；`AND` 与 `OR` 混用时用括号显式分组，不依赖优先级。
- 逗号位置全库统一，行尾或行首择一；`SELECT` 列表的尾随逗号按配置禁用，迁移脚本与分析查询不各用一套。
- 语句以分号结束，一个文件可含多条语句；行宽以 100 列为默认，超长时按列或条件换行，具体阈值属经验值（非标准）。
- 格式差异与逻辑改动分开提交；SQLFluff 自动修复的结果整体提交，不与手写调整混在同一改动里。
- 字符串比较受排序规则影响，大小写敏感行为按目标库判断；排版不能掩盖 collation 差异，需要在列或查询上显式声明。
- `CASE` 表达式每个分支独占一行，`END` 与 `CASE` 对齐；长布尔条件拆行时每行一个条件，运算符放行首并全查询统一。
- 通用排版与格式化提交归 [../formatting-and-layout.md](../formatting-and-layout.md)。

## 命名与可见性

| 对象 | 规则 | 示例 |
|---|---|---|
| 表 | 小写加下划线，单数或复数全库统一 | `order`、`order_item` |
| 列 | 小写加下划线，语义完整不用缩写 | `created_at`、`is_active` |
| 主键 | `id` 或 `<表>_id` | `id` |
| 外键 | `<引用表>_id` | `user_id`、`order_id` |
| 布尔列 | `is_`、`has_`、`can_` 前缀 | `is_active`、`has_paid` |
| 时间列 | 时间点用 `_at`，日期用 `_date` | `created_at`、`due_date` |
| 金额列 | 单位写进名字 | `total_amount_cents` |
| 索引 | `idx_<表>_<列>` | `idx_order_user_id_created_at` |
| 唯一约束 | `uq_<表>_<列>` | `uq_user_email` |
| 检查约束 | `ck_<表>_<语义>` | `ck_order_amount_positive` |
| 外键约束 | `fk_<表>_<引用表>` | `fk_order_user` |
| 视图 | `v_` 与 `mv_` 前缀 | `v_active_users` |
| 保留字 | 禁止作标识符 | 用 `orders`、`app_user` |

- 标识符不加引号：PostgreSQL 把未加引号的名字折叠为小写，MySQL 的大小写敏感性取决于平台与 `lower_case_table_names` 配置，全库小写是跨方言最稳的选择（惯例）。
- 单数与复数都能自洽，关键是全库统一；`user` 与 `users` 并存是真实事故来源（惯例）。
- 约束与索引的命名让报错可定位：错误信息里出现 `uq_user_email` 比出现系统生成的随机名更可用。
- 表别名短而稳定：两三张表用单字母，更多表用表名缩写，同一查询内不复用已占用的别名。
- 可见性在数据库里对应模式与权限：业务对象放专用模式，应用账号只拿所需权限；账号与授权归运维模块，本册只约束命名与限定方式。
- 命名层次与跨语言映射归 [../naming-and-visibility.md](../naming-and-visibility.md)。

## 查询与结构设计

- 禁止 `SELECT *`，一次性排查除外；显式列出所需列，表结构变更不会让接口静默变形，传输量也可控。
- 用显式 `JOIN ... ON`，禁止逗号连接配 `WHERE` 的隐式连接；漏写连接条件会得到笛卡尔积，评审也看不出意图。
- 多表查询所有列带表别名前缀（`u.id` 而非 `id`），别名在整段查询内唯一，子查询各自命名。
- 过滤条件放 `WHERE`，聚合后过滤放 `HAVING`；外连接的保留行条件写在 `ON`，语义不同不能互换。
- 索引列上不套函数（`date(created_at)`、`lower(email)`），改写成范围条件或函数索引；是否命中以执行计划为准。
- 分页优先键集分页（`WHERE id > :last_id ORDER BY id LIMIT n`），避免大 `OFFSET`：偏移量越大，扫描并丢弃的行越多，拐点属经验值（非标准），按执行计划判断。
- 写操作显式列出列名（`INSERT INTO t (a, b) VALUES (...)`），表加列后旧语句不失效。
- 批量更新与删除必须带 `WHERE`，先在事务里 `SELECT` 核对影响行数；不带条件的删除在生产库不允许。
- 复杂查询用 CTE 拆分步骤，层数控制在两层以内；视图只做轻量投影，复杂逻辑放应用层或物化视图。
- 存在性判断用 `EXISTS` 或 `NOT EXISTS`，不用 `IN` 配子查询；聚合与 `NULL` 的关系写清，`COUNT(*)`、`COUNT(col)` 与 `SUM` 的语义不同。
- 表必须有主键，关联表用复合主键或唯一约束；外键列在 PostgreSQL 上需要显式建索引，MySQL 会自动建。
- 金额用整数分或 `DECIMAL`，禁止 `FLOAT` 与 `DOUBLE`：浮点在比较与累计时丢精度；币种与单位写进列名或 `COMMENT ON`。
- 时间统一存 UTC 或带偏移的时间点，PostgreSQL 用 `timestamptz`，MySQL 用 `DATETIME` 配会话时区约定，不用本地时区字符串。
- 大表结构变更用在线变更工具并按分步执行，不在业务高峰直接执行长时间的 `ALTER`；具体工具与窗口归运维模块。
- schema 设计、表拆分与兼容窗口不在本册，见边界与指针。

## 注释与文档

- 迁移文件头写四件事：变更目的、影响表、回滚方式、关联需求或变更单；缺任一项不合并。
- 表与列用 `COMMENT ON`（PostgreSQL）或 `COMMENT`（MySQL）写业务含义，金额、枚举值与单位必须写清。
- 复杂查询用行注释写业务含义与假设，包括数据范围、隔离级别与时区，不复述语句本身。
- 废弃对象先标注 `DEPRECATED:` 并写替代对象与观察期，不直接删除；删除窗口归 [../../operations/migrations.md](../../operations/migrations.md)。
- 待办标记写责任人与触发条件，不写裸标记；注释与数据库里的 `COMMENT ON` 冲突时以元数据为准并修正脚本。
- 迁移头注释与回滚语句保持一致；改语句时同步改回滚说明，避免文档与脚本脱节。
- 注释解释为什么，例如为什么加这个索引、为什么这个查询不走视图；不复述 SQL 语法。
- 注释层次与标记格式归 [../comments-and-markers.md](../comments-and-markers.md)。

## 引用与文件组织

- 对象引用使用模式限定名（`app.orders`），不依赖 `search_path`：搜索路径被改动后会静默解析到另一个对象。
- 生产库不用 `public` 模式存放业务表；模式名与权限边界一起定，跨模式引用写全限定名。
- 跨库查询用外部表或数据同步，不在应用层拼多个连接模拟分布式事务；数据所有权归后端模块。
- 迁移文件命名 `YYYYMMDDHHMM_<动词>_<对象>.sql`，同目录按名称排序即执行顺序；时间戳只用于排序，不用来推断业务含义。
- 一个迁移只做一件事：一个表变更或一个索引，便于定位与回滚；结构变更与数据回填分开提交。
- 迁移可重复执行：用 `IF NOT EXISTS`、`IF EXISTS`，或由迁移框架保证只执行一次；两种手段选一种并写明。
- 种子数据与结构迁移分目录（`seed/` 与 `migrations/`），种子数据不引用生产数据副本。
- 视图、物化视图与函数定义随迁移管理，不手工在生产库创建；报表与分析查询单独放 `queries/` 或 `analytics/`。
- 应用代码不内联拼接 SQL，动态过滤、排序与分页参数化并走白名单；注入防护与查询构造归后端安全约定，本册只约束 SQL 文本写法。
- 一个迁移只作用于一个数据库，跨库同步由发布流程协调；迁移文件不引用其他库的对象。
- 文件放置、命名与是否入库归 [../../structure/cross-cutting-assets.md](../../structure/cross-cutting-assets.md)；文件内组织与排序归 [../modules-and-files.md](../modules-and-files.md)。

## 错误与校验

- 约束优先于应用校验：唯一性、非空、外键与检查约束写在数据库里，应用层判断只作快速失败；对外错误码由应用层映射。
- 唯一冲突用 `ON CONFLICT`（PostgreSQL）或 `ON DUPLICATE KEY UPDATE`（MySQL），不靠先查询再插入，两步之间存在竞态。
- 写操作以影响行数判断成功与否，不假设没报错就是成功；更新零行通常意味着条件写错。
- 存储过程与函数里的异常必须记录或重抛，禁止空的 `EXCEPTION WHEN OTHERS THEN NULL`。
- 迁移失败要可诊断：框架记录版本号与失败语句，脚本自身不吞异常、不在失败后继续执行剩余语句。
- 错误信息带对象名与约束名便于定位；对外响应不出现表名、列名与 SQL 原文。
- 预期失败与真实故障分开：唯一冲突、检查约束失败属预期分支，连接中断与死锁属基础设施故障。
- 批处理失败要能续跑：记录已处理的主键区间或批号，重跑不重复写入，也不从头开始。
- 失败分类与重试语义归 [../errors-and-concurrency.md](../errors-and-concurrency.md)。

## 事务与并发

- 多语句写入显式包裹事务（`BEGIN` 与 `COMMIT`，失败 `ROLLBACK`）；是否自动提交取决于客户端与驱动，不假设默认值。
- 事务尽量短，事务内不做网络调用、用户交互与长耗时计算；持锁时间由外部延迟决定，不由语句条数决定。
- 并发写入用乐观锁（版本列）或 `SELECT ... FOR UPDATE`，隔离级别写进连接配置与决策记录，不留给默认值。
- 先读后写在默认隔离级别下仍可能丢失更新，计数与余额改用条件更新（`WHERE balance >= :n`）并检查影响行数。
- 两个事务按同一顺序访问对象可减少死锁；死锁与序列化失败要可重试，退避重试由应用层实现。
- 长事务期间避免 DDL：PostgreSQL 的 `ALTER TABLE` 需要排他锁，会被长查询阻塞，迁移前先确认没有长事务在跑。
- MySQL 的 DDL 隐式提交，事务包裹对结构变更无效；迁移按单语句组织，由迁移工具保证执行顺序。
- 事务失败要整体回滚；部分成功的写入用补偿动作或 outbox 处理，不在应用层假装原子。
- 只读查询在会话级设置语句超时，避免单条长查询占满连接池；超时值按业务与数据库容量定。
- 事务边界、隔离级别选择与幂等语义归后端事务分册，本册只约束语句级写法与短事务要求。

## 依赖与配置

- 数据库版本与扩展是运行时依赖：迁移里用到的扩展（`pgcrypto`、`uuid-ossp`）在迁移前创建，用 `CREATE EXTENSION IF NOT EXISTS` 并记录版本。
- 客户端与驱动版本与库版本对齐；隔离级别、时区、`statement_timeout` 与 `lock_timeout` 在连接串或会话里显式设置，不依赖服务端默认。
- 环境差异用变量表达（目标模式、批大小、迁移目录），不在 SQL 里写死库名、主机与账号。
- 数据库账号按最小权限分配，迁移账号与业务账号分开，生产结构只由迁移脚本改变；账号与权限归 [../../operations/migrations.md](../../operations/migrations.md)。
- 连接池大小按数据库上限与应用副本数计算，不按单实例峰值估算；容量与池归运维模块。
- 字符集统一 UTF-8，排序规则在库级或列级显式声明；跨库迁移时复核字符集与排序规则，避免比较结果变化。
- 迁移工具与执行入口的配置不写进 SQL 文件；工具选择与命令归运维模块。

## 日志

- SQL 侧没有日志框架：慢查询日志、审计日志与错误日志由数据库配置，采集与保留归运维模块，本册只约束内容红线。
- 应用日志记录 SQL 时打语句模板与耗时，不打展开后的参数；参数中的个人数据只记长度或摘要。
- 迁移脚本输出进度与批号，便于判断停在哪一步；不打印被迁移数据的内容。
- 存储过程里的诊断输出只用于排障，不输出密钥、令牌与个人数据。
- 错误日志带约束名、迁移版本与关键标识；不带完整 SQL 文本与内部地址。
- 慢查询阈值与采样率在实例级配置，不写进单条查询；调阈值要与容量规划一起评估。

## 测试

- 数据断言用 dbt tests 或 pgTAP 覆盖唯一性、非空、外键与金额非负；工具用法与规则集未直验，按各自文档执行。
- 迁移在 CI 对空库与生产结构快照各跑一次，捕获顺序依赖与不可重复执行的语句。
- 性能敏感查询附执行计划并检查是否走索引；计划随数据量变化，按目标规模验证，不按开发库的小数据判断。
- 回归覆盖边界：空表、`NULL`、极大值、重复键、跨时区的时间点与金额边界。
- 同一逻辑在两种方言都有实现时，用同一组夹具跑等价用例；无法等价的部分单独标注，不用大致相同掩盖差异。
- 回滚脚本也在测试库执行一次，确认可回退到上一个结构；只写不测的回滚在事故时不可用。
- 测试数据用工厂或夹具生成，不用生产数据副本；测试库准备与清理归 [../../testing/index.md](../../testing/index.md)。

## 方言与框架陷阱

| 现象 | 机制 | 规避 |
|---|---|---|
| 未声明 dialect | 解析器按错误方言解析，合法语法被判错 | `.sqlfluff` 显式写 `dialect` |
| 分页语法混用 | `LIMIT n OFFSET m` 与 `LIMIT m, n` 的参数顺序相反 | 按方言写，应用层封装分页 |
| UPSERT 语法不通 | `ON CONFLICT` 与 `ON DUPLICATE KEY UPDATE` 不通用 | 迁移时改写，不假设可移植 |
| 自增主键写法不同 | `GENERATED ... AS IDENTITY`、`serial` 与 `AUTO_INCREMENT` | 新建表按目标库写法 |
| 字符串拼接 | 管道拼接与 `CONCAT()`，任一操作数为 `NULL` 时结果为 `NULL` | 显式 `COALESCE`，跨库改写 |
| 布尔类型 | 原生 `boolean` 与 `TINYINT(1)` | ORM 映射显式声明 |
| 标识符大小写 | PostgreSQL 折叠小写，MySQL 依赖 `lower_case_table_names` | 全库小写，不加引号 |
| `NOT IN` 遇 `NULL` | 子查询含 `NULL` 时整体为假，结果为空 | 改 `NOT EXISTS` |
| 隐式类型转换 | 字符串与数字比较导致索引失效 | 参数类型与列类型一致 |
| DDL 隐式提交 | MySQL 的 DDL 隐式提交，事务包裹无效 | 迁移按单语句组织 |
| 时区解释 | 无时区类型按会话时区解释 | 统一 `timestamptz` 或显式 `AT TIME ZONE` |
| 保留字 | 到处需要加引号 | 改名，用 `orders`、`app_user` |
| 大 `OFFSET` | 扫描并丢弃大量行 | 键集分页 |

## 项目化示例

场景（示意）：`202612061030_add_order_index.sql` 只写建索引语句，没有头注释；查询侧用 `SELECT *` 配逗号连接，列表页用 `OFFSET 100000`。

修正形状：
- 迁移头注释补目的、影响表、回滚语句与变更单号；索引命名按 `idx_<表>_<列>`，大表用并发建索引，回滚注释写对应的删除语句。
- 查询改为显式列与 `JOIN ... ON`，列表页改键集分页（`WHERE id > :last_id ORDER BY id LIMIT 50`）。
- 金额列确认为整数分或 `DECIMAL`，用 `COMMENT ON COLUMN` 写单位与币种；SQLFluff 在 CI 用声明的方言复检。

可观察结果（示意）：表结构变更后接口字段不漂移，深页查询耗时不再随页数增长；金额汇总无浮点误差；迁移失败能在头注释里找到回滚语句。兼容窗口见 [../../backend/schema-change-and-compatibility.md](../../backend/schema-change-and-compatibility.md)，执行窗口见 [../../operations/migrations.md](../../operations/migrations.md)。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| `SELECT *` | 结构变更即断，传输冗余 | 显式列 |
| 逗号连接配 `WHERE` | 漏条件产生笛卡尔积 | `JOIN ... ON` |
| 索引列套函数 | 索引失效，全表扫描 | 范围条件或函数索引 |
| 大 `OFFSET` 分页 | 越翻越慢 | 键集分页 |
| `FLOAT` 存金额 | 精度丢失 | 整数分或 `DECIMAL` |
| 无主键表 | 无法定位重复行 | 主键或唯一约束 |
| `NOT IN` 配子查询 | 子查询含 `NULL` 时结果为空 | `NOT EXISTS` |
| 拼接 SQL 字符串 | 注入 | 参数化加白名单 |
| 无 `WHERE` 的更新或删除 | 全表误操作 | 条件写入并核对影响行数 |
| 迁移无头注释 | 无法判断影响与回滚 | 四要素头注释 |
| 长事务包住网络调用 | 锁等待、连接耗尽 | 事务只包数据库操作 |
| 把团队约定写成官方标准 | 评审无法裁决 | 标「团队约定」并指向配置 |
| 未声明方言 | 合法语法被判错 | 写 `dialect` |

## 核对清单

- [ ] dialect 已声明，SQLFluff 在 CI 使用同一方言与规则集
- [ ] 标识符小写加下划线，关键字大小写全库统一，子句各占一行
- [ ] 无 `SELECT *`、无逗号连接，多表列带别名
- [ ] 分页用键集分页，无大 `OFFSET`
- [ ] 迁移有目的、影响、回滚与关联单号，且可重复执行
- [ ] 表与列有 `COMMENT ON`，金额单位与币种写清
- [ ] 对象引用带模式限定，业务表不在 `public`
- [ ] 金额用整数分或 `DECIMAL`，无浮点
- [ ] 写操作显式列名、带 `WHERE`，并核对影响行数
- [ ] 事务短、隔离级别显式，冲突用 UPSERT 而非先查后插
- [ ] 迁移在空库与结构快照各跑一次，关键查询附执行计划
- [ ] 字符集与排序规则显式声明，跨库迁移已复核比较行为

## 边界与指针

- schema 设计、expand/contract 阶段与兼容窗口归 [../../backend/schema-change-and-compatibility.md](../../backend/schema-change-and-compatibility.md)；事务边界、隔离级别与锁语义归后端事务分册，不在本册。
- 迁移执行、窗口、回填、回滚与账号权限归 [../../operations/migrations.md](../../operations/migrations.md)；本册只写迁移文件写法与头注释。
- 迁移、种子与报表文件的放置与命名归 [../../structure/cross-cutting-assets.md](../../structure/cross-cutting-assets.md)；本册只写文件内结构与顺序。
- 数据断言、回归与门禁归 [../../testing/index.md](../../testing/index.md)；通用排版归 [../formatting-and-layout.md](../formatting-and-layout.md)，命名归 [../naming-and-visibility.md](../naming-and-visibility.md)，类型与设计归 [../types-and-design.md](../types-and-design.md)，注释与标记归 [../comments-and-markers.md](../comments-and-markers.md)，文件组织归 [../modules-and-files.md](../modules-and-files.md)，错误与并发归 [../errors-and-concurrency.md](../errors-and-concurrency.md)，工具基线与门禁归 [../tooling-and-gates.md](../tooling-and-gates.md)；语言对照见 [index.md](index.md)。

## 落地参考（核验日期 2026-12-06）

- ISO/IEC 9075（SQL 标准，按分册付费发布）：定义语法、数据类型与事务语义，不含风格约定（L1 语言规范，未直验条文，只按标准性质引用）。https://www.iso.org/
- PostgreSQL 词法与标识符折叠：未加引号的标识符折叠为小写（未直验条文，按目标版本页核对）。https://www.postgresql.org/docs/current/sql-syntax-lexical.html
- PostgreSQL `CREATE INDEX CONCURRENTLY` 与 `EXPLAIN`：并发建索引与执行计划（未直验条文）。https://www.postgresql.org/docs/current/sql-createindex.html · https://www.postgresql.org/docs/current/using-explain.html
- MySQL 标识符大小写与 `lower_case_table_names`（未直验条文）。https://dev.mysql.com/doc/refman/8.0/en/identifier-case-sensitivity.html
- MySQL 隐式提交、`ON DUPLICATE KEY UPDATE` 与隔离级别（未直验条文）。https://dev.mysql.com/doc/
- SQLFluff：方言配置与规则集（L4 工具默认值，未直验规则名与版本行为）。https://docs.sqlfluff.com/
- pgTAP：PostgreSQL 断言与 `pg_prove`（未直验）。https://pgtap.org/
- dbt tests：数据断言种类与运行方式（未直验）。https://docs.getdbt.com/docs/build/tests
- 版本变化：方言语法与驱动行为随数据库版本变化，生成前按目标版本与 `.sqlfluff` 锁定版本复核。
