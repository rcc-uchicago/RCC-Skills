---
name: account-allocation-management
description: >-
  Check RCC PI account balances, allocations, storage, SU usage, members, QOS
  limits, and disk quotas. Use when the user asks about their SU/account
  balance, allocations, who used SUs, who is in their PI account, QOS limits, or
  disk quota. Covers the `accounts` CLI and `quota`. For MaxSubmitJobsPerAccount
  errors use the shared-account-diagnostics skill instead.
---

# Account & Allocation Management

Check PI account balances, allocations, storage, SU usage, members, and QOS limits.

## When to use
- User asks about their account balance or SU balance
- User asks about allocations or storage allocations
- User asks about SU usage or who used SUs
- User asks about accounts they belong to or who is in their PI account
- User asks about QOS limits or allocation cycles
- User asks about disk quota
- WARNING: For MaxSubmitJobsPerAccount errors, use shared-account-diagnostics skill instead

## Shell commands (primary)

| Task | Command | Notes |
|------|---------|-------|
| Current user | `whoami` | Always for "my" queries |
| Account balance | `accounts balance -a pi-<name>` | SU balance |
| Allocations | `accounts allocations -a pi-<name>` | Allocation history |
| Storage | `accounts storage -a pi-<name>` | Storage/CPP info |
| SU usage | `accounts usage -a pi-<name>` | Consumption details |
| SU usage user | `accounts usage --user <user>` | Per-user SU usage (long-form `--user`) |
| SU usage breakdown | `accounts usage -a pi-<name> -bypartition` | Per-partition breakdown (also `-byuser`, `-byjob`) |
| List accounts | `accounts list` | Current user's accounts (no per-user flag) |
| Account members | `accounts members -a pi-<name>` | Group members |
| QOS info | `accounts qos` or `accounts qos -q <qos>` | Per-QOS limits (QOS names match partition names, e.g. `gpu`) |
| Low balances | `accounts checkbalance` | Accounts low on SUs |
| Allocation cycles | `accounts cycles` | Available cycle names |
| Disk quota | `quota -u <user>` | Disk usage/quota |

## Key patterns

### 1. Automatic user detection
```
"check my accounts"
→ accounts list            # no username needed — lists the current user's accounts
→ Display results
```
For PI-account commands (balance, allocations, storage, members, usage), run `whoami` first and
use `pi-<user>` (the bare `<user>` also works).

### 2. PI account name flexibility
Both `pi-janedoe` and `janedoe` work. The system tries `pi-{name}` first, falls back to `{name}`. This applies to: balance, allocations, storage, members, jobs.

### 3. QOS limit diagnosis
When user hits QOS limits:
```
"why can't I submit?"
→ accounts qos -q gpu
→ Check: MaxSubmitJobsPerUser, MaxCpuPerUser, MaxJobsPerUser, MaxWallDurationPerJob
→ Check: MaxSubmitJobsPerAccount (if shared account)
```
QOS limits are often per-partition-per-QOS, so jobs in one partition don't affect another.

### 4. PI account SU balance check
```
accounts balance -a pi-janedoe

Account            Balance   Available    Used
pi-janedoe         500,000     350,000  150,000
```

### 5. Disk quota check with recommendations
```
quota -u janedoe

Disk quotas for user janedoe (uid 12345):
Filesystem    blocks   quota   limit   grace
/home          500M     1G      1.1G    none
/project        50G    100G     110G    7days
```
If near limit, use the disk-file-management skill for analysis.

## Related skills
- **shared-account-diagnostics** — for `MaxSubmitJobsPerAccount` / QOS policy submission failures.
- **disk-file-management** — for analyzing what is consuming a full quota.
