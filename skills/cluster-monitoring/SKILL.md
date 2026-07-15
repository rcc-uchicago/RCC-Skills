---
name: cluster-monitoring
description: >-
  Inspect RCC cluster node hardware, GPU availability, and utilization. Use when
  the user asks how busy the cluster is, which GPU nodes are free or most used,
  what hardware or GPU a node has, what partitions exist, or "is this a GPU
  node?". Covers `sinfo` and `scontrol show node`, node-state classification, and
  GPU detection from GRES/features.
---

# Cluster Monitoring

Inspect node hardware, GPU status, and cluster utilization on RCC systems.

## When to use
- User asks about cluster utilization or how busy the cluster is
- User asks about a specific node's hardware (GPU type, CPU count, memory)
- User asks about GPU utilization or "which GPU nodes are free/used"
- User asks about partitions available
- User asks "is this a GPU node?"

## Shell commands (primary)

| Task | Command | Notes |
|------|---------|-------|
| Cluster nodes | `sinfo -N -o "%N\|%P\|%t\|%c\|%m\|%f\|%G\|%C"` | Full node list with states |
| Partition info | `sinfo -o "%P %a %l %D %T %N"` | All partitions |
| Partition info rcchelp | `rcchelp sinfo -p <partition>` | Prettier RCC wrapper |
| Node details | `scontrol show node <node>` | Per-node metadata |
| Node details batch | `scontrol show node -o` | All nodes one-line |
| GPU nodes | `sinfo -N -p gpu` | Nodes in gpu partition |
| Online nodes | `sinfo -N -t idle,mix,alloc` | Excludes down/drain |

## Building a cluster snapshot from `sinfo`

There is no single summary command — produce it by aggregating `sinfo` output yourself:

```bash
sinfo -N -o "%N|%P|%t|%c|%m|%f|%G|%C"   # one row per node
```
For each node row: classify the state (busy/idle/down — see below), read `%C` as
`alloc/idle/other/total` CPUs, and parse `%G` (GRES) for GPU count/type. Then aggregate:
- **total / busy / idle / down** node counts (by state class)
- **CPU %** = Σ alloc CPUs / Σ total CPUs across nodes
- **GPU %** = Σ allocated GPUs / Σ total GPUs (use `scontrol show node -o` → `AllocTRES`/`CfgTRES`
  `gres/gpu` for exact GPU allocation; `%G` alone gives only configured totals)
- optional **per-partition breakdown**: group rows by `%P`

For "top GPU-utilized nodes", filter to GPU nodes, compute each node's GPU alloc %, sort desc.

## Interpreting node states

Severity order (used in sorting):
```
idle(1) < comp(2) < mix(3) < alloc(4) < resv(5) < drng(6) < drain(6) < maint(7) < down(8)
```

**Busy** (counts as utilization): alloc, mix, comp, drng, drain, resv, maint
**Unavailable** (can't run jobs): down, drain, drng, maint, fail, unknown, pow_up, reboot

## GPU detection logic

A node is GPU-backed when:
1. `gpu_total > 0` from GRES parsing (e.g., `gpu:a100:4` → 4 GPUs)
2. Keywords in partitions/features/GRES: `gpu`, `a100`, `h100`, `h200`, `v100`, `a40`, `l40`, `l4`, `t4`, `rtx`, `mi300`, etc.

GPU type inferred from (in priority order):
1. GRES pattern `gpu:<model>:<count>` — most reliable
2. Feature names containing known GPU model strings
3. Generic "GPU" if only presence detected

## GPU type candidates (checked in order)
```
h200, h100, a100, a40, a30, v100, p100, k80, t4, l40, l4,
rtx6000, rtx5000, rtx4090, rtx3090, rtx2080, rtx,
mi300, mi250, mi200, mi100, tesla
```

## Key patterns

### 1. Cluster utilization
```
"how busy is the cluster?"
→ sinfo -N -o "%N|%P|%t|%c|%m|%f|%G|%C"   (+ scontrol show node -o for exact GPU alloc)
→ aggregate per "Building a cluster snapshot" above
→ Report: total nodes, busy/idle/down counts, CPU%, GPU%
```

### 2. Node hardware check
```
"what GPU does midway3-0602 have?"
→ scontrol show node midway3-0602
→ Read Gres / CfgTRES (gpu type+count), CPUTot, RealMemory, Partitions, State
→ if scontrol denied/sparse, fall back to: sinfo -N -n midway3-0602 -o "%N|%P|%t|%c|%m|%f|%G"
```

### 3. GPU utilization ranking
```
"which gpu nodes are most used?"
→ sinfo -N -p gpu -o "%N|%P|%t|%G|%C" + scontrol show node -o (AllocTRES gres/gpu)
→ compute each node's GPU alloc %, sort desc, show partition + GPU type
```

## Safety
- READ-ONLY — all data from live Slurm commands
- No modifications to the system
