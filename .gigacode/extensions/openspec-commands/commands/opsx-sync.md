# /opsx-sync

Sync delta specs from an OpenSpec change to main specs without archiving.

## Usage

```
/opsx-sync <change-name>
```

## What it does

- Updates main specs with changes from a delta spec
- Keeps the change open (does not archive it)
- Useful when you want specs to reflect the change but continue working on it

## When to use

- Specs need to stay in sync while a change is still in progress
- You want to share updated specs without archiving
