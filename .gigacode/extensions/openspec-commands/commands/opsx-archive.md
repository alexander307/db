# /opsx-archive

Archive a completed OpenSpec change.

## Usage

```
/opsx-archive <change-name>
/opsx-archive
```

## What it does

- Merges spec deltas from the change into main specs
- Moves the change to `openspec/changes/archive/`
- Updates the main specs to reflect the implemented changes

## Steps

1. Resolve the change name (argument or current git branch)
2. Validate the change is complete (all tasks done)
3. Apply spec deltas to `openspec/specs/`
4. Move the change directory to `openspec/changes/archive/`
5. Clean up any temporary files

## Notes

- Only archive changes that are fully implemented
- Run validation before archiving if available
