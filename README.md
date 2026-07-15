# RCC-Skills

**Claude Code skills for the University of Chicago [Research Computing Center](https://rcc.uchicago.edu) (RCC).**

These are [Agent Skills](https://code.claude.com/docs/en/skills) that turn Claude Code into a
capable RCC assistant on the clusters (e.g. Midway3). Ask a plain-English question — "why is my
job pending?", "how busy are the GPU nodes?", "why can't I submit to my PI account?", "how do I
request an A100 in an sbatch script?" — and Claude picks the right skill, runs the real
Slurm/`accounts`/Unix commands, and answers.

Everything runs through Claude Code's built-in tools (`Bash`, `WebFetch`/`WebSearch`,
`Read`/`Grep`). **No external service, API key, or local data mirror is required.**

## What's inside

| Skill | What it does |
|-------|--------------|
| `slurm-job-management` | Inspect/manage Slurm jobs — `squeue`, `scontrol`, job details, extend time limits |
| `cluster-monitoring` | Node hardware, GPU availability, cluster utilization via `sinfo`/`scontrol` |
| `account-allocation-management` | PI account balances, allocations, SU usage, members, QOS, disk quota (`accounts`, `quota`) |
| `pending-job-prediction` | Estimate how long a pending job will wait, from live partition load |
| `shared-account-diagnostics` | Diagnose `MaxSubmitJobsPerAccount` / QOS-policy submission failures across a shared account |
| `disk-file-management` | Disk usage, file/permission inspection, sharing a directory with your group |
| `rcc-documentation-rag` | Answer how-to/policy/software questions from the **live** RCC docs (`docs.rcc.uchicago.edu`) |
| `web-search-fetch` | Fallback web search/fetch for questions the RCC tools/docs don't cover |
| `time-sensitive-queries` | Handle recency-sensitive questions (stocks/weather/news) with fresh sources |
| `slurm-utility-functions` | Shared low-level helpers for parsing/normalizing Slurm output |

The RCC docs skill **fetches the official documentation live** (`https://docs.rcc.uchicago.edu`
and `https://rcc.uchicago.edu`) rather than bundling a snapshot, so answers don't go stale.
Claude Code's `WebFetch`/`WebSearch` run server-side, so this works even on RCC nodes with no
outbound internet.

## Requirements

- [Claude Code](https://code.claude.com/docs) installed and authenticated
- An account on an RCC cluster (skills call `squeue`, `sinfo`, `accounts`, `quota`, etc.)

## Install

Clone the repo and run the installer:

```bash
git clone git@github.com:rcc-uchicago/RCC-Skills.git
cd RCC-Skills
./setup.sh
```

`setup.sh` **symlinks** each skill into `~/.claude/skills/`, so a later `git pull` updates them
automatically. Prefer independent copies? Use `./setup.sh --copy`. Install somewhere else with
`CLAUDE_SKILLS_DIR=/path ./setup.sh`.

<details>
<summary>Manual install (no script)</summary>

```bash
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$DEST"
# symlink (auto-updates on git pull):
for d in skills/*/; do ln -sfn "$PWD/$d" "$DEST/$(basename "$d")"; done
# ...or copy:
# cp -a skills/* "$DEST/"
```
</details>

### Recommended: enable the cross-cutting operating rules

The skills each carry their own safety rules, but a few behaviors are cross-cutting — auto-detect
the current user for "my jobs/quota", tool priority (live CLI → live docs → web), never refuse a
non-RCC question by scope, and the "can't delete/cancel" safety rules. To apply these in **any**
directory, copy the block between the `operating-rules` markers in [`CLAUDE.md`](CLAUDE.md) into
your `~/.claude/CLAUDE.md`.

(If you instead run Claude Code from inside this cloned repo, `CLAUDE.md` loads automatically and
you can skip this step.)

### Optional: shell shortcuts and a default effort level

Two shell aliases make day-to-day use quick. Add them to your `~/.bashrc` (or `~/.zshrc`),
replacing the path with your own clone location:

```bash
alias r='cd /path/to/RCC-Skills && claude --dangerously-skip-permissions'   # jump in AND launch
alias c='claude --dangerously-skip-permissions'                             # launch from anywhere
```

Reload with `source ~/.bashrc`, then just run `r` to drop into the repo and start Claude Code
(or `c` to launch it from any directory).

> `--dangerously-skip-permissions` (equivalently `--permission-mode bypassPermissions`) skips
> every tool-permission prompt. These skills are read-mostly and safe by design, but only use this
> in environments you trust.

To make Claude Code default to a specific **reasoning effort** *only in this directory* — without
changing your global default or any other project — drop an `effortLevel` into a personal,
git-ignored settings file at the repo root:

```bash
mkdir -p .claude
cat > .claude/settings.local.json <<'JSON'
{ "effortLevel": "medium", "ultracode": false }
JSON
```

`effortLevel` accepts `low | medium | high | xhigh`. Add `"ultracode": false` if you run Claude
Code with **ultracode enabled globally** — ultracode forces `xhigh` and would otherwise override
`effortLevel`. `.claude/settings.local.json` is personal and git-ignored by this repo, so it is
never committed; it applies only when Claude Code runs with this directory as the working
directory. (Precedence: CLI flags like `--effort medium` > `.claude/settings.local.json` >
`.claude/settings.json` > `~/.claude/settings.json`.)

## How it works

Each skill is a directory with a `SKILL.md` whose front-matter `description` tells Claude *when* to
use it. You don't invoke skills by name — just ask naturally, and Claude auto-selects and loads the
relevant one. Example:

```
You: which gpu nodes are the most utilized right now?
Claude: (loads cluster-monitoring) → runs sinfo + scontrol → ranks GPU nodes by allocation
```

## Safety

These skills are **read-only by default**. They will **never** delete files or cancel jobs
(`rm`, `scancel`). The only write actions they can take are safe ones: extending a running job's
time limit (`scontrol update ... TimeLimit`) and adjusting group ownership/permissions
(`chgrp`/`chmod`) when you ask to share a directory. Any destructive action is left for you to run
manually.

## Update / uninstall

```bash
# update (if installed via symlink):
git -C /path/to/RCC-Skills pull

# uninstall (run from the repo root; honors CLAUDE_SKILLS_DIR):
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
for d in skills/*/; do rm -rf "$DEST/$(basename "$d")"; done
```

## Contributing

Add a skill by creating `skills/<name>/SKILL.md` with YAML front-matter (`name` matching the
directory, and a `description` that says when to use it), then re-run `./setup.sh`. Keep skills
RCC-specific, command-first, and safe (no destructive operations). Issues and PRs welcome.

---

Maintained by RCC users, for RCC users. Not an official University of Chicago product.
