---
description: Run one paced chunk of an eval tier (never a whole tier — a burst exhausts the 5-hour usage window)
argument-hint: <tier> [case-ids|categories]
allowed-tools: Bash(make:*), Bash(python3:*), Bash(cp:*), Bash(mkdir:*), Bash(git status:*)
---

## Context

- Repo state: !`git -C /home/youzhi/RCC-Skills status --short`
- Case counts: !`for f in /home/youzhi/RCC-Skills/evals/datasets/*.jsonl; do printf "%s %s\n" "$(basename $f .jsonl)" "$(grep -c '^{' $f)"; done`
- Results already on disk: !`ls /home/youzhi/RCC-Skills/evals/results/ 2>/dev/null`

## Your task

Run **one chunk** of the `$1` eval tier. If `$2` is given, it is the `RCC_EVAL_CASES` value
(comma-separated case ids or categories); otherwise pick the next ~6 unmeasured cases for that
tier by comparing the dataset against `evals/results/`.

Launch it in the background with exactly these settings, and do not raise the volume:

```bash
export RCC_EVAL_MODEL=claude-opus-5   # pinned: an unpinned run measures the day's default
export RCC_EVAL_CONCURRENCY=2
export RCC_EVAL_PACE=25               # seconds BETWEEN launches
export RCC_EVAL_REPEATS=3             # majority verdict; a single sample cannot see flakiness
export RCC_EVAL_CASES=<the chunk>
make $1
```

Then report only: pass/total, per-case `pass_frac` for anything that failed, the dropped count,
and the cost. Nothing else.

## Rules that are not negotiable

- **Never run a full tier.** `PACE` bounds the *rate*; only a short `RCC_EVAL_CASES` list bounds
  the *volume*, and volume is what exhausts the window. 90 runs did exactly that on 2026-09-04:
  24/30 cases dropped and the run took 107 minutes to produce nothing.
- **A tier where every case shows `cost $0.00` is a cap artifact, not a regression.** Discard it.
- **Never edit `skills/` or `CLAUDE.md` while a run is in flight** — the sandbox *symlinks*
  `skills/`, so an edit mid-run silently changes what is being measured.
- Copy the result JSON somewhere dated before the next chunk overwrites `evals/results/<tier>.json`.
