# JVM 生态布局（Maven / Gradle / Spring Boot / Modulith）

读入时机：新建 Java 或 Kotlin 工程、调整 Maven 或 Gradle 目录、规划 Spring Boot 包结构、引入 Spring Modulith 模块校验、决定多模块布局时。

## 适用范围

覆盖物理目录与包结构两个层次、Maven 标准布局与仅惯例位置、Maven 多模块 reactor 摘要、Gradle 多项目目录映射、Spring Boot 根包规则、Spring Modulith 的模块与 `internal` 机制、三者组合终态与 Flyway 位置。架构分层、DDD 与模块化风格归 `architecture-*`；通用命名归 `principles-and-naming.md`；产物目录归 `cross-cutting-assets.md`。

## 规范

### 1. 两个层次：物理目录与包结构

| 层次 | 决定者 | 表现 |
|---|---|---|
| 物理目录 | Maven 或 Gradle | `src/main/java`、`src/main/resources`、`src/test/java`、`target/` 或 `build/` |
| 包结构 | Java 语言与框架扫描 | `com.example.<app>.<domain>`、`<domain>.internal` |

两者可以不同构。常见误解是「Spring Boot 决定 `src/main/java`」：物理目录由构建工具决定；Spring Boot 只规定包，即主类所在根包及其子包构成扫描边界。

### 2. Maven：标准布局与多模块

| 决策点 | 规范（档位） | 适用条件 | 项目证据 | 生成写法 |
|---|---|---|---|---|
| 源码目录 | `src/main/java`（推荐） | Java 项目 | `pom.xml` 是否改 `sourceDirectory` | 「源码保持标准目录，不改 `sourceDirectory`」 |
| 资源目录 | `src/main/resources`（推荐） | 有配置文件、模板 | 资源加载路径 | 「运行期资源放 `src/main/resources`」 |
| 测试目录 | `src/test/java` 与 `src/test/resources`（推荐） | 有单元测试 | Surefire 扫描结果 | 「测试只放 `src/test/`」 |
| Web 目录 | `src/main/webapp`（可选） | 打 WAR | `packaging=war`、WAR 插件 | 「WAR 项目才使用 `webapp/`」 |
| 产物目录 | `target/`（推荐） | 所有 Maven 项目 | `.gitignore`、构建输出 | 「构建输出只进 `target/`」 |

Maven 官方标准布局的结构主干：

```text
<project>/
├── pom.xml
├── src/
│   ├── main/{java/,resources/,webapp/}
│   └── test/{java/,resources/}
└── target/
```

官方明确三点：顶层只应有 `src` 与 `target`（外加版本库元数据与多模块子项目）；`target` 放构建的全部输出；默认配置即可从 `src/main/java`、`src/main/resources`、`src/test/java`、`src/test/resources` 构建。

三个「仅惯例」位置要分清：`src/main/filters`、`src/test/filters` 与 `src/assembly` 没有插件自动读取，只有在 POM 中显式命名后才生效；`src/site` 仅在使用 `maven-site-plugin` 时按默认位置读取，不属于默认生命周期。把它们当存放位置，不当自动配置。

其他语言源码沿用同一模式：`src/main/kotlin/`、`src/main/scala/`、`src/main/proto/` 分别需要对应插件，插件不装则目录被忽略。

多模块聚合（reactor）形态：

```text
<project>/
├── pom.xml            # packaging=pom，<modules> 聚合
├── <common>/pom.xml
├── <service-a>/pom.xml
└── <service-b>/pom.xml
```

reactor 排序依据依次为模块间依赖、插件与插件依赖、build extension、父项目、`<modules>` 声明顺序；`dependencyManagement` 与 `pluginManagement` 不参与排序。聚合（`<modules>`）与继承（`<parent>`）是两件事：聚合决定一次构建哪些模块，继承决定配置与版本从哪里来；两者可同时使用，也可分离。包边界、独立版本与发布细节归 `monorepo.md`。

### 3. Gradle：多项目与目录映射

Gradle 官方多项目布局：

```text
<project>/
├── settings.gradle.kts     # 声明子项目
├── build.gradle.kts        # 根项目构建逻辑，可选
└── {app,core,util}/build.gradle.kts
```

```kotlin
rootProject.name = "<project>"
include("app", "core", "util")
```

项目路径默认等于目录路径，`services:api` 对应 `./services/api`。嵌套子项目必须设置 `projectDir`，否则会创建空项目：

