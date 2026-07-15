---
name: shared-account-diagnostics
description: >-
  Diagnose shared-PI-account Slurm submission failures on RCC — especially
  MaxSubmitJobsPerAccount and "Job violates accounting/QOS policy". Use
  immediately when sbatch/sinteractive fails with these errors, or the user
  says "I have no jobs but can't submit". Inspects the whole account queue
  across all users sharing the account, not just the current user.
---

# Shared Account Diagnostics

Diagnose shared-PI-account Slurm submission failures — especially `MaxSubmitJobsPerAccount` and `Job violates accounting/QOS policy`.

## When to use
CRITICAL — use IMMEDIATELY when user reports:
- `sbatch`/`sinteractive` fails with `MaxSubmitJobsPerAccount`
- `Job violates accounting/QOS policy`
- Any shared-account submission failure
- User says "I have no jobs but can't submit"

## Shell commands (primary)

### 1. Full account queue
```bash
squeue -h -A pi-<account> -o "%i|%u|%T|%P|%R|%j"
```
Pipe options: `-p <partition>` to filter by partition.

This shows ALL jobs from ALL users sharing the account — not just the current user.

### 2. Parse and analyze
From the output, identify:
- **State counts**: How many RUNNING vs PENDING
- **User distribution**: Who owns the jobs (may be other lab members)
- **Pending reasons**: Especially `ReqNodeNotAvail, UnavailableNodes:<node>`
- **Stuck jobs**: PENDING with unavailable node references — consume quota but will never run

### 3. QOS limits (supplementary)
```bash
accounts qos -q <qos>   # QOS name matches the partition name on RCC, e.g. gpu, caslake
```
Shows exact limits: `MaxSubmit` (per-account submit cap), `MaxCPUsPU`, `MaxJobsPU`, `MaxWall`, etc.

## Key diagnostic pattern

```
User: "I can't submit a job, getting MaxSubmitJobsPerAccount"

Step 1: squeue -h -A pi-janedoe -p gpu -o "%i|%u|%T|%P|%R|%j"
        (try pi-janedoe first; if empty, retry with the bare name 'janedoe')
        Then aggregate the rows into:
→

Account queue for 'pi-janedoe' on gpu:
- Total queued/running jobs: 25  (max is 20)
- Running: 8
- Pending: 17
- Distinct submitting users: 4
- Top users: bob (10), alice (8), carol (5), you (2)
- Stuck jobs (unavailable nodes): 5
- Example stuck: 111111:bob→midway3-0200, 111112:alice→midway3-0150

Step 2: Explain the situation
→ "Your PI account has 25 jobs in the gpu partition but the limit is 20.
   Four users share this account. 5 jobs are stuck on unavailable nodes
   and consume slots but will never run."

Step 3: Recommended fixes (informational only)
→ Cancel stale/stuck jobs pinned to down nodes
→ Use another PI account if urgent
→ Contact PI to clean up orphaned jobs
→ Contact RCC if limits need review
```

## What NOT to do
- DO NOT start with SU balance check (irrelevant for job-count limits)
- DO NOT start with disk quota (irrelevant)
- DO NOT only check the current user's jobs (other users are likely the cause)
- DO NOT try to cancel/kill jobs (safety restriction)
- DO NOT modify job scripts or QOS limits

## Safety
- INFO only — no destructive actions
- CANNOT cancel, kill, or modify anything
- All remediation is manual by the user
