#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""变异自证：证明测试真能抓住回归，不是恒绿。

A 相：原样跑 pytest 全过。
B 相：依次注入 3 个变异（每次只改一处，跑完立即恢复并核对 SHA256）：
  M1 可用率阈值 0.995 改 0.990，预期 test_h3_availability_0995_passes_0994_fails 失败；
  M2 P1 上限 <= 2 改 <= 3，预期 test_h2_p1_three_fails 失败；
  M3 签字栏放行真实人名，预期 test_signature_with_name_fails 失败。
任一相不符合预期即 exit 1；全部符合打印 MUTATION CHECK: PASS。
用法：python3 scripts/mutation_check.py [pytest解释器]
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "src" / "review.py"

MUTANTS = [
    (
        "M1-availability-threshold-0995-to-0990",
        TARGET,
        '("H3", evidence.get("availability_7d", 0) >= 0.995, evidence.get("availability_7d"))',
        '("H3", evidence.get("availability_7d", 0) >= 0.990, evidence.get("availability_7d"))  # MUTATED',
        ["tests/test_review.py::test_h3_availability_0995_passes_0994_fails"],
    ),
    (
        "M2-p1-limit-2-to-3",
        TARGET,
        'evidence.get("open_p1", 0) <= 2 and p1_without_workaround == 0,',
        'evidence.get("open_p1", 0) <= 3 and p1_without_workaround == 0,  # MUTATED',
        ["tests/test_review.py::test_h2_p1_three_fails"],
    ),
    (
        "M3-signature-allows-real-name",
        TARGET,
        '        if sig.get("name"):\n            return False',
        '        if sig.get("name"):\n            pass  # MUTATED: real name allowed',
        ["tests/test_review.py::test_signature_with_name_fails"],
    ),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(py: str, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [py, "-m", "pytest", "-q", *args],
        cwd=ROOT, capture_output=True, text=True, timeout=600,
    )


def main() -> int:
    py = sys.argv[1] if len(sys.argv) > 1 else sys.executable
    originals = {p: p.read_text(encoding="utf-8") for p in (TARGET,)}
    shas_before = {p: sha(p) for p in (TARGET,)}

    a = run(py, ["tests/"])
    last = a.stdout.strip().splitlines()[-1] if a.stdout.strip() else ""
    print("A-phase:", last)
    if a.returncode != 0:
        print("MUTATION CHECK: FAIL (A phase did not pass)")
        print(a.stdout[-2000:], a.stderr[-2000:])
        return 1

    caught = 0
    for name, target, anchor, mutated, tests in MUTANTS:
        assert anchor in originals[target], f"mutation anchor not found: {name}"
        target.write_text(originals[target].replace(anchor, mutated, 1),
                          encoding="utf-8")
        try:
            b = run(py, tests)
        finally:
            target.write_text(originals[target], encoding="utf-8")
        ok = b.returncode != 0 and sha(target) == shas_before[target]
        print(f"{name}: returncode={b.returncode} restored_sha_ok={sha(target) == shas_before[target]}")
        if not ok:
            print(f"MUTATION CHECK: FAIL ({name} not caught or file not restored)")
            print(b.stdout[-2000:], b.stderr[-2000:])
            return 1
        caught += 1

    c = run(py, ["tests/"])
    last = c.stdout.strip().splitlines()[-1] if c.stdout.strip() else ""
    print("C-phase:", last)
    if c.returncode != 0 or any(sha(p) != shas_before[p] for p in (TARGET,)):
        print("MUTATION CHECK: FAIL (C phase did not pass or file changed)")
        return 1

    print(f"MUTATION CHECK: PASS (mutants caught {caught}/3)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
