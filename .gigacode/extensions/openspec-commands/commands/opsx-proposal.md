# /opsx-proposal

Propose a new OpenSpec change.

## Usage

```
/opsx-proposal <description of what you want to build>
```

## What it does

Creates a complete OpenSpec change with:
- **Proposal** — context, goal, and scope
- **Spec deltas** — updated specifications
- **Design** — technical approach (if needed)
- **Tasks** — implementation plan

## Steps

1. Read `openspec/config.yaml` for project context
2. Read existing specs in `openspec/specs/`
3. Create a new change directory under `openspec/changes/<name>/`
4. Generate all artifacts: proposal.md, specs/, design.md (if needed), tasks.md
5. Present the change for review

## Naming convention

Use kebab-case for change names: `add-user-auth`, `migrate-database`, etc.
