# 示例

## 目录

- 1 结论：不需要规则文件
- 2 委派型 AGENTS.md
- 3 承载型片段：命令与边界
- 4 薄 CLAUDE.md
- 5 审计报告片段
- 6 关系冲突：先报告，不写入
- 7 更新：最小补丁
- 8 章节选择

## 1. 结论：不需要规则文件

```text
扫描结果：仓库只有一个 40 行的脚本，README 已写清运行方式；没有测试、构建、迁移或自研工具；近 30 天没有重复纠正。
建议：不创建 AGENTS.md。当前信息 Agent 能从 README 和脚本本身读出来，写规则只会增加维护成本。
后续加入测试命令、生成器或禁改目录时，再回来创建委派型规则。
```

## 2. 委派型 AGENTS.md（17 行）

```markdown
# tiny-cli — Agent Instructions

`tiny-cli` 是一个单文件 Python 脚本，给内部运维使用。唯一开发文档：CONTRIBUTING.md。

## Commands

- 运行：`python tiny_cli.py --help`
- 测试：`python -m pytest tests/test_cli.py -q`

## Boundaries

- Never 修改 `generated/` 下的文件；它们由 `python scripts/gen.py` 生成。
- Ask first before 修改 `tiny_cli.py` 的命令行参数；下游脚本依赖这些参数。

## Human Review Gates

Agent 不得直接 push；先给 diff 和测试结果，等人工批准。
```

## 3. 承载型片段：命令与边界

````markdown
## Commands

### Single-file checks

```bash
pnpm eslint src/features/orders/OrderForm.tsx
pnpm vitest run src/features/orders/OrderForm.test.tsx
```

### Full checks

```bash
pnpm lint
pnpm typecheck
pnpm test
```

### Repo-Specific Tools

- 集成测试必须走 `./scripts/test-env.sh`；不要直接跑 `pnpm test:integration`，它依赖容器内的数据库。
- 缺少 Docker 时停下并报告；不要自建本地数据库替代。

## Boundaries

### Always

- 改完前端代码后运行 `pnpm typecheck` 和对应的单文件测试。

### Ask First

- 修改 `src/shared/api/` 下的公共类型之前，先给迁移方案。
- 执行数据库迁移之前，先确认备份和回滚步骤。

### Never

- 不要修改 `src/generated/`；它由 `pnpm codegen` 生成。
- 不要用 `git push --force` 覆盖 `main`。
- 不要把 `.env.local` 的内容贴进 issue 或 PR。
````

## 4. 薄 CLAUDE.md（18 行）

```markdown
# CLAUDE.md — orders-web

@AGENTS.md

## Workflow

- 3 个文件以上的重构先给步骤和风险，再动手。
- 不猜命令；命令以 `AGENTS.md` 的 Commands 为准。
- 切换任务用 `/clear`，阶段收尾用 `/compact`。

## Rules Directory

- 路径规则放 `.claude/rules/*.md`，只通过 `paths` 触发。

## Tooling Preferences

- 搜索优先 `rg`，不要用 `grep`。
- 包管理器统一用 `pnpm`。
```

## 5. 审计报告片段

```text
结论：不建议直接使用。P1 3 项，P2 4 项。

P1-1 第 12–40 行是架构概览和目录树，Agent 能自己读出来；挤占了命令和边界的位置。建议删除。
P1-2 第 55 行“注意代码质量”不可验证。建议改成具体检查命令和通过条件。
P1-3 第 78 行“尽量用 pnpm”是软约束，锁文件却是 pnpm-lock.yaml。建议改成“包管理器统一用 pnpm；不要混用 npm/yarn”。

P2-1 节名使用中文。建议改为英文节名，正文保持中文。
P2-2 第 90–140 行与 CONTRIBUTING.md 重复。建议改为一行委派。
P2-3 没有人工闸门。建议补“push 前停下，明确批准后再推”。
P2-4 超过 300 行。建议删除架构、历史和技术栈清单。

未验证：没有运行加载探针；仓库没有 Codex/Claude CLI。
```

## 6. 关系冲突：先报告，不写入

```text
现状：AGENTS.md 和 CLAUDE.md 都包含完整的 Commands 与 Boundaries，内容已经漂移：
- AGENTS.md 写 `pnpm test`，CLAUDE.md 写 `npm test`。
- CLAUDE.md 多了一条“不要修改 docs/”，AGENTS.md 没有。

建议：改为 AGENTS.md 单一真相源；CLAUDE.md 第一行 `@AGENTS.md`，只保留 Claude 专属内容。
这会删除 CLAUDE.md 中的重复公共章节，属于关系迁移，需要单独批准。批准前不写入。
```

## 7. 更新：最小补丁

```text
目标：只补一条“生成目录禁改”，不重写全文。

Diff 摘要：
+ ## Boundaries
+
+ ### Never
+
+ - 不要修改 `src/generated/`；它由 `pnpm codegen` 生成。

未改动：Commands、Code Style、Testing、AI Policy。
验证：`python .../check_rules.py AGENTS.md --relation agents-only --form bearer` 通过；探针四问待跑。
```

## 8. 章节选择

```text
这次建议保留：Project Overview、Commands、Testing。
建议删除：Boundaries（单人脚本，没有禁改目录或破坏性操作，且 Rules Plan 已记录理由）、
Code Style（formatter/linter 已覆盖）、AI Policy（个人仓库，不对外协作）。
Verification 暂不单独成节，合并到 Testing 的最后一条。
```

| 章节 | 默认 | 本次 | 理由 |
|---|---|---|---|
| Project Overview | 核心 | 保留 | 说明项目是什么、命令在哪 |
| Commands | 核心 | 保留 | 有非默认测试命令 |
| Boundaries | 核心 | 删除 | 单人脚本，无禁改目录；在 Rules Plan 记录 |
| Testing | 推荐 | 保留 | 有单文件测试命令 |
| Code Style | 按需 | 删除 | linter/formatter 已覆盖 |
| AI Policy | 按需 | 删除 | 个人仓库，不对外协作 |
