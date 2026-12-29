#!/usr/bin/env python3
"""A model the account no longer has must not end a deck's pictures.

WHY. On 2026-12-29 `~/.codex/config.toml` named a model that had left the account. Every `codex exec` job ended at once, the script
said "no image produced", and nothing named the cause or a way on. Now the service's own words are printed and the batch goes on with a
model the account lists, unless the caller asked for one. No Codex call is made here.
"""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate_images_codex as gic  # noqa: E402

FAILS = []


def check(ok, what):
    if not ok:
        FAILS.append(what)


def rollout(folder, message):
    f = Path(folder) / "rollout.jsonl"
    f.write_text(json.dumps({"type": "event_msg", "payload": {"type": "task_complete", "turn_id": "t",
                 "error": {"message": message, "codex_error_info": "other"}}}, separators=(",", ":")) + "\n", encoding="utf-8")
    return f


def batch(folder, has, *flags):
    """Three pictures from an account that has only the models in `has`; (exit code, stderr, model of each job)."""
    folder = Path(folder)
    man = folder / "m.json"
    man.write_text(json.dumps([{"id": f"slide-0{i}", "slide": i, "filename": f"slide-0{i}.png",
                                "prompt": "A red fox walking through deep snow at dawn beside a frozen river, wide view"} for i in (1, 2, 3)]), encoding="utf-8")
    asked = []

    def job(prompt, out_path, *, model=None, **kw):
        asked.append(model)
        if model not in has:
            return None
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        Path(out_path).write_bytes(b"x")
        return True
    old = gic._generate_one, gic._have_codex, gic.usable_models
    gic._generate_one, gic._have_codex, gic.usable_models = job, lambda: True, lambda: ["big", "mid", "small"]
    gic._REFUSED.clear()
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            code = gic.main([str(man), "--out-dir", str(folder / "out"), "--overwrite", "--allow-generic", *flags])
    finally:
        gic._generate_one, gic._have_codex, gic.usable_models = old
    return code, err.getvalue(), asked


with tempfile.TemporaryDirectory() as tmp:
    inner = json.dumps({"type": "error", "status": 400, "error": {"code": "model_not_found",
                        "message": "The 'gone' model is not supported when using Codex with a ChatGPT account."}}, separators=(",", ":"))
    why = gic._why_no_image(rollout(tmp, inner)) or ""
    check(why.startswith("Codex refused its model: The 'gone' model is not supported") and "--model NAME" in why, "a refused model is named, with the way out")
    why = gic._why_no_image(rollout(tmp, "stream disconnected"))
    check(why == "Codex ended the session with an error: stream disconnected", "any other error is quoted as Codex gave it")
    for conc in ("1", "3"):
        code, err, asked = batch(tmp, {"mid"}, "--concurrency", conc)
        check(code == 0 and err.count("going on with --model mid") == 1, f"the batch goes on with a model the account has (concurrency {conc})")
        check(asked.count("mid") == 3, f"every picture is made with it (concurrency {conc})")
    code, err, asked = batch(tmp, set(), "--concurrency", "1")
    check(code == 1 and asked[:4] == [None, "small", "mid", "big"], "when all are refused the batch fails, after trying each once")
    code, err, asked = batch(tmp, {"small"}, "--concurrency", "1", "--model", "gone")
    check(code == 1 and set(asked) == {"gone"}, "a model the caller asked for is never swapped")

print("\n".join("FAIL " + f for f in FAILS), end="\n" if FAILS else "")
print("[test_imagegen_refused_model] {}".format("FAILED: {} problem(s)".format(len(FAILS)) if FAILS else "ok"))
sys.exit(1 if FAILS else 0)
