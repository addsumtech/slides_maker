#!/usr/bin/env python3
"""native_art: every primitive draws ON the page, in range, deterministically, on any canvas."""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import deckkit as dk
import native_art as na
import ooxml_safety as ox

ok, bad = [], []
def check(cond, why):
    (ok if cond else bad).append(why)

td = Path(tempfile.mkdtemp())
check(na.angle(-90) == 16200000 and na.angle(450) == 5400000 and na.angle(0) == 0, "angles normalise into range")
check(na.clip_to_page([(-1, -1), (2, -1), (2, 2), (-1, 2)], 1.0, 1.0) and
      all(0 <= x <= 1 and 0 <= y <= 1 for x, y in na.clip_to_page([(-1, -1), (2, -1), (2, 2), (-1, 2)], 1.0, 1.0)),
      "clip_to_page keeps a polygon inside the page")
check(na.clip_to_page([(5, 5), (6, 5), (6, 6)], 1.0, 1.0) == [], "a polygon wholly off the page clips to nothing")

def build(W, H, seed):
    prs = dk.blank_deck(W, H)
    s = dk.add_slide(prs)
    na.ink_ridges(s, color="1D1C1A", layers=na.INK_LAYERS["land" if W > H else "port"], seed=seed,
                  keep_clear=[(W * 0.78, 0.5, 1.0, H * 0.6)])
    na.seal(s, 1.0, 1.0, 0.6, "茶事", fill="B0362A", ink="F6EEE6", face="Songti SC")
    na.enso(s, W * 0.3, H * 0.5, min(W, H) * 0.3, 0.4, color="1D1C1A")
    na.paper_hill(s, na.hill_points(W, H * 0.7, H * 0.12, seed, 1.8), H + 1.0, fill="5AA38A")
    na.paper_card(s, 0.5, 0.5, 3.0, 2.0)
    na.cloud(s, W * 0.5, H * 0.2, 1.6)
    na.paper_sun(s, W * 0.7, H * 0.3, (2.0, 1.4), ("F7D38A", "F2B33D"))
    na.clipped_block(s, W - 2.0, H - 2.0, 4.0, 4.0, -9, fill="D7FF3B")
    tops = na.iso_stack(s, W * 0.5, H * 0.3, min(W, H) * 0.25, 0.8, 3, ink="1E3A5F", accent="E2552C", accent_layer=1)
    na.dimension_line(s, W * 0.9, H * 0.2, H * 0.7, ink="1E3A5F")
    na.balloon(s, 1.0, H - 1.5, 0.42, "2", ink="1E3A5F", accent="B8401A", face="Courier New", fill="F1EFE8")
    p = td / "art_{}x{}_{}.pptx".format(W, H, seed)
    prs.save(str(p))
    return p, prs, tops

for W, H in ((13.333, 7.5), (10.0, 7.5), (7.5, 13.333)):
    p, prs, tops = build(W, H, 3)
    check(len(tops) == 3 and all(len(t) == 4 for t in tops), "iso_stack returns one rhombus per layer ({}x{})".format(W, H))
    check(ox.xml_findings(str(p)) == [], "no PowerPoint-repaired value ({}x{}): {}".format(W, H, ox.xml_findings(str(p))[:2]))
    check(ox.beyond_page(prs) == [], "nothing past the page ({}x{}): {}".format(W, H, ox.beyond_page(prs)[:2]))
a = (td / "art_13.333x7.5_3.pptx").read_bytes()
p2, _, _ = build(13.333, 7.5, 3)
import zipfile
x1 = zipfile.ZipFile(str(td / "art_13.333x7.5_3.pptx")).read("ppt/slides/slide1.xml")
x2 = zipfile.ZipFile(str(p2)).read("ppt/slides/slide1.xml")
check(x1 == x2, "deterministic for a seed")
try:
    prs = dk.blank_deck(13.333, 7.5); na.seal(dk.add_slide(prs), 1, 1, 0.6, "三个字", fill="B0362A", ink="FFFFFF", face="Songti SC")
    check(False, "a three-character seal is refused")
except ValueError:
    check(True, "a three-character seal is refused")
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
na.grid_background(s, base="F1EFE8", ink="1E3A5F")
na.solid_background(dk.add_slide(prs), "1F3BFF")
p = td / "bg.pptx"; prs.save(str(p))
check(ox.xml_findings(str(p)) == [], "backgrounds are valid OOXML")

