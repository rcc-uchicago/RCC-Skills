---
name: slurm-job-management
description: >-
  Monitor, inspect, and manage Slurm jobs on RCC (UChicago Research Computing
  Center) clusters. Use when the user asks about their own or another user's
  jobs, jobs in a partition or on a node, details of a specific job ID, why a
  job is pending or failing, or wants to extend a running job's time limit.
  Covers squeue, scontrol, sacct, and `accounts jobs`.
---

# Slurm Job Management

Monitor, inspect, and manage Slurm jobs on RCC clusters.

## When to use
- User asks about their jobs or another user's jobs
- User asks about jobs in a specific partition or on a specific node
- User asks for details about a specific job
- User wants to extend a running job's time limit

## Shell commands (primary)

| Task | Command | Notes |
|------|---------|-------|
| Current user | `whoami` | Always call this first for "my" queries |
| User's jobs | `squeue -u <user>` | Shows all jobs for one user |
| Job details | `scontrol show job <job_id>` | Full job metadata |
| Partition jobs | `squeue -p <partition>` | All jobs in a partition |
| Node jobs | `squeue -w <node>` | All jobs on a specific node |
| Job accounting | `accounts jobs -a <pi-account>` | Recent job history for a PI account |
| Job history (user) | `sacct -u <user>` | Per-user job history (add `-S <YYYY-MM-DD>` to widen the window) |
| Extend job | `scontrol update JobID=<id> TimeLimit=<new>` | Safe write operation |

## Key patterns

### 1. Automatic user detection
```
"check my running jobs"
→ whoami → "janedoe"
→ squeue -u janedoe
→ Display results
```
Never ask for their username — detect it automatically.

### 2. Interpreting scontrol show job output
Key fields when diagnosing a pending/failing job:
- `JobState=RUNNING|PENDING|FAILED` — current state
- `Reason=(Resources)|(Priority)|(ReqNodeNotAvail,UnavailableNodes:...)` — why pending
- `Partition=gpu` — target partition
- `NumNodes=2 NumCPUs=16 MinMemoryNode=32G TresPerNode=gpu:a100:4` — requested resources
- `UserId=janedoe` — who submitted
- `TimeLimit=4-00:00:00 RunTime=01:30:00` — time info

### 3. Common pending reasons
- `(Resources)` — waiting for available resources (normal)
- `(Priority)` — lower priority than other queued jobs
- `(ReqNodeNotAvail,UnavailableNodes:midway3-0200)` — pinned to a down node
- `(QOSMaxCpuPerUserLimit)` — user hit QOS CPU limit
- `(MaxSubmitJobsPerAccount)` — account hit job-count limit (see shared-account-diagnostics skill)

### 4. Job extension
- Absolute: `scontrol update JobID=123456 TimeLimit=4-00:00:00`
- Relative: `scontrol update JobID=123456 TimeLimit=+02:00:00` (adds 2 hours)

## Safety
- CANNOT cancel/kill jobs (scancel)
- CAN extend time limit (scontrol update is safe)
- INFO only unless noted otherwise
