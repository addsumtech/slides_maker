#!/usr/bin/env python3
"""The counter-evidence ledger: advisory on every gate path, never a block.

`counter_evidence.py --selftest` covers the rules. This file covers what that cannot: that all three
gate paths print the notes, that none of them turns a note into a failure (the user chose advisory),
and that the shared `deck_gates.py check` really prints the line a run reads.
"""
from __future__ import annotations

import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import counter_evidence as ce  # noqa: E402
import deck_gates  # noqa: E402

fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


r = subprocess.run([sys.executable, str(SCRIPTS / "counter_evidence.py"), "--selftest"],
                   capture_output=True, text=True)
check(r.returncode == 0, "counter_evidence.py --selftest failed:\n" + r.stdout + r.stderr)

# ── every gate path consumes the one module, and only ever PRINTS its notes ──────────────────────
for name in ("render_deck.py", "deck_gates.py", "codex_delivery_gate.py"):
    src = (SCRIPTS / name).read_text(encoding="utf-8")
    check("import counter_evidence" in src, "{} does not consume counter_evidence".format(name))
    for line in src.splitlines():
        if "_ce.notes(" in line or "_ce.summary(" in line:
            check(not re.search(r"\b(die|errors\.append|problems\.append|fail)\(", line),
                  "{} turns a counter-evidence note into a failure: {}".format(name, line.strip()))
    # the line after the loop header must print, not append to an error list
    for m in re.finditer(r"for (\w+) in _ce\.notes\([^)]*\):\n(\s+)(.+)", src):
        check(m.group(3).lstrip().startswith("print("),
              "{}: a counter-evidence note is not printed: {}".format(name, m.group(3).strip()))

# ── both templates carry the key as a PLACEHOLDER row, never `[]` (which would claim a sweep) ────
tpl = deck_gates.template(slides=3)
rows = tpl["content"].get("counter_evidence")
check(isinstance(rows, list) and rows and all(ce._PH.search(str(v)) for v in rows[0].values()),
      "deck_gates template: counter_evidence must be a placeholder row, not a pre-filled sweep")
csrc = (SCRIPTS / "codex_delivery_gate.py").read_text(encoding="utf-8")
check('"counter_evidence": [' in csrc, "codex evidence template does not carry counter_evidence")

# ── end to end: `deck_gates.py check` prints the advisory and its exit code does not move ────────
arc = {"chosen": "A", "candidates": [{"name": "A", "shape": "contribution-first",
                                       "evidence": ["c1"]}]}
with tempfile.TemporaryDirectory() as td:
    d = Path(td)
    base = deck_gates.template(slides=3)
    base["content"]["arc"] = arc
    base["content"].pop("counter_evidence")
    (d / deck_gates.GATES).write_text(json.dumps(base), encoding="utf-8")
    r1 = subprocess.run([sys.executable, str(SCRIPTS / "deck_gates.py"), "check", str(d)],
                        capture_output=True, text=True)
    check("COUNTER-EVIDENCE (advisory)" in r1.stdout,
          "deck_gates check printed no counter-evidence advisory for a missing ledger:\n" + r1.stdout[-600:])
    base["content"]["counter_evidence"] = []
    (d / deck_gates.GATES).write_text(json.dumps(base), encoding="utf-8")
    r2 = subprocess.run([sys.executable, str(SCRIPTS / "deck_gates.py"), "check", str(d)],
                        capture_output=True, text=True)
    check("COUNTER-EVIDENCE" not in r2.stdout and "counter-evidence: swept" in r2.stdout,
          "an empty (swept) ledger still warned, or printed no summary:\n" + r2.stdout[-600:])
    check(r1.returncode == r2.returncode,
          "the counter-evidence ledger changed deck_gates' exit code ({} vs {}) — it must never block"
          .format(r1.returncode, r2.returncode))
    n1 = re.search(r"(\d+) shape problem", r1.stdout)
    n2 = re.search(r"(\d+) shape problem", r2.stdout)
    check((n1 and n1.group(1)) == (n2 and n2.group(1)),
          "the counter-evidence ledger changed deck_gates' problem count — it must never block")

for f in fails:
    print("FAIL " + f)
print("[test_counter_evidence] {}".format("FAILED: {} problem(s)".format(len(fails)) if fails else "ok"))
sys.exit(1 if fails else 0)