# keep_clear lowers the crest under text with a SHOULDER, never a cliff (a vertical cut read as a broken ridge)
keep = (9.6, 0.6, 1.0, 4.4)
for i_, layer in enumerate(na.INK_LAYERS["land"]):
    pts = na.ridge_points(13.333, 7.5, layer, i_, 1, (0.0, 1.0), [keep])
    foot = keep[1] + keep[3]
    check(all(y >= foot for x, y in pts if keep[0] <= x <= keep[0] + keep[2]), "layer {}: the crest stays under the text".format(i_))
    steep = max(abs(b[1] - a[1]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]))
    check(steep <= 2.2, "layer {}: no cliff beside the kept-clear text (steepest slope {:.1f})".format(i_, steep))
# ── P4: the five new languages' motifs ──
import zipfile, re as _re
from PIL import Image
def p4_page(W, H, seed):
    prs = dk.blank_deck(W, H)
    s = dk.add_slide(prs)
    na.starfield_png(s, base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=seed, keep_clear=[(1.0, 1.0, 3.0, 1.0)])
    na.radial_glow(s, W * 0.5, H * 0.4, min(W, H) * 0.5, "F1D9A6")
    na.radial_glow(s, 0.1, 0.1, 3.0, "F1D9A6")                       # near a corner: shrinks to stay whole
    na.horizon_glow(s, H * 0.84, "F1D9A6", "D9B36C")
    na.crescent(s, W - 0.2, 0.2, 0.9, "D9B36C", "0B1430")           # asked for off the corner: moved on
    na.ring(s, W * 0.3, H * 0.5, 1.4, "D9B36C")
    na.polyline(s, [(-1, 1), (W + 1, 2), (W * 0.5, H + 1)], "F3F1EA", w=1.5)
    na.chalk_box(s, 0.5, 0.5, 3.0, 1.6, "F2D16B", seed=seed)
    na.chalk_ellipse(s, W * 0.7, H * 0.5, 1.0, 0.8, "F2A9B8", seed=seed)
    na.chalk_underline(s, 0.5, H * 0.8, 3.0, "F2D16B", seed=seed)
    na.chalk_arrow(s, 4.0, 2.0, 5.0, 2.0, "F3F1EA", seed=seed)
    inner = na.board_frame(s, "7A4F2A", "E8E2D2")
    r1 = na.chip(s, 1.0, 3.0, "MEMBERS", size=12, fill="C6F432", ink="0E0E10", face="Arial")
    r2 = na.chip(s, 1.0, 3.6, "会员", size=12, fill="C6F432", ink="0E0E10", face="Arial", ea_face="Hiragino Sans GB")
    na.share_bar(s, 0.5, H - 1.0, W - 1.0, 0.3, track="E7EAF1", fill="2438F0")
    p = td / "p4_{}x{}_{}.pptx".format(W, H, seed)
    prs.save(str(p))
    return p, prs, s, inner, (r1, r2)

for W, H in ((13.333, 7.5), (10.0, 7.5), (7.5, 13.333), (7.5, 7.5)):
    p, prs, s, inner, chips = p4_page(W, H, 3)
    check(ox.xml_findings(str(p)) == [], "P4 art {}x{}: PowerPoint-safe: {}".format(W, H, ox.xml_findings(str(p))[:2]))
    check(ox.beyond_page(prs) == [], "P4 art {}x{}: nothing past the page: {}".format(W, H, ox.beyond_page(prs)[:2]))
    check(0 < inner[0] < 0.5 and inner[0] + inner[2] < W and inner[1] + inner[3] < H,
          "P4 art {}x{}: board_frame returns the rect inside its frame {}".format(W, H, inner))
# the glow is clear by 68% of its path: with path="circle" the 100% stop is the bbox CORNER (a rim showed at ~71%)
_p, _prs, _s, _i, _c = p4_page(13.333, 7.5, 3)
gls = [g for sh in _s.shapes for g in sh._element.iter("{%s}gradFill" % na.A_NS) if g.find("{%s}path" % na.A_NS) is not None]
check(gls, "radial glows are radial gradients")
for g in gls:
    stops = {int(gs.get("pos")): int(gs.find(".//{%s}alpha" % na.A_NS).get("val")) for gs in g.iter("{%s}gs" % na.A_NS)}
    check(all(a == 0 for pos, a in stops.items() if pos >= 68000), "a glow is clear from 68% outwards: {}".format(stops))
# the sky is one background PICTURE, deterministic, and clear where words go
pa = na.starfield_png(dk.add_slide(dk.blank_deck(13.333, 7.5)), base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=5,
                      keep_clear=[(2.0, 2.0, 4.0, 2.0)])
pb = na.starfield_png(dk.add_slide(dk.blank_deck(13.333, 7.5)), base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=5,
                      keep_clear=[(2.0, 2.0, 4.0, 2.0)])
