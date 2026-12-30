#!/usr/bin/env python3
"""What another host does differently, measured on Codex runs (2026-12-30). LibreOffice aborts inside Codex's macOS sandbox, and after such an
abort the next run can wait for an answer to a dialog nobody sees: 300 seconds, then a message that blamed the deck. Held here: a blocked
LibreOffice is never launched, a silent one is stopped and started once with a home of its own, a working or slow one is left alone."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, os, signal, stat, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


import check_env
import render_deck as rd

td = Path(tempfile.mkdtemp())
real = (sys.platform, rd.OFFICE_POLL)


def fake(name, body):
    p = td / name
    p.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR)
    return str(p)


def raised(fn):
    try:
        fn()
    except BaseException as exc:                               # die() leaves with SystemExit
        return exc
    return None


# 1. inside the sandbox: said before anything is launched, by every door, and Step 0 already says it
ran = td / "ran"
office = fake("touches", 'touch "{}"\n'.format(ran))
os.environ["CODEX_SANDBOX"] = "seatbelt"
try:
    rd.sys.platform = "darwin"
    exc = raised(lambda: rd.run_office([office]))
    check(isinstance(exc, rd.OfficeBlocked) and "require_escalated" in str(exc) and "Nothing is wrong with the deck" in str(exc), "the sandbox is named with the way out: {!r}".format(exc))
    check(not ran.exists(), "and LibreOffice was never started")
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
        exc = raised(lambda: rd._render_pdf(office, str(td / "x.pptx"), str(td)))
    check(isinstance(exc, SystemExit) and "require_escalated" in err.getvalue() + str(exc), "a render says the same: {!r} {}".format(exc, err.getvalue()[:200]))
    keep = check_env._missing_required, check_env.find_soffice
    check_env._missing_required, check_env.find_soffice = (lambda: []), (lambda: office)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_env.ensure()
    check(code == 0 and "require_escalated" in out.getvalue(), "Step 0 says it before the first render: {} {}".format(code, out.getvalue()[:200]))
    os.environ.pop("CODEX_SANDBOX")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_env.ensure()
    check(code == 0 and not out.getvalue(), "and is silent everywhere else: {!r}".format(out.getvalue()[:200]))
    check_env._missing_required, check_env.find_soffice = keep
    rd.sys.platform = "linux"
    os.environ["CODEX_SANDBOX"] = "seatbelt"
    check(rd.sandbox_block() is None, "the block is macOS's, not Linux's")
finally:
    os.environ.pop("CODEX_SANDBOX", None)
    rd.sys.platform = real[0]

# 2. one that finishes, fast or slow, is one run
r = rd.run_office([fake("quick", "echo done; exit 3\n")])
check((r.returncode, r.stdout.strip()) == (3, "done"), "what it said and its code come back: {}".format(r))
exc = raised(lambda: rd.run_office([str(td / "not-there")]))
check(isinstance(exc, OSError) and not isinstance(exc, rd.OfficeBlocked), "a LibreOffice that is not there is an OSError: {!r}".format(exc))

if sys.platform == "darwin":                                   # `ps` and the private home are read on macOS only
    rd.OFFICE_POLL = 1
    log = td / "homes"
    waits = fake("waits", 'echo "home:$CFFIXED_USER_HOME" >> "{0}"\n[ -n "$CFFIXED_USER_HOME" ] && {{ echo converted; exit 0; }}\nexec sleep 60\n'.format(log))
    t = time.time()
    r = rd.run_office([waits], 40)
    homes = log.read_text(encoding="utf-8").split()
    check(r.stdout.strip() == "converted" and time.time() - t < 15, "a silent one is started again with a home of its own: {} {:.0f}s".format(r, time.time() - t))
    check(len(homes) == 2 and homes[0] == "home:" and not Path(homes[1][5:]).exists(), "once, and that home is cleared away: {}".format(homes))
    t = time.time()
    exc = raised(lambda: rd.run_office([fake("never", "exec sleep 60\n")], 40))
    check(isinstance(exc, rd.OfficeBlocked) and "twice" in str(exc) and time.time() - t < 20, "silent twice: said, not waited out: {!r}".format(exc))
    log.unlink()
    busy = fake("busy", 'echo x >> "{}"\n"{}" -c "import time\nt=time.time()\nwhile time.time()-t<4: pass"\necho made\n'.format(log, sys.executable))
    r = rd.run_office([busy], 40)
    check(r.stdout.strip() == "made" and len(log.read_text().split()) == 1, "one that works, behind a script that waits for it, is left alone: {}".format(r))
    rd.OFFICE_POLL = 1
    exc = raised(lambda: rd.run_office([fake("endless", '"{}" -c "while True: pass"\n'.format(sys.executable))], 3))
    check(isinstance(exc, subprocess.TimeoutExpired), "one that works past the limit is a timeout, as before: {!r}".format(exc))
    rd.OFFICE_POLL = real[1]

if os.name == "posix":                                         # whoever ends the whole run (an outer time limit) ends LibreOffice with it
    kid = td / "kid"
    lone = fake("lone", 'echo $$ > "{}"\nexec sleep 47\n'.format(kid))
    run = subprocess.Popen([sys.executable, "-c", "import sys; sys.path.insert(0, {!r}); import render_deck; render_deck.run_office([{!r}])".format(
        str(ROOT / "scripts"), lone)], start_new_session=True)
    for _ in range(100):
        if kid.exists() and kid.read_text().strip():
            break
        time.sleep(0.1)
    os.killpg(run.pid, signal.SIGTERM)
    run.wait()
    time.sleep(0.5)
    left = subprocess.run(["ps", "-o", "command=", "-p", kid.read_text().strip()], capture_output=True, text=True).stdout
    check("sleep 47" not in left, "a stopped run leaves no LibreOffice behind: {!r}".format(left))

for f in fails:
    print("FAIL", f)
print("codex host: {} failures".format(len(fails)))
sys.exit(1 if fails else 0)
