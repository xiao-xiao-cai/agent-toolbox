# Hand-written SKILLs

[中文](./README.md) · **English**

> This directory hosts SKILLs **I authored and maintain myself**, organized by domain, one directory per SKILL.
>
> Looking for external SKILLs / MCP servers / Plugins? See [recommendations](../recommendations/README.en.md).

---

## Category Overview

SKILLs are organized by domain, one directory per category:

| Directory | Category | Description |
|---|---|---|
| `agent/` | Agent | Agent workflows, project rule files, SKILL authoring, project fusion and project skill-set bootstrap |
| `backend/` | Backend | Update existing project backend skills (API, transactions, events, errors, security, migrations) |
| `code-style/` | Code Style | Update existing project code-style and language skills |
| `docs/` | Documentation | Update existing project documentation skills; Chinese copywriting |
| `frontend/` | Frontend | Update existing project frontend skills (components, state, styles, accessibility, i18n, performance) |
| `git/` | Git | Update existing project Git skills (branching, commits, push, PRs, releases, dual repositories, hygiene, recovery) |
| `operations/` | Operations | Update existing project operations and release skills |
| `review/` | Review | Update existing project code-review skills |
| `scope/` | Scope | Update existing project scope and change-impact skills |
| `structure/` | Structure | Update existing project structure and architecture skills |
| `testing/` | Testing | Update existing project testing skills (risk tiers, layers, contracts, data, coverage, CI) |

---

## SKILL Index

> To update one existing domain skill in a target project, use the matching `*-skill-update` under that category; to bootstrap or reconcile a whole project skill set, use [`project-skills-init`](agent/project-skills-init/SKILL.md).

### Agent (`agent/`)

| SKILL | Description |
|---|---|
| [`project-rules-generator`](agent/project-rules-generator/SKILL.md) | Evidence-driven creation, update, trimming, sync, and audit of AGENTS.md and CLAUDE.md: route each candidate to config/hook, skill, paths rule, main file, or nowhere; propose a Rules Plan and minimal diff; write after approval and verify actual loading; defaults to AGENTS.md as the single source of truth, with CLAUDE.md limited to Claude-specific content |
| [`skill-development`](agent/skill-development/SKILL.md) | Task-entry and eight-type routed authoring and diagnosis guide: gather evidence first, ask 1–3 focused questions with recommended options only when needed, then decide the type layer by layer and use its description prompt, body template, full authoring standard, and quality gates; covers creation, redesign, audit, trigger diagnosis, and distillation |
| [`skill-fuser`](agent/skill-fuser/SKILL.md) | Interactive generic-skill fuser: scout the target project's layout, config, rule files, and existing skills, then recommend keep/rewrite/prune/add and single-vs-split structure from observable criteria; write project-specific SKILL.md files after user confirmation and deliver an acceptance report |
| [`project-skills-init`](agent/project-skills-init/SKILL.md) | Bootstrap, complete, or reconcile a whole project skill set: classify the project, read evidence into a route card, apply the necessity gate, adapt domain norms by profile, and produce project-specific SKILLs under `.agents/skills`, an index, and an acceptance report; update one existing skill with the matching `*-skill-update` |

### Backend (`backend/`)

| SKILL | Description |
|---|---|
| [`backend-skill-update`](backend/backend-skill-update/SKILL.md) | Update and complete an existing project backend skill: gather evidence for API, transactions, events, errors, security, and migrations; apply a minimal diff and sync the index and acceptance record |

### Code Style (`code-style/`)

| SKILL | Description |
|---|---|
| [`code-style-skill-update`](code-style/code-style-skill-update/SKILL.md) | Update and complete an existing project code-style skill: gather evidence for language, formatting, naming, types, and tooling; write only rules the project evidence supports |

### Documentation (`docs/`)

| SKILL | Description |
|---|---|
| [`chinese-copywriting`](docs/chinese-copywriting/SKILL.md) | Chinese-language copywriting, editing and review guidelines, with rules and ready-to-use examples for interfaces, documentation, publishing, notices, collaboration, customer support and other contexts |
| [`docs-skill-update`](docs/docs-skill-update/SKILL.md) | Update and complete an existing project documentation skill: gather evidence for readers, sources of truth, README/ADR/CHANGELOG, and sync; apply a minimal diff and sync the index and acceptance record |

### Frontend (`frontend/`)

| SKILL | Description |
|---|---|
| [`frontend-skill-update`](frontend/frontend-skill-update/SKILL.md) | Update and complete an existing project frontend skill: gather evidence for components, state, styles, accessibility, i18n, and performance; apply a minimal diff and sync the index and acceptance record |

### Git (`git/`)

| SKILL | Description |
|---|---|
| [`git-skill-update`](git/git-skill-update/SKILL.md) | Update and complete an existing project Git skill: gather evidence for branching, commits, push, PRs, releases, public/private dual repositories, and repository hygiene; apply a minimal diff and sync the index and acceptance record |

### Operations (`operations/`)

| SKILL | Description |
|---|---|
| [`operations-skill-update`](operations/operations-skill-update/SKILL.md) | Update and complete an existing project operations skill: gather evidence for config and secrets, dependency supply chain, environments and artifacts, migrations, release and rollback, and observability |

### Review (`review/`)

| SKILL | Description |
|---|---|
| [`review-skill-update`](review/review-skill-update/SKILL.md) | Update and complete an existing project review skill: gather evidence for evidence and severity, code review, design/API review, and release review |

### Scope (`scope/`)

| SKILL | Description |
|---|---|
| [`scope-skill-update`](scope/scope-skill-update/SKILL.md) | Update and complete an existing project scope skill: gather evidence for requirement sources, acceptance criteria, change impact, and scope boundaries |

### Structure (`structure/`)

| SKILL | Description |
|---|---|
| [`structure-skill-update`](structure/structure-skill-update/SKILL.md) | Update and complete an existing project structure skill: gather evidence for project shape, directories, architecture style, module boundaries, and workspaces |

### Testing (`testing/`)

| SKILL | Description |
|---|---|
| [`testing-skill-update`](testing/testing-skill-update/SKILL.md) | Update and complete an existing project testing skill: gather evidence for risk tiers, layers, contracts, data, coverage, and CI gates |

---

## Related Docs

- [recommendations](../recommendations/README.en.md) — outside SKILL / MCP / Plugin / tool recommendations