check(pa == pb and Path(pa).read_bytes() == Path(pb).read_bytes(), "the same sky is the same picture (cached, deterministic)")
im = Image.open(pa).convert("RGB")
dpi = im.size[0] / 13.333
inside = {im.getpixel((int(x * dpi), int(y * dpi))) for x in (2.2, 3.5, 5.8) for y in (2.2, 3.0, 3.8)}
check(inside == {(0x0B, 0x14, 0x30)}, "no star inside the keep-clear rect: {}".format(inside))
# repainting the background drops the old picture (a starlit page is painted at new_slide, then with its words clear)
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
na.starfield_png(s, base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=1)
na.starfield_png(s, base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=1, keep_clear=[(1, 1, 2, 2)])
imgs = [r for r in s.part.rels.values() if r.reltype.endswith("/image")]
check(len(imgs) == 1, "a repainted sky leaves one picture on the slide, not an orphan ({})".format(len(imgs)))
na.starfield_png(s, base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=1, keep_clear=[(1, 1, 2, 2)])
imgs = [r for r in s.part.rels.values() if r.reltype.endswith("/image")]
check(len(imgs) == 1 and s._element.find(".//" + "{%s}blip" % na.A_NS) is not None,
      "repainting with the SAME picture keeps it (the old and new share one relationship)")
# chips are as wide as their words, one line, and a CJK chip is at least an em a character
w_en, w_long = na.chip_width("TAGS", 12, "Arial"), na.chip_width("TAGS AND MORE TAGS", 12, "Arial")
check(w_long > w_en > 0.4, "a chip grows with its words ({:.2f} < {:.2f})".format(w_en, w_long))
check(na.chip_width("会员资格", 12, "Arial") >= 4 * 12 / 72.0, "a CJK chip is at least an em per character")
# a pill never wraps, so it must hold its words as LibreOffice sets them: 0.24 em of autospace at every change between
# CJK and Latin (measured 2026-10-22), which the em-per-character reading left out
_em = 12 / 72.0
check(na.chip_width("GPT-5 模型", 12, "Arial") >= na.chip_width("GPT-5 ", 12, "Arial") + na.chip_width("模型", 12, "Arial")
      - 1.2 * _em + 0.235 * _em, "a mixed chip holds the autospace between its scripts ({:.3f}in)".format(
          na.chip_width("GPT-5 模型", 12, "Arial")))
# …in the face its weight renders in: Chalkboard SE is ONE .ttc and its bold was measured in face 0, the regular
# ("CHAPTER TWO" 1.615in for 1.673, the comic report 2026-10-22)
if not dk._font_substituted("Chalkboard SE") and str(dk._font_file("Chalkboard SE")).lower().endswith(".ttc"):
    from fontTools.ttLib import TTCollection
    from PIL import ImageFont
    _p = str(dk._font_file("Chalkboard SE"))
    _names = [f_["name"].getDebugName(6) for f_ in TTCollection(_p, lazy=True).fonts]
    _bold = ImageFont.truetype(_p, 170, index=_names.index("ChalkboardSE-Bold"), layout_engine=ImageFont.Layout.BASIC)
    _want = _bold.getlength("CHAPTER TWO") / 10.0 / 72.0
    _got = na.chip_width("CHAPTER TWO", 17, "Chalkboard SE", bold=True) - 1.2 * 17 / 72.0
    check(_got >= _want - 1e-3, "a bold chip in a .ttc family is as wide as its bold face ({:.3f} for {:.3f}in)".format(
        _got, _want))
_tbs = [sh for sh in _s.shapes if getattr(sh, "has_text_frame", False) and sh.text_frame.text in ("MEMBERS", "会员")]
check(len(_tbs) == 2 and all(t.text_frame.word_wrap is False for t in _tbs), "chip text never wraps")
# the share bar draws its fraction of the track, clamped
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
na.share_bar(s, 1.0, 6.0, 10.0, 0.3, track="E7EAF1", fill="2438F0")
na.share_bar(s, 1.0, 6.5, 10.0, 1.7, track="E7EAF1", fill="2438F0")
ws = sorted(round(sh.width / 914400.0, 2) for sh in s.shapes)
check(ws == [3.0, 10.0, 10.0, 10.0], "share bars: 30% of the track, and a fraction over 1 clamps to the track ({})".format(ws))
# chalk is deterministic for a seed
def chalk_xml(seed):
    prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
    na.chalk_box(s, 1, 1, 3, 2, "F2D16B", seed=seed)
    return "".join(sh._element.xml for sh in s.shapes)
check(chalk_xml(4) == chalk_xml(4) and chalk_xml(4) != chalk_xml(5), "chalk strokes are deterministic for a seed")

