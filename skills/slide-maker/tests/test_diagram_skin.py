#!/usr/bin/env python3
"""Diagram and card components wear the visual language, on every ground: every flow box was pure white on all 60 grounds and
flow_compare drew one fixed green and brown in every language (2026-12-22). One worker per ground; prints `N passed, 0 failed`."""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, os, re, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import deckkit as dk, visual_languages as vl
from PIL import Image

WORK = Path(tempfile.mkdtemp(prefix="dskin_"))
_ic = str(WORK / "ic.png")
Image.new("RGBA", (64, 64), (40, 40, 40, 255)).save(_ic)
DIAGRAMS = {
    "node shapes": lambda s, x, y, w, h: [dk.node(s, x + (i % 3) * w / 3, y + (i // 3) * h / 2, w / 3 - 0.3, h / 2 - 0.4,
                                                  "Label " + n, sub="sub line", shape=n, dashed=(n == "rect"))
                                          for i, n in enumerate(("roundrect", "rect", "pill", "circle", "diamond", "cylinder"))],
    "flow_chain": lambda s, x, y, w, h: dk.flow_chain(s, x, y + 0.4, w, 1.3, ["Read", "Score", "Mix", "Write"],
                                                      subs=["one", "two", "three", "four"], hub_idx=2),
    "flow_chain vertical": lambda s, x, y, w, h: dk.flow_chain(s, x, y, 3.0, h, ["Read", "Score", "Mix"], vertical=True),
    "hub_spoke": lambda s, x, y, w, h: dk.hub_spoke(s, x + w / 2, y + h / 2, 1.95, "Core", ["A", ("B", "sub"), "C", "D"]),
    "kpi_card": lambda s, x, y, w, h: dk.kpi_card(s, x, y, 3.6, 2.4, "Revenue", "42", unit="%", delta="+3", sub="vs last year"),
    "flow_compare": lambda s, x, y, w, h: dk.flow_compare(s, x, y, min(w, 9.5), ["Ask", "Wait", "Fix"], ["Ask", "Fix"],
                                                          old_result="27 days", new_result="7 days", highlight_old=1, note="slow"),
    "icon_card": lambda s, x, y, w, h: dk.icon_card(s, x, y, 3.4, 2.2, _ic, "Title", "Body line"),
    "spec_card": lambda s, x, y, w, h: dk.spec_card(s, x, y, 4.2, 1.6, [("Key", "value"), ("Key", "value")], title="Spec"),
    "insight_banner": lambda s, x, y, w, h: dk.insight_banner(s, x, y, w, "One sentence that says so"),
    "concentric_rings": lambda s, x, y, w, h: dk.concentric_rings(s, x + w / 2, y + h / 2, ["Outer", "Middle", "Core"]),
    "dot_meter": lambda s, x, y, w, h: dk.dot_meter(s, x, y, 2, 5),
    "algorithm_block": lambda s, x, y, w, h: dk.algorithm_block(s, x, y, 5.5, ["a = 1", "return a"], caption="C", boxed=True),
    "cycle_diagram": lambda s, x, y, w, h: dk.cycle_diagram(s, x + w / 2, y + h / 2, [("A", "one"), ("B", "two"), ("C", ""), ("D", "")],
                                                            center="Loop"),
    "check_question": lambda s, x, y, w, h: dk.check_question(s, x, y, w, h, "Which one?", ["One", "Two", "Three"], answer=1, why="Because"),
    "prompt_card": lambda s, x, y, w, h: dk.prompt_card(s, x, y, w, min(h, 3.6), "Try it now", steps=["Do", "Say"], minutes=3),
}
LEGACY = {"1B7F5C", "C88A2B", "D9CDB4", "E3E8EE", "C8CEDA", "C2402A"}


def job(a):
    """Every component on one ground: its foreign fills and its unreadable words."""
    import lint_deck, register_surface as rs
    L, g = a
    prs = dk.blank_deck(13.333, 7.5)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use(L, prs, ground=g)
    why = []
    own = {str(c).upper().lstrip("#") for c in list(dk.THEME.values()) if isinstance(c, str)} | {
        str(c).upper().lstrip("#") for c in dk.THEME["series"]}
    for name, call in DIAGRAMS.items():
        s = k.new_slide()
        x, y, w, h = rs.ground(s, k.name, role="content", index=1)
        n0 = len(s.shapes)
        with contextlib.redirect_stdout(io.StringIO()):
            call(s, x, y, w, h)
        for sh in list(s.shapes)[n0:]:
            sp = re.search(r"<p:spPr.*?</p:spPr>", sh._element.xml, re.S)
            fills = re.findall(r'srgbClr val="([0-9A-F]{6})"', sp.group(0) if sp else "")
            why += ["{}: {}".format(name, c) for c in fills if c in LEGACY or (c == "FFFFFF" and c not in own)]
    out, buf = str(WORK / "diag_{}_{}.pptx".format(L, g)), io.StringIO()      # forked workers (Linux) share WORK
    prs.save(out)
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        lint_deck.lint(out, static_ok=True)
    names = list(DIAGRAMS)
    for l in buf.getvalue().splitlines():
        m = re.search(r"slide (\d+)", l)
        if m and "[warn]" not in l and "[declared]" not in l and ("INVISIBLE" in l or "CONTRAST" in l):
            n = int(m.group(1))
            why.append("{}: {}".format(names[n - 1] if n <= len(names) else "?", l.strip()[:110]))
    return L, g, sorted(set(why))


def main():
    ok = bad = 0
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        for L, g, why in ex.map(job, [(L, g) for L in vl.LANGS for g in vl.VARIANTS[L]]):
            if why:
                bad += 1
                print("FAIL: {}/{}: diagram and card components take the language's surfaces and read on them ({} faults: {})".format(
                    L, g, len(why), why[:4]))
            else:
                ok += 1
    print("{} passed, {} failed".format(ok, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
