---
name: pending-job-prediction
description: >-
  Estimate how long a pending Slurm job will wait before starting on RCC, from
  live partition load and resource availability. Use when the user asks "when
  will my job start?", "how long until job X runs?", or why a specific job is
  pending and whether it's worth waiting or switching partitions. Use after a
  basic status check confirms the job is PENDING.
---

# Pending Job Wait Prediction

Estimate how long a pending Slurm job may wait before starting, based on live partition load and resource availability.

## When to use
- User asks "when will my job start?" or "how long until job X runs?"
- User asks "why is my job pending?" with a specific job ID
- User wants to know if it's worth waiting or switching partitions
- Use AFTER basic job status check (scontrol show job) confirms it's PENDING

## Shell commands (prerequisite data collection)

### 1. Parse job request
```bash
scontrol show job <job_id>
```
Extract: `Partition`, `NumNodes`, `NumCPUs`, `MinMemoryNode`, `TresPerNode` (or `ReqGRES`), `TimeLimit`, `RunTime`, `Reason`

### 2. Check partition node availability
```bash
sinfo -N -p <partition> -o "%N|%P|%t|%c|%m|%f|%G|%C"
```
For each node: state, CPU alloc/idle/total, memory, GPUs via GRES.

### 3. Enrich with scontrol (for exact GPU counts)
```bash
scontrol show node -o
```
Parse: `CPUAlloc`, `CPUTot`, `CfgTRES` (for `gres/gpu`), `AllocTRES`, `RealMemory`, `FreeMem`

### 4. Check competing jobs
```bash
squeue -h -p <partition> -o "%i|%t|%M|%l|%D|%j"
```
Identify running jobs (remaining wall time) and other pending jobs (node demand).

## How prediction works

The algorithm:
1. Parse the job's resource request from `scontrol show job`
2. Fetch live partition nodes from `sinfo` + `scontrol`
3. Filter nodes that CAN fit the job (CPU/memory/GPU/GPU type match)
4. Filter nodes that could run it NOW (available resources + not down/drain)
5. Scan running jobs' remaining wall time as "release events"
6. Count competing pending jobs' node demand
7. Compute p50/p75 ETA from release events vs shortage

## Interpreting the output

```
Pending job wait prediction (live Slurm)
Job: 123456 (my_script.sh)
User: janedoe
Partition: gpu
Pending reason: Resources

Requested resources:
- Nodes: 2, CPU per node: 8, Memory per node: 32 GB
- GPU request: 4 GPU/node (A100)

Live partition snapshot:
- Matching nodes: 10/50
- Nodes that could run it now: 0
- Partition CPU utilization: 75.2%
- Other running jobs: 15, Other pending jobs: 8
- Other pending node demand: 24

Estimated wait:
- ETA: ~2h to ~4h
- Median (p50): ~2h
- Conservative (p75): ~4h
```

## Limitations
- Estimate is resource-based; Slurm priority/policy can override actual order
- If fewer matching nodes exist than requested nodes, wait may be much longer than estimated
- Node-constrained jobs (`ReqNodeList`) may wait indefinitely
- Without scontrol enrichment, memory checks are best-effort
- The predictor doesn't account for QOS limits, fairshare, or backfill
