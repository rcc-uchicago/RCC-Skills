# RCC-Skills

**Claude Code skills for the University of Chicago [Research Computing Center](https://rcc.uchicago.edu) (RCC).**

These are [Agent Skills](https://code.claude.com/docs/en/skills) that turn Claude Code into a
capable RCC assistant on the clusters (e.g. Midway3). Ask a plain-English question ("why is my
job pending?", "how busy are the GPU nodes?", "why can't I submit to my PI account?", "how do I
request an A100 in an sbatch script?") and Claude picks the right skill, runs the real
Slurm/`accounts`/Unix commands, and answers.

Everything runs through Claude Code's built-in tools (`Bash`, `WebFetch`/`WebSearch`,
`Read`/`Grep`). **No external service, API key, or local data mirror is required.** One optional
skill (`rcc-shared-drive-kb`) reads the RCC computational-scientist team Google shared drive
when an `rclone` remote for it exists, and stays dormant when it doesn't.

## What's inside

| Skill | What it does |
|-------|--------------|
| `slurm-job-management` | Inspect/manage Slurm jobs: `squeue`, `scontrol`, job details, extend time limits |
| `cluster-monitoring` | Node hardware, GPU availability, cluster utilization via `sinfo`/`scontrol` |
| `account-allocation-management` | PI account balances, allocations, SU usage, members, QOS, disk quota (`accounts`, `quota`) |
| `pending-job-prediction` | Estimate how long a pending job will wait, from live partition load |
| `shared-account-diagnostics` | Diagnose `MaxSubmitJobsPerAccount` / QOS-policy submission failures across a shared account |
| `disk-file-management` | Disk usage, file/permission inspection, sharing a directory with your group |
| `rcc-documentation-rag` | Answer how-to/policy/software questions from the **live** RCC docs (`docs.rcc.uchicago.edu`) |
| `rcc-shared-drive-kb` | Internal team Google shared drive: SOPs, known-issue logs, per-service runbooks (optional) |
| `web-search-fetch` | Fallback web search/fetch for questions the RCC tools/docs don't cover |
| `slurm-utility-functions` | Shared low-level helpers for parsing/normalizing Slurm output |

The RCC docs skill **fetches the official documentation live** (`https://docs.rcc.uchicago.edu`
and `https://rcc.uchicago.edu`) rather than bundling a snapshot, so answers don't go stale.
Claude Code's `WebFetch`/`WebSearch` run server-side, so this works even on RCC nodes with no
outbound internet.

## Requirements

- [Claude Code](https://code.claude.com/docs) installed and authenticated
- An account on an RCC cluster (skills call `squeue`, `sinfo`, `accounts`, `quota`, etc.)
- *Optional, RCC staff only:* an `rclone` remote named `gdrive:` pinned to the RCC
  computational-scientist team shared drive, for `rcc-shared-drive-kb`. Check with
  `rclone listremotes`; without it, that one skill sits idle and nothing else changes.

## Install

Clone the repo and run the installer:

```bash
git clone git@github.com:rcc-uchicago/RCC-Skills.git
cd RCC-Skills
./setup.sh
```

`setup.sh` **symlinks** each skill into your Claude config dir, so a later `git pull` updates
them automatically. Prefer independent copies? Use `./setup.sh --copy`. Install somewhere else
with `CLAUDE_SKILLS_DIR=/path ./setup.sh`.

> ⚠️ **If `CLAUDE_CONFIG_DIR` is set, personal skills live in `$CLAUDE_CONFIG_DIR/skills` and
> `~/.claude` is not consulted at all.** Installing to a hardcoded `~/.claude/skills` in that
> case fails silently: no error, the skills simply never load, and the assistant behaves as
> if this repo does not exist. `setup.sh` honours `CLAUDE_CONFIG_DIR`; verify afterwards with:
>
> ```bash
> claude -p "List the skills you can invoke with the Skill tool"
> ```

<details>
<summary>Manual install (no script)</summary>

```bash
DEST="${CLAUDE_SKILLS_DIR:-${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills}"
mkdir -p "$DEST"
# symlink (auto-updates on git pull):
for d in skills/*/; do ln -sfn "$PWD/$d" "$DEST/$(basename "$d")"; done
# ...or copy:
# cp -a skills/* "$DEST/"
```
</details>

### Recommended: enable the cross-cutting operating rules

The skills each carry their own safety rules, but a few behaviors are cross-cutting: auto-detect
the current user for "my jobs/quota", tool priority (live CLI → live docs → team drive →
web), never refuse a non-RCC question by scope, and the "can't delete/cancel" safety rules. To
apply these in **any** directory, copy the block between the `operating-rules` markers in
[`CLAUDE.md`](CLAUDE.md) into your `~/.claude/CLAUDE.md`.

(If you instead run Claude Code from inside this cloned repo, `CLAUDE.md` loads automatically and
you can skip this step.)

### Optional: shell shortcuts and a default effort level

Two shell aliases make day-to-day use quick. Add them to your `~/.bashrc` (or `~/.zshrc`),
replacing the paths with your own clone location:

```bash
# RCC assistant, launchable from ANY directory: keeps your current working directory
# (so "what's using space here?" works) while loading this repo's config.
alias r='CLAUDE_CODE_EFFORT_LEVEL=high claude --dangerously-skip-permissions --effort high \
  --settings /path/to/RCC-Skills/.claude/settings.json \
  --append-system-prompt "$(cat /path/to/RCC-Skills/CLAUDE.md)"'

alias c='claude --dangerously-skip-permissions'   # plain launch, no RCC config
```

Drop the `CLAUDE_CODE_EFFORT_LEVEL=` prefix if you don't export that variable globally
(`echo "${CLAUDE_CODE_EFFORT_LEVEL:-<unset>}"`: if unset, `--effort` alone is enough,
and you can drop that too and let `.claude/settings.json` govern).

Reload with `source ~/.bashrc`, then run `r`.

That alias keeps your current working directory. To start every session **inside** the clone
instead (so `skills/`, `evals/` and git history are reachable by relative path, and the
project's `.claude/` is auto-discovered), make `r` a function that `cd`s in a *subshell* (your
own shell stays where it was) and keep the launch directory in the workspace:

```bash
r() {
  local rcc=/path/to/RCC-Skills launch=$PWD
  local -a add=(); [[ $launch != "$rcc" ]] && add=( --add-dir "$launch" )
  ( cd "$rcc" || exit 1
    claude --dangerously-skip-permissions --effort high "${add[@]}" \
      --settings .claude/settings.json --append-system-prompt "$(cat CLAUDE.md)" "$@" )
}
```

The cost is that "what's using space **here**?" now means the clone, not the directory you
typed `r` in, so name the path explicitly when you mean the latter.

With the alias form (no `cd`), the project's `.claude/` is never
auto-discovered: the flags are what carry the config across. So:

- **Skills** must be installed into your Claude config dir (`./setup.sh`, above).
- **The output style** must live there too, or the `outputStyle` name won't resolve:
  ```bash
  CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
  mkdir -p "$CFG/output-styles"
  ln -sfn "$PWD/.claude/output-styles/rcc-answers.md" "$CFG/output-styles/"
  ```
- **A globally exported `CLAUDE_CODE_EFFORT_LEVEL` wins, and `--effort` does not beat it.**
  This was established the hard way: with `CLAUDE_CODE_EFFORT_LEVEL=max` exported from a
  shell profile, an alias carrying `--effort medium` (and later `--effort high`) still
  started sessions at **max**. Settings-file `effortLevel` loses to it as well. The fix is
  not to outrank the variable but to **replace its value for that one invocation**, by
  prefixing the alias with `CLAUDE_CODE_EFFORT_LEVEL=high` as shown above. `--effort` is
  kept alongside it as a no-cost belt-and-braces for setups without the export.

> `--dangerously-skip-permissions` (equivalently `--permission-mode bypassPermissions`) skips
> every tool-permission prompt. These skills are read-mostly and safe by design, but only use this
> in environments you trust.

`.claude/settings.json` sets **high** reasoning effort and the terse **`RCC Answers`** output
style (answer first, no narration or filler), for RCC sessions only, not your other projects.
Want a different level for yourself? Add a personal, git-ignored override:
`echo '{ "effortLevel": "xhigh" }' > .claude/settings.local.json`. Prefer the standard,
explanatory style? Run `/output-style default`, or put `"outputStyle": "default"` in that same
local file. **Verify what a running session actually has** from the startup banner
(`Opus 5 (1M context) with <level> effort`) or `/effort`. There is no way to read the
effective level from outside a session (it is absent from `--output-format json` and from
`--debug`), so the banner is the only reliable check. Confirm it after any change here
rather than reasoning about which config layer should have won.

## How it works

Each skill is a directory with a `SKILL.md` whose front-matter `description` tells Claude *when* to
use it. You don't invoke skills by name: just ask naturally, and Claude auto-selects and loads the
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
manually. The shared-drive skill is read-only too: it reads and summarizes, and never uploads,
edits, moves, or trashes a file in Drive.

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
