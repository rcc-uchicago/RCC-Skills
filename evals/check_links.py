#!/usr/bin/env python3
"""Link-freshness check: every http(s) URL in the skills / CLAUDE.md / README
should resolve. Catches doc bit-rot in rcc-documentation-rag and dead references.

Client-side egress only (urllib). On a no-egress node every request fails the
same way -- that's reported as "network unavailable", not a content failure.
Best-effort / nightly: non-200s are warnings, not hard failures.
"""
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = re.compile(r"https?://[^\s`\"'()<>\]]+")
UA = {"User-Agent": "Mozilla/5.0 (RCC-Skills link-check)"}


def collect():
    files = [os.path.join(REPO, f) for f in ("CLAUDE.md", "README.md")]
    sk = os.path.join(REPO, "skills")
    for d in sorted(os.listdir(sk)):
        p = os.path.join(sk, d, "SKILL.md")
        if os.path.isfile(p):
            files.append(p)
    urls = {}
    for f in files:
        if not os.path.isfile(f):
            continue
        for u in URL.findall(open(f).read()):
            u = u.rstrip(".,)")
            urls.setdefault(u, os.path.relpath(f, REPO))
    return urls


def check(u):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(u, method=method, headers=UA)
            with urllib.request.urlopen(req, timeout=12) as r:
                return u, r.status, ""
        except urllib.error.HTTPError as e:
            if method == "GET":
                return u, e.code, ""
        except Exception as e:  # noqa: BLE001
            if method == "GET":
                return u, None, type(e).__name__
    return u, None, "error"


def main():
    urls = collect()
    print("== LINKS == %d unique URLs" % len(urls))
    res = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for fut in as_completed([ex.submit(check, u) for u in urls]):
            res.append(fut.result())
    ok = [r for r in res if r[1] and r[1] < 400]
    net_err = [r for r in res if r[1] is None]
    bad = [r for r in res if r[1] and r[1] >= 400]
    if len(net_err) == len(res) and res:
        print("  network unavailable (no egress on this node) -- run link check elsewhere")
        return
    for u, st, err in sorted(bad, key=lambda x: x[1]):
        print("  WARN  %s -> HTTP %s  [%s]" % (u, st, urls[u]))
    for u, st, err in net_err:
        print("  WARN  %s -> %s  [%s]" % (u, err, urls[u]))
    print("  LINKS: %d ok, %d bad, %d unreachable" % (len(ok), len(bad), len(net_err)))


if __name__ == "__main__":
    main()
