# Changelog Guide

## Format

The project changelog follows a date-based format with categorized entries:

```markdown
## YYYY-MM-DD HH:MM - Description

### Category
- **Bold item**: Details of the change
```

## Categories

| Category | When to Use |
|---|---|
| Security | Credential handling, permissions, auth flow changes |
| Bug Fixes | Corrections to existing behavior |
| Robustness | Encoding, error handling, edge case improvements |
| Code Quality | Dead code removal, refactoring, style fixes |
| Features | New commands, analysis categories, action types |
| Dependencies | Added, removed, or updated packages |
| Documentation | Doc changes worth noting |
| Audit Artifacts | Reports and analysis outputs |

## Rules

1. Every functional code change gets a changelog entry
2. Entries are in reverse chronological order (newest first)
3. Bold the item name, then describe what changed and why
4. Include affected function or file names when relevant
5. Group related changes under the same date heading
