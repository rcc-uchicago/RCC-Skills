---
name: rcc-documentation-rag
description: >-
  Answer RCC how-to, policy, software, and terminology questions from the
  official RCC documentation, fetched LIVE from the web so answers are never
  stale. Use for "how do I..." questions about RCC usage (sbatch, modules,
  storage, ThinLinc, OnDemand, software), RCC policies/best practices,
  services/grants/workshops, or HPC terminology. Prefer these official RCC sites
  over a general web search.
---

# RCC Documentation (live)

Answer RCC how-to, policy, software, and terminology questions from the **official RCC
documentation**, fetched live with `WebFetch`/`WebSearch`. Do not rely on cached or memorized
doc content — RCC docs change often, so always read the current page.

> Claude Code's `WebFetch` and `WebSearch` run on Anthropic's servers, so they work even on RCC
> compute/login nodes that have no outbound internet of their own. (A local `curl` in `Bash` would
> need node egress and may fail; the native web tools do not.)

## Canonical sources (fetch these directly)

| Source | URL | Use for |
|--------|-----|---------|
| **RCC User Guide** | `https://docs.rcc.uchicago.edu` | Technical how-to: Slurm, storage, connecting, software, tutorials |
| RCC User Guide (mirror) | `https://rcc-uchicago.github.io/user-guide/` | Same content if the custom domain is unavailable |
| **RCC main website** | `https://rcc.uchicago.edu` | Organizational: services, grants, policies, workshops, news, team |

## When to use

- "How to" questions about RCC usage (sbatch, Slurm, modules, storage, ThinLinc, OnDemand, etc.)
- RCC policies, terms of use, or best practices
- RCC services, grant support, workshops, or programs
- HPC terminology explanations
- Beginner tutorials

**Priority:** live CLI commands for real-time data (jobs/nodes/quota) → **these RCC docs** for
how-to/policy → general web search only if the RCC sites don't cover it.

## How to find and read a doc

1. **Locate the page.** Either go straight to a known URL from the topic map below, or search:
   ```
   WebSearch: site:docs.rcc.uchicago.edu <keywords>          # User Guide
   WebSearch: site:rcc.uchicago.edu <keywords>               # main website
   ```
2. **Fetch and read it.**
   ```
   WebFetch("https://docs.rcc.uchicago.edu/<path>/", "extract how to <do the thing>")
   ```
3. **Answer from the fetched content** — cite the specific commands/paths and, when useful, the
   page URL.

### Topic → area map (User Guide, under `https://docs.rcc.uchicago.edu/`)

Section names are stable even when leaf pages move; if a URL 404s, `WebSearch` within
`site:docs.rcc.uchicago.edu` to relocate it.

| Topic | Area |
|-------|------|
| Accounts, allocations, SUs | `accounts/`, `allocations/` |
| Connecting (SSH, ThinLinc, OnDemand) | `connection/` (`connection/ssh/`, `connection/thinlinc/`, `connection/open_ondemand/`) |
| Slurm jobs (batch, interactive, partitions) | `slurm/` (`slurm/sbatch/`, `slurm/sinteractive/`, `slurm/partitions/`, `slurm/faq/`) |
| Storage | `storage/` |
| Moving data (Globus, rclone, CLI, Samba) | `data_transfer/` |
| Sharing data, databases, access control | `data_sharing/` |
| Software & apps (Python, R, MATLAB, TF/PyTorch, Singularity, GROMACS…) | `software/`, `software/apps-and-envs/` |
| Clusters overview, ecosystems | `ecosystems/`, `index` |
| Tutorials (GIS, KICP, MSCA, SDE3) | `tutorials/` |
| Glossary, common mistakes | `glossary/`, `mistakes/` |

## Notes & gotchas

- **Redirects:** if `WebFetch` reports that a URL redirects to a different host, fetch the reported
  redirect target URL directly.
- **First-time permission:** Claude Code may ask to approve the domain the first time. Approving
  `docs.rcc.uchicago.edu` and `rcc.uchicago.edu` lets subsequent fetches run without prompts.
- **Clean output:** the source is MkDocs/Jekyll — never echo raw kramdown/Jekyll attributes like
  `{:target="_blank"}` or `{: .class}` into answers.
- For **live data** (jobs, quotas, nodes) use the Slurm/`accounts` CLI skills, not the docs.
