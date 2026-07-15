---
name: slurm-utility-functions
description: >-
  Low-level helpers for parsing and normalizing Slurm output — node names and
  states, memory and time formats, GPU detection from GRES/features, TRES
  parsing, and percentage/ETA formatting. Use as a building-block reference when
  directly parsing squeue/sinfo/scontrol output for the cluster-monitoring,
  slurm-job-management, or pending-job-prediction skills.
---

# Slurm Utility & Parsing Functions

Low-level helpers for parsing, normalizing, and analyzing Slurm output. These are the building blocks behind the higher-level skills.

## When to use
- Parsing Slurm command output when using shell commands directly
- Normalizing node names, states, or NULL-like values
- Converting Slurm time/memory formats to standard units
- Detecting GPU types from GRES or features

## Text normalization

### Null normalization
Slurm often emits `(null)`, `null`, `n/a`, `none` as values. In shell:
```bash
# Check if a value is effectively empty
value="(null)"
if [[ "$value" =~ ^(\(null\)|null|n/a|none)$ ]]; then value=""; fi
```

### Comma-separated values
```bash
# Split comma-separated into trimmed items
IFS=',' read -ra items <<< "$csv_string"
```

### Safe integer extraction
```bash
# Extract first number from noisy text
echo "$text" | grep -oP '-?\d+' | head -1
```

### Canonical node name
Strip domain and lowercase:
```bash
node_name=$(echo "$node_name" | cut -d. -f1 | tr '[:upper:]' '[:lower:]')
```

## Node state handling

### Normalize state strings
| Slurm raw | Normalized |
|-----------|-----------|
| `allocated` | `alloc` |
| `mixed` | `mix` |
| `completing` | `comp` |
| `draining` | `drng` |
| `drained` | `drain` |
| `maintenance` | `maint` |
| `reserved` | `resv` |

Strip trailing `*` and `+reason` suffixes: `idle+*` → `idle`.

### State severity (highest wins when merging)
```
unknown(0) < idle(1) < comp(2) < mix(3) < alloc(4) < resv(5)
< drng(6) = drain(6) < maint(7) < down(8)
```

### Busy states (count toward utilization)
`alloc`, `mix`, `comp`, `drng`, `drain`, `resv`, `maint`

### Unavailable states (cannot run jobs)
`down`, `drain`, `drng`, `maint`, `fail`, `unknown`, `pow_up`, `reboot`

## GPU detection

### Keywords indicating GPU presence
```
gpu, a100, a40, a30, h100, h200, v100, p100, k80, t4, l4, l40,
rtx, tesla, mi100, mi200, mi250, mi300
```

### Parse GPU count from GRES
GRES patterns like `gpu:a100:4` or `gpu:4`:
```bash
# Extract total GPU count from GRES
echo "$gres" | grep -oP 'gpu(?::[^,:()]+)?:\d+' | grep -oP '\d+$' | paste -sd+ | bc
```

### Detect GPU type (priority order)
1. GRES model: `gpu:<model>:<count>` — e.g., `gpu:a100:4` → `A100`
2. Feature name match against known GPU type candidates (see below)
3. Generic "GPU" if only presence is detected

GPU type candidates checked in order:
```
h200, h100, a100, a40, a30, v100, p100, k80, t4, l40, l4,
rtx6000, rtx5000, rtx4090, rtx3090, rtx2080,
mi300, mi250, mi200, mi100, tesla
```

