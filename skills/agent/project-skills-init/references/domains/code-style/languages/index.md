# 语言规范（索引）

读入时机：已确定语言，需要核对版本、格式、命名、错误、并发、依赖或测试约定时。先读本页对照表，再只读命中的一种语言；多语言项目按主要语言各读一册。本页是代码规范模块的语言书架，不单独作为领域入口；从 [../index.md](../index.md) 进入。

## 语言对照

| 语言与分册 | 来源层级 | 格式工具 | 命名主风格 | 错误模型 | 测试 | 主要边界 |
|---|---|---|---|---|---|---|
| [Python](python.md) | L2 PEP 8；L4 Ruff/Black | Ruff format、Ruff、mypy/pyright | 类型 `CapWords`，函数/变量 `snake_case`，常量 `UPPER_SNAKE` | 异常层级，`raise ... from` | pytest | `structure/stack-python.md`、`backend`、`testing` |
| [JavaScript 与 TypeScript](javascript-typescript.md) | 无官方风格；L3 Google；L4 ESLint/Prettier | Prettier、ESLint flat config、tsc | 类型 `PascalCase`，函数/变量 `camelCase`，常量 `UPPER_SNAKE` | 异常与 `cause`，Promise 拒绝 | Vitest/Jest | `frontend`、`structure/stack-js-ts.md`、`testing` |
| [Java 与 Spring](java.md) | 无现行官方；L3 Google/阿里；OpenJDK 社区参考 | google-java-format、Spotless、Checkstyle | 类型 `UpperCamelCase`，函数/变量 `lowerCamelCase`，常量 `UPPER_SNAKE` | 受检/非受检异常 | JUnit 5 | `backend`、`structure/stack-java.md`、`testing` |
| [Go](go.md) | L2 `gofmt`/Effective Go/Code Review；L3 Google | gofmt、goimports、go vet、staticcheck | 导出 `PascalCase`，非导出 `mixedCaps`，常量无全大写 | `error` 返回值，`%w` | `testing`、表驱动 | `backend`、`structure/stack-go-rust.md`、`testing` |
| [Rust](rust.md) | L2 Style Guide 与 API Guidelines；工具默认 | rustfmt、Clippy | 类型 `UpperCamelCase`，函数/变量 `snake_case`，常量 `SCREAMING_SNAKE` | `Result` 与 `?` | `#[test]`、`tests/` | `backend`、`structure/stack-go-rust.md`、`testing` |
| [C 与 C++](c-cpp.md) | L1 ISO 语义；L2 Core Guidelines 非强制；L3 Linux/Google/LLVM | clang-format、clang-tidy、sanitizer | C `snake_case`，C++ 类型/函数 `UpperCamelCase`，变量 `snake_case` | C 错误码；C++ 异常或 `expected` 按基线 | GoogleTest/Unity | `structure`、`operations`、`testing`、`backend` ABI |
| [C# 与 .NET](csharp.md) | L3 Microsoft | dotnet format、Roslyn 分析器 | 类型/成员 `PascalCase`，参数 `camelCase`，私有字段 `_camelCase` | 异常与 `InnerException` | xUnit | `backend`、`structure`、`testing` |
| [Kotlin](kotlin.md) | L2 JetBrains Coding Conventions | ktlint、detekt | 类型 `UpperCamelCase`，成员 `lowerCamelCase`，`const val` `UPPER_SNAKE` | 异常、`Result`、协程异常 | JUnit5/kotest | `backend` JVM 或 `frontend` Android、`structure`、`testing` |
| [Swift](swift.md) | L2 API Design Guidelines（未直验）；工具默认 | swift-format、SwiftLint | 类型 `UpperCamelCase`，成员/常量 `lowerCamelCase` | `throws`/`do-catch` | XCTest/swift-testing | `frontend` 移动端、`structure`、`testing` |
| [PHP](php.md) | L2 PER 3.1（取代 PSR-12）、PSR-1/4 | PHP-CS-Fixer、PHP_CodeSniffer、PHPStan | 类 `PascalCase`，方法 `camelCase`，常量 `UPPER_SNAKE` | 异常，禁 `@` 抑制 | PHPUnit | `backend`、`structure`、`testing` |
| [Ruby](ruby.md) | 无官方标准；L4 RuboCop/Ruby Style Guide | RuboCop | 类 `UpperCamelCase`，方法/文件 `snake_case`，`?`/`!` 语义 | 异常，禁裸 `rescue` | RSpec/Minitest | `backend`、`structure`、`testing` |
| [Shell 与 Bash](shell.md) | L3 Google Shell Style；L4 ShellCheck；POSIX 仅 `sh` | shfmt、ShellCheck、bash -n | 函数/变量小写下划线，常量 `UPPER_SNAKE` 加 `readonly` | 退出码与 `trap` | bats | `operations`、`testing`、`structure` |
| [SQL](sql.md) | L1 ISO 语义；无官方风格；L4 SQLFluff | SQLFluff、sqlfmt | 表/列 `snake_case`，关键字大小写统一 | 事务与 SQLSTATE | pgTAP/dbt tests | `backend` schema、`operations` 迁移、`structure`、`testing` |
| [HTML、CSS 与配置格式](html-css-and-config.md) | L1 WHATWG/W3C/RFC/YAML/CommonMark；L3 Google；L4 Prettier/stylelint | Prettier、stylelint、html-validate、yamllint、markdownlint | class/id `kebab-case`，JSON 键二选一，YAML `snake_case` | 校验与解析错误 | stylelint、html-validate、markdownlint | `frontend`、`docs`、`operations`、`structure` |

## 怎么读

- 单语言项目只读命中语言一册；多语言项目按主要语言各读一册，共享约定回到 `../index.md`。
- 先核对语言版本、规范来源与工具链，再读格式、命名与错误；工具能完全判定的格式规则只写配置入口与例外。
- 跨语言字段映射、统一公约与误植清单回 `../language-mapping-and-anti-patterns.md`；格式原则回 `../formatting-and-layout.md`；门禁回 `../tooling-and-gates.md`。
- 官方目录树在 `../../structure/stack-*.md`；本库只写语言写法与工具链，不重复目录。
- 后端运行时语义（事务、幂等、错误码、版本）在 `../../backend/index.md`；测试方法在 `../../testing/index.md`；依赖治理在 `../../operations/index.md`。

## 管什么、不管什么

管：语言版本与编译目标、规范来源、formatter/linter/类型检查、命名与可见性、格式与文件组织、注释与文档、类型与空值、错误与异常写法、并发与异步陷阱、资源释放、依赖清单与锁文件、框架惯用法、测试框架写法、构建产物与配置方式。

不管：目录与包布局归 `../../structure/index.md`；API 契约、事务、幂等与版本归 `../../backend/index.md`；测试分层与覆盖率归 `../../testing/index.md`；依赖版本治理与流水线归 `../../operations/index.md`；组件、样式 token 与前端可访问性归 `../../frontend/index.md`。

## 来源与核验

每册顶部标来源层级与未直验项，末尾「落地参考（核验日期 2026-12-06）」给链接与状态。L1 只作语义依据，L2 才称官方风格，L3 写厂商或项目规范，L4 写工具默认或社区惯例；风格偏好标「惯例」，阈值标「经验值（非标准）」，生成前按项目锁定版本复核。
