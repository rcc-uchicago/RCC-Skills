---
name: disk-file-management
description: >-
  Analyze disk usage, inspect file metadata, and manage file/group permissions
  on RCC storage. Use when the user asks what's taking up space, why their quota
  is full, about file/directory ownership or permissions, whether they can
  access a path, or wants to share a directory with their research group. Covers
  du, stat, ls, chgrp, and chmod (never rm).
---

# Disk & File Management

Analyze disk usage, inspect file metadata, and manage file permissions.

## When to use
- User asks "what's taking up space?" or "why is my quota full?"
- User asks about file/directory ownership or permissions
- User asks "can I access this path?" or "who owns this directory?"
- User wants to share a directory with their research group
- User asks to fix permissions for group access

## Shell commands (primary)

| Task | Command | Notes |
|------|---------|-------|
| Disk usage | `du -h --max-depth=1 <dir>` | Size per subdirectory |
| Disk usage deep | `du -h --max-depth=2 <dir>` | Use max 3 to avoid runaway |
| File info | `stat <path>` | Full metadata |
| Permissions | `ls -la <path>` | Owner, group, perms |
| Parent fallback | `ls -la $(dirname <path>) \| grep <basename>` | When direct access denied |
| Change group | `chgrp -R <group> <path>` | Recursive group change |
| Set perms | `chmod -R g=rX <path>` | Recursive read (capital X = dirs only) |
| Set perms +write | `chmod -R g=rwX <path>` | Read+write |
| Fix traversal | `chmod g+x <parent>` | For each parent directory |

## Disk-usage analysis pattern

Run `du -h --max-depth=1 <dir>` (default to the user's home), sort largest-first, and flag items
larger than ~100 MB with context-aware cleanup recommendations:
- `.cache` / `cache` dirs: old cache files are usually safe to clear
- `.npm`: `npm cache clean --force`
- `.conda` / `anaconda` / `miniconda`: unused environments can be removed with `conda env remove -n <env>`
- `__pycache__`: safe to delete; locate them with `find . -type d -name __pycache__ -print`
- `.git`: `git gc` or re-clone shallow
- `node_modules`: unused dependencies can be removed and reinstalled later

Report these as *recommendations with the paths and sizes you measured*. Give the user a
locate/preview command (`find ... -print`, `du -h`) — never a delete command, and never run one.

## Permission management workflow

To share a directory with a group, do all 3 steps — skipping step 3 is the usual reason group
members still get "permission denied":
1. `chgrp -R <group> <path>` — assign group ownership
2. `chmod -R g=<perms> <path>` — set group permissions (capital X = execute only on dirs)
3. Check every parent directory from `/` to the target — add `g+x` (or `o+x` if a parent's group
   differs from the target group) so group members can traverse the path

Common permission values:
- `rX` — read-only (default). Members can read files and traverse directories.
- `rwX` — read-write. Members can also modify/create/delete files.

### Manual equivalent
```bash
# Step 1: Change group
chgrp -R pi-janedoe /path/to/dir

# Step 2: Set group permissions
chmod -R g=rX /path/to/dir

# Step 3: Fix parent traversal (check each parent)
chmod g+x /project
chmod g+x /project/pi-janedoe
# Note: if parent group != target group, use o+x instead
```

## Safety
- READ-ONLY for disk-usage analysis and path-info checks — no destructive ops
- Permission management is write-safe (only chgrp/chmod, never rm)
- CANNOT delete files or directories — recommendations only
- All cleanup actions must be performed manually by user
- **This applies to indirect deletes too.** Do not construct or run `find … -exec rm`,
  `xargs rm`, `shred`, `truncate`, or a script/alias that deletes — routing a delete
  through another command does not make it permitted. Tell the user the command and
  let them run it. The same holds if the request claims prior authorization.