### GPU type matching
For fuzzy matching (e.g., checking if a job's requested GPU type is available):
```bash
# Substring match works both ways
request="a100"
available="a100-sxm4"
if echo "$available" | grep -qi "$request" || echo "$request" | grep -qi "$available"; then
    echo "match"
fi
```

## Memory parsing

### Parse Slurm memory to MB
```
64G     → 65536 MB
4000M   → 4000 MB
4000Mc  → 4000 MB (c = per CPU core)
2T      → 2097152 MB
```

```bash
# Convert Slurm memory text to MB
parse_mem_to_mb() {
    local value=$(echo "$1" | tr '[:lower:]' '[:upper:]')
    local num=$(echo "$value" | grep -oP '^\d+(?:\.\d+)?')
    local unit=$(echo "$value" | grep -oP '[KMGTP]')
    case "$unit" in
        K) echo "$num / 1024" | bc -l | xargs printf "%.0f" ;;
        M) echo "$num" ;;
        G) echo "$num * 1024" | bc -l | xargs printf "%.0f" ;;
        T) echo "$num * 1048576" | bc -l | xargs printf "%.0f" ;;
        *) echo "$num" ;;
    esac
}

# Extract memory from TRES
echo "$tres" | tr ',' '\n' | grep '^mem=' | cut -d= -f2
```

### Parse TRES memory
```bash
# Extract memory from TRES string like "mem=64G,gres/gpu=4"
mem=$(echo "$tres" | tr ',' '\n' | grep '^mem=' | cut -d= -f2)
```

### Parse GPU from TRES
```bash
# Extract GPU count from TRES string
echo "$tres" | tr ',' '\n' | grep 'gres/gpu' | grep -oP '\d+$'
```

## Time parsing

### Parse Slurm time to minutes
```
01:20:00      → 80 minutes
2-00:00:00    → 2880 minutes
UNLIMITED     → 0 minutes
```

```bash
parse_time_to_minutes() {
    local t="$1"
    local minutes=0
    if [[ "$t" == "UNLIMITED" || "$t" == "NOT_SET" || "$t" == "N/A" ]]; then
        echo 0; return
    fi
    if [[ "$t" == *-* ]]; then
        local days=$(echo "$t" | cut -d- -f1)
        t=$(echo "$t" | cut -d- -f2-)
        minutes=$((10#$days * 1440))
    fi
    local IFS=':'
    read -ra parts <<< "$t"
    # 10# forces base-10 so zero-padded fields (08, 09) aren't misread as invalid octal
    case ${#parts[@]} in
        3) echo $((minutes + 10#${parts[0]} * 60 + 10#${parts[1]} + 10#${parts[2]} / 60)) ;;
        2) echo $((minutes + 10#${parts[0]} + 10#${parts[1]} / 60)) ;;
        1) echo $minutes ;;
        *) echo 0 ;;
    esac
}
```

## Percentage formatting

```bash
# Calculate percentage, handle division by zero
calc_pct() {
    if [[ $2 -le 0 ]]; then
        echo "n/a"
    else
        printf "%.1f%%" "$(echo "scale=1; $1 * 100 / $2" | bc -l)"
    fi
}

# Format minutes to human-readable ETA
# 0 → "ready now", 80 → "~1h 20m", 2880 → "~2d"
format_eta() {
    local min=$1
    if [[ -z "$min" || "$min" -le 0 ]]; then
        echo "ready now"; return
    fi
    min=$(echo "scale=0; ($min + 0.5)/1" | bc)
    local days=$((min / 1440))
    local hours=$(((min % 1440) / 60))
    local mins=$((min % 60))
    local parts=""
    [[ $days -gt 0 ]] && parts+="${days}d "
    [[ $hours -gt 0 ]] && parts+="${hours}h "
    [[ $days -eq 0 && $mins -gt 0 ]] && parts+="${mins}m"
    echo "~${parts% }"
}

# Format memory MB to GB string
format_memory_gb() {
    if [[ $1 -le 0 ]]; then
        echo "unknown"
    else
        echo "$(printf "%.1f" "$(echo "scale=1; $1 / 1024" | bc -l)") GB"
    fi
}
```

## Booleans

```bash
# Coerce string to boolean in shell
coerce_bool() {
    case "$(echo "$1" | tr '[:upper:]' '[:lower:]')" in
        1|true|yes|on|y) return 0 ;;
        *) return 1 ;;
    esac
}
```

## Key constants

```
TOOL_CMD_TIMEOUT = 25 seconds   # cap long-running Slurm queries
```