```kotlin
project(":services:api").projectDir = file("services/api")
```

Gradle 9.0.0 起，项目目录缺失或只读会让构建直接失败，旧版本的静默容忍不再成立。命名遵循三条：保留子项目默认名，不在 settings 里重命名；全小写加连字符，如 `person-service`；显式设置 `rootProject.name`，否则名称随检出目录变化，在文件系统根目录还会随机生成。

Gradle 的 Java 插件默认使用与 Maven 相同的 source set：`src/main/java`、`src/main/resources`、`src/test/java`、`src/test/resources`，产物在 `build/`。改 source set 等于同时改 IDE、测试与打包的默认行为，无明确理由不改。

### 4. Spring Boot：根包规则

Spring Boot 官方表述是「不要求特定代码布局即可工作，但有一些最佳实践」。两条硬建议：不使用默认包，无 `package` 声明的类会让 `@ComponentScan`、`@ConfigurationPropertiesScan`、`@EntityScan` 读取每个 jar 的每个类；主类放根包，`@SpringBootApplication` 隐式定义搜索包，JPA 实体搜索也以该包为界，根包还能把扫描限制在本项目内。

官方示例的包结构（物理目录仍是 `src/main/java/com/example/<app>/`）：

```text
com
 +- example
     +- <app>
         +- <App>Application.java
         +- customer/{Customer,CustomerController,CustomerService,CustomerRepository}.java
         +- order/{Order,OrderController,OrderService,OrderRepository}.java
```

| 风格 | 树 | 适用与代价 |
|---|---|---|
| 按领域（官方示例） | `customer/`、`order/` 各含全部角色 | 边界与业务一致，利于模块化；同类文件分散 |
| 按层 | `controller/`、`service/`、`repository/` | 模式统一、上手快；一个领域横跨多包 |
| 混合 | `order/{api,service,repo}` | 兼顾两者；目录更深，规则要写清 |

若计划用 Spring Modulith 或未来拆服务，按领域分包是前置条件，因为 Modulith 直接以主包的直接子包识别模块。Spring Boot 文档也把「按领域强制结构」指向 Spring Modulith。

### 5. Spring Modulith：模块即主包子包

规则：主包（主类所在包）的直接子包默认各是一个应用模块；无子包的简单模块用包私有（package-private）隐藏内部类型，模块 API 是该包内所有 `public` 类型；有子包的高级模块把对外类型留在模块包，把实现放进 `internal` 子包，其他模块不得引用 `internal`。

结构示意（按官方模块规则推导）：

```text
example/
├── Application.java
├── inventory/{InventoryManagement,SomethingInventoryInternal}.java
└── order/{OrderManagement,internal/SomethingOrderInternal}.java
```

`internal` 里的 `public` 类型在 Java 编译期仍可被跨模块引用，只靠命名拦不住，必须由 Modulith 校验或 ArchUnit 规则兜底。

需要暴露额外包时用命名接口：在 `package-info.java` 上声明 `@NamedInterface("spi")`，消费方在模块包上声明 `@ApplicationModule(allowedDependencies = "order :: spi")`。检测策略有三种：默认以主包直接子包为模块；`spring.modulith.detection-strategy=explicitly-annotated` 只认 `@ApplicationModule` 或 jMolecules `@Module`；也可实现 `ApplicationModuleDetectionStrategy` 自定义。

`verify()` 是 Modulith 的核心用法：在测试里执行 `ApplicationModules.of(Application.class).verify()`，跨模块引用、循环依赖与 `internal` 违规会让测试失败；同一套元数据还能生成模块图与文档。它的价值在于把「目录约定」变成可断言的 CI 门禁，而不是又一层命名规范。Modulith 机制归本页；`architecture-ddd-and-modularity.md` 只保留摘要与指针。

### 6. 三者组合的终态

组合终态（推导）：

```text
<service>/
├── pom.xml 或 settings.gradle.kts + build.gradle.kts
├── src/main/java/com/example/<app>/
│   ├── <App>Application.java
│   ├── <domain-a>/{<DomainA>Api.java,internal/}
│   └── <domain-b>/{<DomainB>Api.java,internal/}
├── src/main/resources/{application.yml,db/migration/}
├── src/test/java/com/example/<app>/
├── target/ 或 build/
└── Dockerfile
```

