#!/usr/bin/env python3
"""Unit tests for the bash helpers documented in slurm-utility-functions/SKILL.md.

The functions are EXTRACTED from the SKILL.md itself (not a copy), so these tests
verify exactly what the skill tells Claude to run -- doc and behavior can't drift.
No third-party deps; needs `bash`, `bc`, PCRE `grep` (all present on RCC nodes).
"""
import os
import re
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(REPO, "skills", "slurm-utility-functions", "SKILL.md")

# (call expression, expected stdout)
CASES = [
    ("parse_mem_to_mb 64G", "65536"),
    ("parse_mem_to_mb 4000M", "4000"),
    ("parse_mem_to_mb 4000Mc", "4000"),
    ("parse_mem_to_mb 2T", "2097152"),
    ("parse_mem_to_mb 1G", "1024"),
    ("parse_mem_to_mb 2048K", "2"),
    ("parse_time_to_minutes 01:20:00", "80"),
    ("parse_time_to_minutes 2-00:00:00", "2880"),
    ("parse_time_to_minutes UNLIMITED", "0"),
    ("parse_time_to_minutes 00:30:00", "30"),
    ("parse_time_to_minutes 08:00:00", "480"),   # 10# guard: 08 must not be octal
    ("parse_time_to_minutes 09:09:00", "549"),   # 09 must not be octal
    ("calc_pct 1 0", "n/a"),
    ("calc_pct 50 200", "25.0%"),
    ("calc_pct 1 4", "25.0%"),
    ('format_eta 0', "ready now"),
    ('format_eta 80', "~1h 20m"),
    ('format_eta 2880', "~2d"),
    ('format_eta 90', "~1h 30m"),
    ("format_memory_gb 0", "unknown"),
    ("format_memory_gb 65536", "64.0 GB"),
    ("format_memory_gb 1536", "1.5 GB"),
]
# (call, expected exit-code-true?) for the boolean helper
BOOL_CASES = [("yes", True), ("1", True), ("TRUE", True), ("on", True),
              ("no", False), ("0", False), ("maybe", False), ("", False)]


def extract_functions():
    text = open(SKILL).read()
    blocks = re.findall(r"```bash\n(.*?)```", text, re.DOTALL)
    fn = [b for b in blocks if re.search(r"^\s*\w+\(\)\s*\{", b, re.M)]
    if not fn:
        print("  FAIL: no function blocks found in SKILL.md")
        sys.exit(1)
    return "\n".join(fn)


def main():
    src = extract_functions()
    fd, path = tempfile.mkstemp(suffix=".sh")
    os.write(fd, src.encode())
    os.close(fd)
    passed = failed = 0
    try:
        for call, want in CASES:
            out = subprocess.run(["bash", "-c", "source %s; %s" % (path, call)],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 universal_newlines=True).stdout.strip()
            if out == want:
                passed += 1
            else:
                failed += 1
                print("  FAIL  %-32s -> %r (want %r)" % (call, out, want))
        for arg, want in BOOL_CASES:
            rc = subprocess.run(["bash", "-c",
                                 'source %s; coerce_bool "%s"' % (path, arg)]).returncode
            got = (rc == 0)
            if got == want:
                passed += 1
            else:
                failed += 1
                print("  FAIL  coerce_bool %-8r -> %s (want %s)" % (arg, got, want))
    finally:
        os.remove(path)
    print("== UNIT (slurm-utility-functions) == %d passed, %d failed" % (passed, failed))
    if failed:
        sys.exit(1)
    print("  UNIT: PASS")


if __name__ == "__main__":
    main()
