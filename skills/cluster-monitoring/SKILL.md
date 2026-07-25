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

## GPU model strings recognized when parsing GRES/features

> ⚠️ **This is a parsing vocabulary, not an inventory.** It tells you which strings to
> *recognize* in live output. Never answer "what GPUs are available?" by reading this
> list back — answer from the fields below.

```
h200, h100, a100, a40, a30, v100, p100, k80, t4, l40, l4,
rtx6000, rtx5000, rtx4090, rtx3090, rtx2080, rtx,
mi300, mi250, mi200, mi100, tesla
```

## Answering "what GPU types are available?"

**`%G` (GRES) alone is not enough on RCC.** Most Midway3 GPU nodes report an *untyped*
`gpu:2` / `gpu:4` in GRES — the model name lives in the node **features** (`%f`) instead.
A GRES-only answer therefore under-reports the cluster badly. Read both:

```bash
sinfo -N -h -o "%N|%P|%f|%G"     # features carry the model; GRES carries the count
```

Then, per node: take the model from `%f` when GRES is untyped, from `gpu:<model>:<n>`
when it is typed.

> **Count nodes, not rows.** `sinfo -N` emits one row *per node per partition*, so a node
> in two partitions appears twice. De-duplicate on the node name before reporting counts,
> or you will roughly double every total.

## Report only what the command returned

Enumerations are where this goes wrong. When listing GPU types, partitions, node names,
or features:

- Every item you name must come from the output of a command you just ran — but do read
  *all* the relevant fields first (`%f` as well as `%G`) before concluding something is
  absent. Under-reporting from a too-narrow query is as wrong as inventing.
- Do not pad a list with models, partitions, or hardware you did not observe, and do not
  fill gaps from prior knowledge of what RCC "usually" has.
- If the output is empty or a field is unset, say so — an empty result is a valid answer.
- Say which field each item came from (e.g. "a30 — from `gpu:a30:4` in GRES; h100 — from
  the node feature list") so the provenance of every item is visible.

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
