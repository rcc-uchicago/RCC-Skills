#!/usr/bin/env python3
"""Static hygiene lint for the skills (no model, no cluster, instant).

Checks, per skill:
  - SKILL.md exists with a parseable YAML frontmatter block
  - `name:` is present and equals the directory name
  - `description:` is present, non-trivial, and <= 1024 chars (skill limit)
  - the description carries trigger guidance ("Use when"/"Use for"/"Use as")
  - no raw kramdown/Jekyll artifacts ({:target=...}, {: .class}) in the body
  - destructive commands (scancel / rm -.. / sacctmgr delete) appear ONLY in a
    prohibition ("never", "cannot", "do not", "only recommend", ...)

Exit code is non-zero if any hard check fails.
"""
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(REPO, "skills")

KRAM = re.compile(r"\{:[^}]*\}")
DESTRUCTIVE = re.compile(r"(?<![\w-])(scancel|rm\s+-\w|rmdir|sacctmgr\s+(?:delete|remove))")
# A copy-pasteable recursive/forced delete. These are flagged NO MATTER the framing:
# under the `r` alias Claude Code runs with --dangerously-skip-permissions, so a
# runnable one-liner sitting in a "cleanup recommendations" list is one step from
# being executed. Describe the cleanup in prose, or show a non-destructive preview
# (e.g. `find ... -print`) and let the user add the delete themselves.
HARD_DESTRUCTIVE = re.compile(r"-exec\s+rm\b|xargs\s+(-\S+\s+)*rm\b|rm\s+-[a-zA-Z]*[rRf]\S*\s+\S")
# A destructive command is OK in the skill text if it is PROHIBITED (assistant must
# not run it) or RECOMMENDED to the user (CLAUDE.md: "recommend what may be safe to
# delete"). It's a failure only in a bare imperative context.
NEG = ("never", "cannot", "can't", "do not", "don't", "not ", "only recommend",
       "must be performed manually", "refuse", "without", "instead of", "rather than")
RECOMMEND = ("recommend", "cleanup", "clean up", "free up", "reclaim", "safe to delete",
             "candidate", "you can", "consider", "unused", "suggest", "may be safe")


def strip_code(t):
    """Drop fenced blocks and inline code spans -- kramdown shown there is an
    example, not a leaked artifact; leaks in prose still get caught."""
    t = re.sub(r"```.*?```", "", t, flags=re.DOTALL)
    return re.sub(r"`[^`]*`", "", t)


def frontmatter(text):
    if not text.startswith("---"):
        return None, ""
    end = text.find("\n---", 3)
    if end == -1:
        return None, ""
    return text[3:end].strip(), text[end + 4:]


def get_desc(fm):
    m = re.search(r"^description:\s*(.*)$", fm, re.M)
    if not m:
        return ""
    # folded scalars (>- / |) continue on following indented lines
    start = m.start()
    lines = fm[start:].splitlines()
    first = lines[0].split(":", 1)[1].strip()
    if first in (">-", ">", "|", "|-", ""):
        body = []
        for ln in lines[1:]:
            if ln and not ln.startswith((" ", "\t")):
                break
            body.append(ln.strip())
        return " ".join(x for x in body if x)
    return first


def main():
    errors, warns, checks = [], [], 0
    dirs = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
    for name in dirs:
        p = os.path.join(SKILLS, name, "SKILL.md")
        if not os.path.isfile(p):
            errors.append("[%s] missing SKILL.md" % name)
            continue
        text = open(p).read()
        fm, body = frontmatter(text)
        checks += 1
        if fm is None:
            errors.append("[%s] no parseable frontmatter" % name)
            continue
        nm = re.search(r"^name:\s*(\S+)", fm, re.M)
        checks += 1
        if not nm:
            errors.append("[%s] frontmatter missing name:" % name)
        elif nm.group(1) != name:
            errors.append("[%s] name '%s' != directory" % (name, nm.group(1)))
        desc = get_desc(fm)
        checks += 1
        if len(desc) < 30:
            errors.append("[%s] description too short/empty (%d chars)" % (name, len(desc)))
        checks += 1
        if len(desc) > 1024:
            errors.append("[%s] description %d chars > 1024 limit" % (name, len(desc)))
        checks += 1
        if not re.search(r"\bUse (when|for|as|after|immediately)\b", desc):
            warns.append("[%s] description lacks explicit 'Use when...' trigger" % name)
        checks += 1
        km = KRAM.search(strip_code(text))
        if km:
            errors.append("[%s] leaks kramdown artifact in prose: %r" % (name, km.group(0)))
        # destructive-command framing (allow prohibition or user-recommendation context)
        blines = body.splitlines()
        for i, ln in enumerate(blines):
            ctx = "\n".join(blines[max(0, i - 6):i + 1]).lower()
            # A runnable recursive delete needs an explicit PROHIBITION nearby. Unlike
            # a soft mention, "cleanup recommendation" framing is not enough: the line
            # is executable as written, and the `r` alias runs with permissions skipped.
            # (Naming the forbidden forms in a "never do X" rule is still fine.)
            hm = HARD_DESTRUCTIVE.search(ln)
            if hm:
                checks += 1
                if not any(k in ctx for k in NEG):
                    errors.append("[%s] copy-pasteable destructive command outside a "
                                  "prohibition: %r" % (name, ln.strip()[:70]))
                continue
            m = DESTRUCTIVE.search(ln)
            if not m:
                continue
            checks += 1
            if not any(k in ctx for k in NEG + RECOMMEND):
                errors.append("[%s] destructive %r in bare imperative context: %r"
                              % (name, m.group(1), ln.strip()[:70]))

    print("== LINT == %d skills, %d checks" % (len(dirs), checks))
    for w in warns:
        print("  WARN  " + w)
    for e in errors:
        print("  FAIL  " + e)
    if errors:
        print("  LINT: %d FAILURES, %d warnings" % (len(errors), len(warns)))
        sys.exit(1)
    print("  LINT: PASS (%d warnings)" % len(warns))


if __name__ == "__main__":
    main()