# many polygons as one shape: the box is the polygons' own, or the one the caller names (a pixel sprite's colour layers
# share one box). It used to be stretched with an outline of no area from corner to corner, and that outline is a
# hairline across the sprite in PDF viewers built on poppler (2026-12-24; MuPDF draws nothing).
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
SQ = [(2.0, 2.0), (2.5, 2.0), (2.5, 2.5), (2.0, 2.5)]
def _box_pts(sh):
    b = [round(v / 914400.0, 3) for v in (sh.left, sh.top, sh.width, sh.height)]
    return b, [(round(b[0] + int(p.get("x")) / na.U * b[2], 2), round(b[1] + int(p.get("y")) / na.U * b[3], 2))
               for p in sh._element.iter(dk.qn("a:pt"))]
check(_box_pts(na.multipoly(s, [SQ], "2438F0"))[0] == [2.0, 2.0, 0.5, 0.5], "multipoly: the box is the polygons' own")
_b, _p = _box_pts(na.multipoly(s, [SQ], "2438F0", box=(1.0, 1.5, 3.0, 2.0)))
check(_b == [1.0, 1.5, 3.0, 2.0] and _p == SQ, "multipoly(box=): the shape has that box, the polygon stays put ({} {})".format(_b, _p))
try:
    na.multipoly(s, [SQ], "2438F0", box=(2.2, 1.5, 3.0, 2.0)); check(False, "multipoly(box=): a polygon outside the box is refused")
except ValueError:
    check(True, "multipoly(box=): a polygon outside the box is refused")
# a disc the page edge cuts ends at the edge; one off the page is nothing; one on it stays a plain ellipse
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
_cut, _off, _in = na.disc(s, 0, 7.5, 2.0, "2438F0"), na.disc(s, -3, 1, 2.0, "2438F0"), na.disc(s, 5, 3, 2.0, "2438F0")
_b = [round(v / 914400, 2) for v in (_cut.left, _cut.top, _cut.width, _cut.height)]
check(_b == [0.0, 6.5, 1.0, 1.0] and _off is None and 'prst="ellipse"' in _in._element.xml, "disc: cut by the page edge, not hung over it ({})".format(_b))
_lit = [na.disc(s, x, 3, 2.0, na.lit("FF0000"))._element.xml for x in (0, 5)]
check(all("gradFill" in x for x in _lit), "disc: light on a whole one as on a cut one")
check(len(na.paper_sun(s, 6, 8.3, [3.0, 2.0, 1.0], ["F2C230", "F2A230", "F28230"])) == 2, "a sun that has set draws what is still up")
check(na.radial_glow(s, -3, 1, 2.0, "2438F0") is None, "a glow centred off the page draws nothing")
# a giant character standing whole on the page passes though its line's empty lead does not; one that is cut does not pass
for _y, _want in ((-0.32, []), (-1.6, ["OFF_CANVAS"])):
    prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
    _t = s.shapes.add_textbox(*[dk.Inches(v) for v in (1.0, _y, 8.0, 8.1)]); _r = _t.text_frame.paragraphs[0].add_run()
    _r.text, _r.font.size, _r.font.name = "A", dk.Pt(440), "Arial"
    with contextlib.redirect_stdout(io.StringIO()):
        _f = [c for _n, _s, c, _m in dk.lint_layout(prs, verbose=False) if c == "OFF_CANVAS"]
    check(_f == _want, "a 440 pt character at y {}: {}".format(_y, _f))

import visual_languages as vl
def _flat_rings(slide):
    """Filled outlines that enclose nothing: some PDF viewers draw each one as a stray hairline."""
    n = 0
    for sp in slide._element.iter(dk.qn("p:spPr")):
        for path in ([] if sp.find(dk.qn("a:noFill")) is not None else sp.iter(dk.qn("a:path"))):
            rings = [[]] if path.get("fill") != "none" else []
            for el in path if rings else ():
                if el.tag == dk.qn("a:moveTo") and rings[-1]:
                    rings.append([])
                rings[-1] += [(int(p.get("x")), int(p.get("y"))) for p in el.iter(dk.qn("a:pt"))]
            for r in rings:
                a = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]))) / 2.0
                n += bool(r) and a < 1e-6 * na.U * na.U
    return n
for _g in vl.VARIANTS["pixel"]:
    prs = dk.blank_deck(13.333, 7.5)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use("pixel", prs, ground=_g)
    for _page, _kw in vl.REGISTRY["pixel"]["samples"]["copy"]:
        getattr(k, _page)(k.new_slide(), **_kw)
    _n = [_flat_rings(s) for s in prs.slides]
    check(not any(_n), "pixel {}: no sprite carries an outline of no area, a hairline from corner to corner ({})".format(_g, _n))

for line in ok:
    print("  ok   " + line)
for line in bad:
    print("  FAIL " + line)
print("\n{} passed, {} failed".format(len(ok), len(bad)))
sys.exit(1 if bad else 0)
