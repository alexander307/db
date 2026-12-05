# /opsx-apply

Implement tasks from an OpenSpec change.

## Usage

```
/opsx-apply <change-name>
/opsx-apply
```

## What it does

- If a change name is provided, implements its tasks
- If no name is provided, uses the currently checked-out git branch as the change name
- Works through tasks sequentially, marking each as complete
- Updates the change artifacts as implementation progresses

## Steps

1. Resolve the change name (argument or current git branch)
2. Read the change's tasks.md
3. Implement tasks one by one
4. Update tasks.md to mark completed tasks
5. Report when all tasks are done

## Notes

- Follow the project's coding conventions
- Run tests/linters if available before marking tasks complete
- Update delta specs in the change if code differs from the spec