Flyway 的 `db/migration` 是 Flyway 的默认位置（`classpath:db/migration`），不是 Spring Boot 的约定；改路径要显式配置 `spring.flyway.locations`。Liquibase 对应 `db/changelog`。

## 项目化示例

- **S 单人 Spring Boot CRUD**：单模块 Maven，包按层或浅领域划分，`application.yml` 在 `src/main/resources`，测试在 `src/test/java`。规则 5–7 条，重点在根包、无默认包、`target/` 不入库。
- **M Maven 多模块服务**：根 `pom.xml` 聚合 `common` 与 `user-service`，业务模块按领域分包并对 `internal` 加 Modulith 校验，Flyway 脚本在 `resources/db/migration`。规则 8–10 条，重点在聚合与继承分离、模块依赖单向、`internal` 有测试兜底。
- **L Gradle 多项目平台**：`apps/` 下两个 Spring Boot 应用、`libs/` 下共享库，各项目按领域建模块，统一 `rootProject.name` 与 `[workspace.dependencies]` 式的版本管理。规则 10–12 条，重点在目录与项目路径映射、9.0 的目录严格性、模块校验；多包发布归 `monorepo.md`。

## 核对

```bash
./mvnw -q -DskipTests package
./mvnw test
./gradlew projects
./gradlew build
rg --files-without-match "^package " src/main/java
```

`./gradlew projects` 核对项目路径与目录是否一一对应；`rg` 查默认包类；引入 Modulith 后跑包含 `verify()` 的测试，确认违规真能让构建失败。

## 反例

| 反例 | 后果 | 改法 |
|---|---|---|
| 类没有 `package` 声明 | 全 classpath 扫描，启动慢、误注册 Bean | 所有类声明包名 |
| 主类放在子包里 | 扫描范围缩小，同级模块 Bean 找不到 | 主类放根包 |
| 子模块未声明 `<parent>` | 版本不继承，各模块漂移 | 统一父 POM |
| 聚合 POM 未设 `packaging=pom` | 构建产物异常 | 聚合与父 POM 设 `pom` |
| Gradle 嵌套项目未设 `projectDir` | 创建空项目，9.0 直接失败 | 显式映射目录 |
| 把 `src/main/filters` 当自动生效 | 过滤不执行 | 在 POM 显式引用 |
| `internal` 只靠命名、无校验 | 跨模块引用照样编译 | Modulith `verify()` 或 ArchUnit |
| 测试放 `src/test/java` 之外 | Surefire 不扫描，CI 显示 0 测试 | 移回 `src/test/` |
| 迁移脚本改位置未改配置 | 启动找不到迁移 | 同步 `spring.flyway.locations` |

## 边界与指针

- 分层、整洁、六边形、DDD 与模块化风格归 `architecture-*`；本页只写 Maven、Gradle、Spring Boot 与 Modulith 的结构机制。
- 包名、类名与文件命名总则归 `principles-and-naming.md`；本页只写根包与模块包的约束。
- `target/`、`build/`、生成代码与测试产物的位置归 `cross-cutting-assets.md`。
- Maven 与 Gradle 多模块的版本、发布与仓库边界归 `monorepo.md`。

## 落地参考（核验日期 2026-12-05）

- Maven《Introduction to the Standard Directory Layout》：逐目录职责、`target` 输出、三个仅惯例位置。https://maven.apache.org/guides/introduction/introduction-to-the-standard-directory-layout.html
- Maven《Guide to Working with Multiple Modules》：聚合、继承与 reactor 排序。https://maven.apache.org/guides/mini/guide-multiple-modules.html
- Gradle《Multi-Project Builds》：`settings.gradle(.kts)`、路径映射、`projectDir`、命名建议。https://docs.gradle.org/current/userguide/multi_project_builds.html
- Spring Boot《Structuring Your Code》（4.x）：根包、默认包禁忌、按领域示例、指向 Modulith。https://docs.spring.io/spring-boot/reference/using/structuring-your-code.html
- Spring Modulith 参考文档：模块识别、`internal`、命名接口、检测策略与 `verify()`。https://docs.spring.io/spring-modulith/reference/
- Flyway 默认位置 `classpath:db/migration`；Liquibase 为 `db/changelog`。https://documentation.red-gate.com/flyway
- 版本变化：Gradle 9.0 起项目目录缺失或只读直接失败；Spring Boot 4.x 的组件扫描与 JPA 边界以当前参考文档为准。
