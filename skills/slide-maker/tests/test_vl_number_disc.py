#!/usr/bin/env python3
"""The soft language's colour shape behind a number HOLDS the number, centred on it. It was a circle one line-height
across, drawn from the text box's LEFT edge: a "1" sat 16% of the circle left of centre and the "2" of "02" stood
outside it (the user, looking at the gallery, 2026-10-04). A single figure gets a circle; a wider number a pill of the
same height, so the line the flow reserved does not change. Ink width = the run's measured advance.
And in every language a number and its unit stand on ONE line."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import io, contextlib, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


import deckkit as dk
import visual_languages as vl

E = 914400.0


def number_and_shape(slide, num):
    box = next(sh for sh in slide.shapes if getattr(sh, "has_text_frame", False) and sh.text_frame.text.strip() == num
               and not str(sh.name).startswith(dk.A11Y_TITLE_TAG))
    run = box.text_frame.paragraphs[0].runs[0]
    size, bold, face = run.font.size.pt, bool(run.font.bold), run.font.name
    adv = dk._natural_width_in([(num, bold)], size, face)
    bl, bw = box.left / E, box.width / E
    al = box.text_frame.paragraphs[0].alignment
    inset = dk.TEXT_INSET_LR / 2.0
    left = bl + (bw - adv) / 2.0 if al == dk.PP_ALIGN.CENTER else bl + inset
    shapes = [sh for sh in slide.shapes if "disc" in str(sh.name) or "pill" in str(sh.name)
              or "colour disc" in str(sh.name)]
    shp = shapes[0] if shapes else None
    return (left, left + adv, box.top / E, box.height / E), shp


cases = ["1", "02", "120", "3.5x", "40%"]
for ground in ("light", "dusk"):
    for W, H in ((13.333, 7.5), (7.5, 10.0)):
        for num in cases:
            for page in ("section", "data"):
                prs = dk.blank_deck(W, H)
                with contextlib.redirect_stdout(io.StringIO()):
                    k = vl.use("soft", prs, ground=ground)
                s = k.new_slide()
                if page == "section":
                    k.section(s, number=num, kicker="How it works", title="We fix it with you")
                else:
                    k.data(s, number=num, label="evening a month", note="Short enough.")
                (il, ir, bt, bh), shp = number_and_shape(s, num)
                tag = "{} {}x{} {} {!r}".format(ground, W, H, page, num)
                if shp is None:
                    fails.append("{}: no shape behind the number".format(tag))
                    continue
                sl, sw = shp.left / E, shp.width / E
                sh_h = shp.height / E
                pad = 0.06 * sh_h
                check(sl <= il - pad and sl + sw >= ir + pad,
                      "{}: the shape {:.2f}-{:.2f}in holds the number's ink {:.2f}-{:.2f}in".format(tag, sl, sl + sw, il, ir))
                check(abs((sl + sw / 2.0) - (il + ir) / 2.0) <= 0.05 * sh_h,
                      "{}: the shape is centred on the number (off by {:.2f}in)".format(tag, (sl + sw / 2.0) - (il + ir) / 2.0))
                if len(num) == 1:
                    check(abs(sw - sh_h) < 1e-3, "{}: a single figure sits in a circle ({:.2f} x {:.2f})".format(tag, sw, sh_h))

# a number and its UNIT are one figure: "27.7 m" was set as "27.7" over "m" by nine of the thirty templates on 16:9 (32 of 120
# template-and-size pairs; the same slide built in every template for a gallery page, 2026-12-24). A word after a number may still go under it.
def number_lines(slide, num):
    """The big number's own box, as the file holds it: its lines, and the width its widest line is short of (<= 0 = it fits)."""
    for sh in slide.shapes:
        if getattr(sh, "has_text_frame", False) and not str(sh.name).startswith(dk.A11Y_TITLE_TAG):
            t = sh.text_frame.text.replace("\v", "\n")
            runs = [r for p in sh.text_frame.paragraphs for r in p.runs if r.font.size]
            if "".join(t.split()) == "".join(num.split()) and runs:
                sz, face = max(r.font.size.pt for r in runs), runs[0].font.name
                return t.split("\n"), max(dk._natural_width_in([(q, bool(runs[0].font.bold))], sz, face) for q in t.split("\n")) - sh.width / E, sz, face
    return None


for name in vl.LANGS:
    for W, H in ((13.333, 7.5), (10.0, 7.5), (5.625, 10.0)):
        for num in ("27.7 m", "120 km/h", "27.7 米"):
            prs = dk.blank_deck(W, H)
            with contextlib.redirect_stdout(io.StringIO()):
                k = vl.use(name, prs)
                s = k.new_slide()
                zh = dk._has_cjk(num)
                k.data(s, number=num, label="停车距离" if zh else "to stop from 50 km/h", note="干路面。" if zh else "On a dry road.")
            if vl._outlinable(k, num):
                continue                                 # collage draws it as one picture
            got = number_lines(s, num)
            tag = "{} {}x{} {!r}".format(name, W, H, num)
            if got is None:
                fails.append("{}: the number's box was not found whole".format(tag))
            else:
                # A number is shrunk until it stands on one line, down to its smallest size and no further. The real faces never get
                # there with these numbers; a wider STAND-IN does (the ubuntu runner: DejaVu, "120 km/h" on 10 x 7.5, four languages).
                least = dk._font_substituted(got[3]) and got[2] <= max(9.0, vl.TYPE[name]["number"][-1] * min(W, H) / 7.5) + 0.05
                check(least or (len(got[0]) == 1 and got[1] <= 0.0), "{}: the number and its unit stand on one line, got {} ({:+.2f}in, {:.1f}pt)".format(tag, *got[:3]))

print("\n".join("FAIL " + f for f in fails) if fails else "", end="")
print("[test_vl_number_disc] {}".format("FAILED: {} problem(s)".format(len(fails)) if fails else "ok"))
sys.exit(1 if fails else 0)
