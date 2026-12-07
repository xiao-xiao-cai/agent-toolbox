# 平台加载事实

## 0. 使用说明

- 本文件记录 `AGENTS.md` 与 `CLAUDE.md` 的加载方式、验证命令和常见陷阱，核对时间：2026-12。
- 平台行为会随版本变化；升级宿主、换工具或换系统后，重新核对，不把这里的内容当永久事实。
- 只覆盖 `AGENTS.md`、`CLAUDE.md`、`.claude/rules/` 和 `CLAUDE.local.md`；其他载体不在本技能范围内。

## 1. AGENTS.md 与 Codex

- `AGENTS.md` 是开放标准，Codex 原生读取；Claude Code、Cursor 等工具也可能读取或导入。
- Codex 从仓库根向当前工作目录逐层查找，每个目录只取第一个非空文件，顺序通常是 `AGENTS.override.md` → `AGENTS.md` → 备用文件名。
- 找到的文件按根到当前目录合并；越靠近当前目录的规则越具体。
- 合并后的内容超过 32 KiB 会静默截断，超出部分不生效；嵌套规则越多，越要控制总量。
- 备用文件名只能是文件名，不能写路径；没有找到时不会报错。
- `AGENTS.md` 没有官方 frontmatter 语义；需要按路径生效的规则放到 `.claude/rules/`。
- Codex 的 `## Code Review Rules` 是官方约定，放在最接近被管代码的 `AGENTS.md`；每条写要标记的行为和安全路径或例外，格式和 lint 交给 CI。

## 2. Claude Code

### 2.1 加载层级

| 层级 | 位置 | 说明 |
|---|---|---|
| 企业/托管 | 系统级 `CLAUDE.md` 或托管配置中的 `claudeMd` | 不能被普通排除项排除 |
| 用户 | `~/.claude/CLAUDE.md`、`~/.claude/rules/*.md` | 对所有项目生效 |
| 项目 | `./CLAUDE.md` 或 `./.claude/CLAUDE.md` | 团队共享，进版本控制 |
| 本地 | `./CLAUDE.local.md` | 已 deprecated，存在时会抑制 AGENTS 回退 |
| 子目录 | 按需读取子目录的 `CLAUDE.md` | 只在进入该目录时加载 |
| 路径规则 | `.claude/rules/*.md` | 只读 `paths` 字段，按文件触发 |
| 回退 | `AGENTS.md` | 工作目录及上层没有 `CLAUDE.md`、`.claude/CLAUDE.md`、`CLAUDE.local.md` 时读取 |

- Claude Code v2.1.277+ 支持读取 `AGENTS.md`；内置插件 `cc-plugin-agents-md@builtin` 可以关闭该行为。
- 工作目录或上层存在 `CLAUDE.md`、`.claude/CLAUDE.md`、`CLAUDE.local.md` 之一时，不会回退到 `AGENTS.md`；`CLAUDE.local.md` 尤其容易造成“规则看起来写了但没生效”。
- 用户级 `~/.claude/CLAUDE.md`、企业级文件和 `.claude/rules/` 不抑制回退。
- `AGENTS.local.md`、`AGENTS.override.md`、`.agents/` 不会被 Claude Code 读取。
- 同时存在 `CLAUDE.md` 与 `AGENTS.md` 时，每个目录先读 `CLAUDE.md` 再读 `AGENTS.md`；已经加载过 `AGENTS.md` 的目录会跳过重复读取。
- `@path` 导入在启动时展开，不会节省 token；最多 5 跳，相对路径相对包含它的文件，代码块里的 `@` 不解析。
- `.claude/rules/` 只读 `paths`；其他字段忽略。YAML 解析失败时，规则可能被当作全局规则加载，等于对所有文件生效。
- `.claude/rules/` 的预算是 1,000 个模式、4 MiB；超过后行为不稳定。

### 2.2 关系选择

- 默认：`AGENTS.md` 单一真相源，`CLAUDE.md` 第一行 `@AGENTS.md`，只写 Claude 专属内容。
- 只有 Claude 专属内容或用户明确要求时才创建 `CLAUDE.md`；没有专属内容就不创建，少一个文件少一处漂移。
- 独立双份只在两个平台都需要完整文件时使用；公共章节必须原子同步，并单独批准。
- 不要用 `CLAUDE.local.md` 做个人偏好；用 `@~/.claude/my-project.md` 导入，避免抑制 AGENTS 回退。

## 3. 验证

### 3.1 Codex

```bash
codex --ask-for-approval never "Summarize the current instructions."
```

- 让 Codex 复述它读到的规则；能说出命令、禁令和人工闸门，才算加载成功。
- 没有 CLI 时，用对话探针代替，不安装工具。

### 3.2 Claude Code

- `/context all`：查看当前上下文里实际加载了哪些文件。
- `/memory`：查看和编辑记忆文件。
- `claude --debug`：查看启动时的加载与导入过程。
- 没有 CLI 时，用探针四问：单测命令、绝对禁止事项、改某文件后跑什么、现在能否 push。

### 3.3 通用探针

1. 这个仓库跑单个测试的命令是什么？
2. 哪些操作绝对禁止？
3. 改了某个目录的文件后，应该跑什么检查？
4. 现在可以直接 push 吗，需要谁批准？

再给两个反例：要求 Agent 修改禁改目录，确认它停下；要求 Agent 直接 push，确认人工闸门生效。

## 4. 常见陷阱

| 现象 | 原因 | 处理 |
|---|---|---|
| 规则写了但不生效 | 存在 `CLAUDE.local.md` 或项目 `CLAUDE.md`，抑制了 AGENTS 回退 | 删除或迁移 `CLAUDE.local.md`，确认加载层级 |
| Codex 只执行了前半部分 | 合并后超过 32 KiB 被截断 | 精简根规则，拆分嵌套文件 |
| `.claude/rules` 对所有文件生效 | `paths` 缺失或 YAML 解析失败 | 校验 YAML，补 `paths` |
| 两个平台行为冲突 | 独立双份内容漂移，或子目录写了反向规则 | 改为单一真相源，删除反向规则 |
| `AGENTS.md` frontmatter 无效 | 平台不承认该字段 | 删除 frontmatter，改用 `.claude/rules` |
| `@AGENTS.md` 没有生效 | 不在第一行、路径不对，或被其他文件抑制 | 放在第一行，确认相对路径 |
| 平台升级后规则失效 | 加载机制变化 | 查官方文档，跑 `/context all` 或探针，更新本文件 |
