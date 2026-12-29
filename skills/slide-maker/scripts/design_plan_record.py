#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""design_plan_record — the art director's Design plan is a FILE the hand-off gate re-reads.

🔴 WHY THIS EXISTS. Measured 2026-11-07: in eight real runs of the current skill not one opened
`agents/slide-design.md`. The agents typed the `design_plan` fields into `.deck-gates.json`
themselves, and the gate — which required the fields — could not tell that from an art director's
work. Three of four runs of the older skill read the file, and the older skill won a blind design
comparison on three or four of four briefs. A required FIELD is satisfied by typing; a required
ARTIFACT in the shape slide-design.md's "Output — the Design plan" prescribes is not.

So the Design plan the art director returns is saved as a markdown file and recorded here:

    python3 scripts/design_plan_record.py <design-plan.md> --deck <deck-dir> --dispatched
    python3 scripts/design_plan_record.py <design-plan.md> --deck <deck-dir> \\
            --waived "<why no subagent could run>" --category no-dispatch-on-host

It checks the plan carries the Output sections (Design language · Deck rhythm · Per-slide design ·
Form ledger · Design self-verify — English or Chinese headings) and at least 15 of the 19 lettered
self-verify checks (a)–(s), then writes `design_plan.plan_file` = {path, sha256, dispatched} into
`.deck-gates.json`, keeping every other field. `render_deck.py --gate-check` re-reads the file: a
missing record, a plan edited after recording, or a self-authored plan without an allowed waiver
category blocks. `--dispatched` is a claim about what you did, like a critic review's provenance —
the gate can check the artifact, not the dispatch; on a host that can dispatch, dispatch.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

GATES = ".deck-gates.json"
SECTIONS = (  # (name, accepted heading phrases, lower-cased)
    ("Design language", ("design language", "设计语言")),
    ("Deck rhythm", ("deck rhythm", "rhythm", "节奏")),
    ("Per-slide design", ("per-slide design", "per-slide", "逐页", "每页设计")),
    ("Form ledger", ("form ledger", "形式台账", "形式账本", "台账")),
    ("Design self-verify", ("self-verify", "自检")),
)
CHECK_LETTERS = "abcdefghijklmnopqrs"
# The ground plan — light/dark pacing, decided in the Deck rhythm. Measured 2026-11-08: the older skill's
# decks flipped 1–3 interior pages against the deck's ground (7 across four decks) and won a blind design
# comparison on every consistent pair; the newer decks flipped 0–1, because register kits paint the quiet
# ground on every content page, and reviewers named "dark and light pages alternate" as the difference.
SINGLE_GROUND = ("conservative", "visual-language", "template-locked", "tiny-deck", "world", "evidence")
FLIP_DELTA = 0.35       # luminance distance from the deck's median ground that reads as a flipped page
# A DARK deck flips UP to a lifted, tinted ground (slate, steel — a palette tone), not to white: measured
# 2026-11-19, launch decks on a 0.10 ground flipped 2–4 pages to 0.88–0.93 and read as a different deck
# cutting in (user: "背景颜色反差较大有点突兀"). The light-deck flip to a deep page is unchanged.
DARK_DECK = 0.35        # a deck whose median page is darker than this is a dark deck
DARK_FLIP = (0.12, 0.60)  # a dark deck's flip: at least this far above its ground, and no brighter than this
MAX_FLIPS = 3
_GROUNDS_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?(grounds|底色)(?:\*\*)?\s*[:：]\s*(.+)$", re.I | re.M)
# The hero page — one moment of type drama. Measured 2026-11-08 on the launch brief: the winning decks put
# their biggest type at 5.7–7.1x the deck's typical top size (the gallery decks 2.3–6.5x); the losing one at
# 1.6x — "tidy but quiet". A planned hero is checked on the built file: its largest type must reach HERO_RATIO
# times the median of every slide's largest type.
HERO_NONE = ("conservative", "template-locked", "tiny-deck", "image-led")
HERO_RATIO = 2.5
# ...and set apart by COLOUR. Decided with the user 2026-12-09 ("只用一种底色不是什么大问题…高潮页通过设置不同的
# 颜色来强调"): one ground for the deck is fine, but the page it exists for is painted in its own colour — a deep
# ground or a colour field over most of the page. Measured on the 2026-12-08 bench renders: colour pages read
# 0.98–1.00 of their area off the deck's ground colour, content pages 0.06–0.40; the two decks whose hero sat on
# the quiet ground (0.08, 0.17) both lost their blind pairs as "no focal page".
HERO_FIELD = 0.55
# How far a colour must sit from the deck's ground (CIE Lab distance) to read as painted. The first bar was an RGB
# distance of 60, which most pale fields on a pale ground miss though the eye sees them (D9D0F7 on F6F6F8 is 48).
PAINTED = 10.0
_HERO_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?(hero|高潮页)(?:\*\*)?\s*[:：]\s*(.+)$", re.I | re.M)
MIN_CHECKS = 15
# The headline chassis — WHERE the title sits, decided per page. Measured 2026-11-18 on the gallery decks: ~11-13 of
# every 14 interior pages carried the same kicker + title in the same top-left spot, because every skeleton divides
# the band UNDER the title bar. A plan names the pages that leave it (deckkit.headline kinds) and the gate measures
# them on the built file, the way it measures the hero and the grounds.
HEADLINE_KINDS = ("hero", "lower-third", "rail", "none")
HEADER_ONLY = ("conservative", "template-locked", "tiny-deck", "report")
_HEADLINES_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?(headlines|标题位置)(?:\*\*)?\s*[:：]\s*(.+)$", re.I | re.M)
WAIVER_CATEGORIES = ("no-dispatch-on-host", "tiny-ask")
# The deck's WORLD — one real space or object drawn once (scripts/scene.py) and shown through a camera per
# slide. Decided 2026-12-08: the per-page infographic is the commonest machine look, and a deck that keeps
# one world across its pages reads as designed. The plan decides it in one line, like the hero and grounds;
# `world: none` takes a category, so "no" is a decision with a reason rather than a default. The `evidence`
# category is the academic register (purposes.REGISTERS): a talk read figure by figure.
WORLD_NONE = ("no-physical-centre", "evidence", "template-locked", "tiny-deck", "image-led")
WORLD_TAG = ":camera crop"                 # scene.py names every world shape `!!<key>+bleed…` + this
_WORLD_RE = re.compile(r"^\s*[-*]?\s*(?:\*\*)?(world|世界)(?:\*\*)?\s*[:：]\s*(.+)$", re.I | re.M)


def _plain(text: str) -> str:
    """The plan without the marks that dress it. `**grounds:** flips 4, 8` and `` `grounds: flips 4, 8` `` are the same decision, and
    a parser that reads only one of them sent art directors' finished plans back for their asterisks (audit 2026-12-29)."""
    text = re.sub(r"\*\*|__|`", "", text or "")
    return re.sub(r"^\s*\|\s*((?:grounds|hero|headlines|world)\b[^|]*?)\s*\|\s*([^|]+?)\s*\|\s*$", r"\1: \2", text, flags=re.I | re.M)


def _checks_answered(text: str) -> set:
    """The letters of the self-verify checks the plan answers, one a line or several: `(a) passes`, `a) ok`, `a pass · b pass`."""
    found = set(re.findall(r"\(([a-s])\)", text))
    at = re.search(r"^#{1,6}[^\n]*(?:self-verify|自检)[^\n]*$", text, re.I | re.M)
    tail = text[at.end():] if at else ""
    return found | {m.lower() for m in re.findall(
        r"(?:^|[\s·;,|/])([a-s])(?:[).:]\s|\s*[:=]\s*|\s+(?=(?:pass|ok|yes|no\b|n/a|fail|fixed|done|✓|✔|通过)))", tail, re.I)}


def parse_world(text: str):
    """The plan's `world:` line — {"what", "slides": [n…], "why"} or {"none": category, "why"}, {"bad": raw},
    or None when there is no such line. Slides are written `slides 2-5, 8` (ranges allowed)."""
    m = _WORLD_RE.search(_plain(text))
    if not m:
        return None
    body = m.group(2).strip()
    parts = re.split(r"\s+[—–]\s+|\s+--?\s+", body, maxsplit=2)
    head = parts[0].strip()
    if head.lower().startswith(("none", "无")):
        why = " — ".join(parts[1:])
        cat, _, reason = why.partition(":") if ":" in why else why.partition("：")
        return {"none": cat.strip().lower(), "why": reason.strip()}
    rest = " — ".join(parts[1:])
    sm = re.search(r"(?:slides?|页|第)\s*([\d\s,，、\-–~]+)", rest, re.I)
    slides = []
    if sm:
        for a, b in re.findall(r"(\d+)\s*(?:[-–~]\s*(\d+))?", sm.group(1)):
            slides += list(range(int(a), int(b) + 1)) if b else [int(a)]
    if not head or not slides:
        return {"bad": body}
    return {"what": head, "slides": sorted(set(slides)), "why": rest}


def world_faults(world, pptx_path: str) -> list[str]:
    """Planned world slides the BUILT deck does not show; [] when they hold or nothing is planned."""
    if not isinstance(world, dict) or not world.get("slides") or not pptx_path or not os.path.isfile(pptx_path):
        return []
    from pptx import Presentation
    slides = list(Presentation(pptx_path).slides)
    out = []
    for n in world["slides"]:
        if not 1 <= n <= len(slides):
            out.append("planned world camera on slide %d, but the deck has %d slides" % (n, len(slides)))
            continue
        k = sum(1 for sh in slides[n - 1].shapes if WORLD_TAG in str(sh.name or ""))
        if k < 3:
            out.append("slide %d is planned as a camera on the world (%s) but carries %d world shapes — draw it "
                       "with scene.World(...).shoot(slide, …) so every camera shows the same world"
                       % (n, world.get("what", "")[:40], k))
    return out


def parse_grounds(text: str):
    """The plan's `grounds:` line — {"flips": [slide numbers], "why"} or {"single": category, "why"},
    {"bad": raw} when it is neither, None when there is no such line."""
    m = _GROUNDS_RE.search(_plain(text))
    if not m:
        return None
    body = m.group(2).strip()
    parts = re.split(r"\s+[—–]\s+|\s+--?\s+", body, maxsplit=1)
    head, why = parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")
    low = head.lower()
    if low.startswith(("flip", "翻转")):
        return {"flips": [int(n) for n in re.findall(r"\d+", head)], "why": why}
    if low.startswith(("single", "单一", "统一")):
        cat, _, reason = why.partition(":") if ":" in why else why.partition("：")
        return {"single": cat.strip().lower(), "why": reason.strip()}
    return {"bad": body}


def parse_hero(text: str):
    """The plan's `hero:` line — {"slide": n, "why"} or {"none": category, "why"}, {"bad": raw}, or None."""
    m = _HERO_RE.search(_plain(text))
    if not m:
        return None
    body = m.group(2).strip()
    parts = re.split(r"\s+[—–]\s+|\s+--?\s+", body, maxsplit=1)
    head, why = parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")
    low = head.lower()
    if low.startswith(("none", "无")):
        cat, _, reason = why.partition(":") if ":" in why else why.partition("：")
        return {"none": cat.strip().lower(), "why": reason.strip()}
    n = re.findall(r"\d+", head)
    if n:                                      # "slide 6", "Folie 6", "6": the word for a page, in any language
        return {"slide": int(n[0]), "why": why}
    return {"bad": body}


def parse_headlines(text: str):
    """The plan's `headlines:` line — {"pages": {slide: kind}, "why"} or {"header": category, "why"},
    {"bad": raw} when it is neither, None when there is no such line."""
    m = _HEADLINES_RE.search(_plain(text))
    if not m:
        return None
    body = m.group(2).strip()
    parts = re.split(r"\s+[—–]\s+|\s+--?\s+", body, maxsplit=1)
    head, why = parts[0].strip(), (parts[1].strip() if len(parts) > 1 else "")
    low = head.lower().replace("_", "-")
    if low.startswith(("header", "页眉")):
        cat, _, reason = why.partition(":") if ":" in why else why.partition("：")
        return {"header": cat.strip().lower(), "why": reason.strip()}
    pages = {}
    for kind, nums in re.findall(r"(hero|lower-third|rail|none)\s*([\d,，、\s]+)", low):
        for n in re.findall(r"\d+", nums):
            pages[int(n)] = kind
    if not pages:
        return {"bad": body}
    return {"pages": pages, "why": why}


def _slide_text_boxes(pptx_path):
    """Per slide: (canvas w, h in inches, [(size pt, left, top, w, h, vertical)], picture area share)."""
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    def walk(shapes):
        for sh in shapes:
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from walk(sh.shapes)
            else:
                yield sh
    prs = Presentation(pptx_path)
    W, H = prs.slide_width / 914400.0, prs.slide_height / 914400.0
    out = []
    for slide in prs.slides:
        boxes, pic = [], 0.0
        for sh in walk(slide.shapes):
            if sh.width is None or sh.height is None:
                continue
            l, t, w, h = (v / 914400.0 for v in (sh.left or 0, sh.top or 0, sh.width, sh.height))
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                vis_w = max(0.0, min(l + w, W) - max(l, 0.0))
                vis_h = max(0.0, min(t + h, H) - max(t, 0.0))
                pic = max(pic, vis_w * vis_h / (W * H))
                continue
            if not getattr(sh, "has_text_frame", False) or not sh.has_text_frame:
                continue
            if t + h <= 0 or l + w <= 0:                  # a11y_title sits wholly above the canvas
                continue
            size = 0.0
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    sz = r.font.size or p.font.size
                    if sz is not None and r.text.strip():
                        size = max(size, sz.pt)
            if size:
                vert = sh.text_frame._txBody.bodyPr.get("vert") in ("eaVert", "vert", "vert270", "wordArtVertRtl")
                boxes.append((size, l, t, w, h, vert))
        out.append((W, H, boxes, pic))
    return out


def headline_faults(headlines, pptx_path: str) -> list[str]:
    """Planned headline pages the BUILT deck does not carry; [] when they hold or nothing is planned."""
    if not isinstance(headlines, dict) or not headlines.get("pages") or not pptx_path or not os.path.isfile(pptx_path):
        return []
    deck = _slide_text_boxes(pptx_path)
    planned = {int(k) for k in headlines["pages"]}
    zone = []                     # the deck's header-title size: top band, left edge, on the UNplanned pages
    for i, (W, H, boxes, _pic) in enumerate(deck, 1):
        if i in planned:
            continue
        z = [b[0] for b in boxes if b[0] >= 18 and not b[5] and b[2] < 0.2 * H and b[1] < 0.25 * W]
        if z:
            zone.append(max(z))
    title = sorted(zone)[len(zone) // 2] if zone else 26.0
    out = []
    for n, kind in sorted((int(k), v) for k, v in headlines["pages"].items()):   # JSON keys arrive as strings
        if not 1 <= n <= len(deck):
            out.append("planned %s headline on slide %d, but the deck has %d slides" % (kind, n, len(deck)))
            continue
        W, H, boxes, pic = deck[n - 1]
        big = max(boxes, key=lambda b: b[0]) if boxes else None
        if kind == "hero":
            if not big or big[0] < 1.8 * title:
                out.append("slide %d is planned as a HERO headline but its largest type is %.0f pt — %.1fx the deck's "
                           "title size (%.0f pt); the headline-as-image needs %.0f pt or more (`dk.headline(slide, "
                           "'hero', …)`)" % (n, big[0] if big else 0, (big[0] if big else 0) / title, title, 1.8 * title))
        elif kind == "lower-third":
            low = [b for b in boxes if b[0] >= 18 and b[2] >= 0.5 * H]
            if pic < 0.4 or not low:
                out.append("slide %d is planned as a LOWER-THIRD headline: it needs a picture over at least 40%% of "
                           "the page (has %.0f%%) and the title in the lower half (%s) — `dk.headline(slide, "
                           "'lower_third', …, image=<path>)`" % (n, pic * 100, "found" if low else "none there"))
        elif kind == "rail":
            ok = any(b[5] or (b[1] + b[3] / 2 < 0.4 * W and b[4] >= 0.4 * H) for b in boxes if b[0] >= 18)
            if not ok:
                out.append("slide %d is planned as a RAIL headline but no title runs down the left of the page (a "
                           "column at least 40%% of the height, or vertical text) — `dk.headline(slide, 'rail', …)`" % n)
        elif kind == "none":
            hdr = [b for b in boxes if 0.8 * title <= b[0] < 1.8 * title and not b[5] and b[2] < 0.2 * H
                   and b[1] < 0.25 * W]
            if hdr:
                out.append("slide %d is planned with NO visible headline but carries a %.0f pt title in the header "
                           "spot — let the number or picture speak and put the title in `dk.a11y_title()` "
                           "(`dk.headline(slide, 'none', …)` does both)" % (n, hdr[0][0]))
    return out


def _slide_tops(pptx_path):
    """The largest font size (pt) on each slide, groups included; 0 for a slide with no sized text."""
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    def walk(shapes):
        for sh in shapes:
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from walk(sh.shapes)
            else:
                yield sh
    tops = []
    for slide in Presentation(pptx_path).slides:
        top = 0.0
        for sh in walk(slide.shapes):
            if not getattr(sh, "has_text_frame", False) or not sh.has_text_frame:
                continue
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    sz = r.font.size or p.font.size
                    if sz is not None and r.text.strip():
                        top = max(top, sz.pt)
        tops.append(top)
    return tops


def hero_faults(hero, pptx_path: str) -> list[str]:
    """[] when the planned hero page carries the deck's type drama; a named fault with a target size otherwise."""
    if not isinstance(hero, dict) or not hero.get("slide") or not pptx_path or not os.path.isfile(pptx_path):
        return []
    tops = _slide_tops(pptx_path)
    n = hero["slide"]
    if not 1 <= n <= len(tops):
        return ["the planned hero is slide %d, but the deck has %d slides" % (n, len(tops))]
    sized = sorted(t for t in tops if t > 0)
    if not sized:
        return []
    med = sized[len(sized) // 2]
    if tops[n - 1] < HERO_RATIO * med:
        return ["the hero page (slide %d) tops out at %.0f pt — %.1fx the deck's typical top size (%.0f pt). The "
                "peak needs its number or words at %.0f pt or more (%.1fx), so it reads as the moment the deck "
                "exists for" % (n, tops[n - 1], tops[n - 1] / med, med, HERO_RATIO * med, HERO_RATIO)]
    return []


def _deck_ground(files):
    """The deck's ground colour: the commonest colour (16-level bins) over all its rendered pages."""
    from collections import Counter
    from PIL import Image
    from pil_compat import pixels
    c = Counter()
    for f in files:
        c.update(tuple(v // 16 for v in px) for px in pixels(Image.open(f).convert("RGB").resize((96, 54))))
    return tuple(v * 16 + 8 for v in c.most_common(1)[0][0])


def _lab(px):
    from brand_kit import lab
    return lab(px)


def _painted_share(img, ground):
    """Share of a page that is visibly off the deck's ground colour (Lab distance >= PAINTED)."""
    from pil_compat import pixels
    g, seen, off, n = _lab(ground), {}, 0, 0
    for px in pixels(img.convert("RGB").resize((96, 54))):
        if px not in seen:
            seen[px] = sum((a - b) ** 2 for a, b in zip(_lab(px), g)) ** 0.5 >= PAINTED
        off += seen[px]
        n += 1
    return off / n


def hero_colour_faults(hero, render_dir: str) -> list[str]:
    """[] when the planned hero page is painted apart from the deck's ground (HERO_FIELD of it off the ground
    colour); a named fault otherwise. Nothing to measure without renders or without a planned hero slide."""
    if not isinstance(hero, dict) or not hero.get("slide"):
        return []
    import glob
    from PIL import Image
    files = sorted(glob.glob(os.path.join(render_dir or "", "slide[0-9]*.png")))
    n = hero["slide"]
    if not files or not 1 <= n <= len(files):
        return []
    g = _deck_ground(files)
    share = _painted_share(Image.open(files[n - 1]), g)
    if share >= HERO_FIELD:
        return []
    return ["the hero page (slide %d) sits on the deck's own ground — %.0f%% of it is off the ground colour, it "
            "needs %.0f%%. Paint the page it exists for apart: a deep ground (`dk.slide_background(slide, "
            "<the deck's deep tone>)`, ink re-chosen) or a colour field over most of the page, in the deck's lead colour or the "
            "colour its measure encodes" % (n, share * 100, HERO_FIELD * 100)]


def dispatch_contradiction(plan_file, critic) -> str:
    """A self-authored plan waived as `no-dispatch-on-host` in a run whose critic loop DID run — the host
    dispatched a critic, so it could dispatch the art director. Measured 2026-12-09: two of four bench runs
    wrote this waiver and then dispatched a critic and a blind reader. '' when there is no contradiction."""
    if not isinstance(plan_file, dict) or plan_file.get("waived_category") != "no-dispatch-on-host":
        return ""
    if not isinstance(critic, dict):
        return ""
    if critic.get("reviews") or critic.get("waived_category") == "cap-reached-majors-open":
        return ("the plan is waived as `no-dispatch-on-host`, but this run's critic loop ran — the host CAN "
                "dispatch. Dispatch agents/slide-design.md as the art director (`dispatch_brief.py`) and record "
                "its plan, or record why the critic ran here and the art director could not")
    return ""


def validate(text: str) -> list[str]:
    """Faults in a Design plan's shape; [] when it carries slide-design.md's Output sections."""
    if not text.strip():
        return ["the design plan file is empty"]
    heads = [l.strip().lstrip("#").strip().lower() for l in text.splitlines() if re.match(r"^\s*#{1,6}\s", l)]
    faults = []
    for name, phrases in SECTIONS:
        if not any(p in h for h in heads for p in phrases):
            faults.append("missing the `%s` section (agents/slide-design.md → \"Output — the Design plan\")" % name)
    g = parse_grounds(text)
    if g is None:
        faults.append("no `grounds:` line in the Deck rhythm — write `grounds: flips <slide>, <slide> — <why>` "
                      "(the interior beats that flip against the deck's ground, as a family) or `grounds: single "
                      "— <%s>: <why>`" % " | ".join(SINGLE_GROUND))
    elif "bad" in g:
        faults.append("the `grounds:` line must start with `flips` or `single`, not %r" % g["bad"][:60])
    elif "flips" in g and len(g["flips"]) > MAX_FLIPS:
        faults.append("`grounds: flips` names %d pages — at most %d; a flip is an accent on the deck's turns, and "
                      "more pages read as a second deck cutting in" % (len(g["flips"]), MAX_FLIPS))
    elif "flips" in g and len(g["flips"]) < 2:
        faults.append("`grounds: flips` names %d page — flips come as a family (two or more interior beats); a "
                      "lone flip reads as an error, not rhythm" % len(g["flips"]))
    elif "single" in g and g["single"] not in SINGLE_GROUND:
        faults.append("`grounds: single` needs a category from: %s (got %r)"
                      % (", ".join(SINGLE_GROUND), g["single"]))
    h = parse_hero(text)
    if h is None:
        faults.append("no `hero:` line in the Deck rhythm — write `hero: slide <n> — <the number or words it "
                      "is built around>` or `hero: none — <%s>: <why>`" % " | ".join(HERO_NONE))
    elif "bad" in h:
        faults.append("the `hero:` line must be `slide <n>` or `none`, not %r" % h["bad"][:60])
    elif "none" in h and h["none"] not in HERO_NONE:
        faults.append("`hero: none` needs a category from: %s (got %r)" % (", ".join(HERO_NONE), h["none"]))
    hl = parse_headlines(text)
    if hl is None:
        faults.append("no `headlines:` line in the Deck rhythm — write `headlines: hero <n>; lower-third <n>; rail "
                      "<n>; none <n> — <why>` (two or more interior pages whose headline leaves the header spot) or "
                      "`headlines: header — <%s>: <why>`" % " | ".join(HEADER_ONLY))
    elif "bad" in hl:
        faults.append("the `headlines:` line must name pages as `hero|lower-third|rail|none <slide numbers>` or be "
                      "`header — <category>: <why>`, not %r" % hl["bad"][:60])
    elif "pages" in hl and len(hl["pages"]) < 2:
        faults.append("`headlines:` names %d page — move the headline on two or more interior pages, or write "
                      "`headlines: header — <category>: <why>`" % len(hl["pages"]))
    elif "header" in hl and hl["header"] not in HEADER_ONLY:
        faults.append("`headlines: header` needs a category from: %s (got %r)" % (", ".join(HEADER_ONLY), hl["header"]))
    w = parse_world(text)
    if w is None:
        faults.append("no `world:` line in the Deck rhythm — write `world: <the space or object> — slides <n-m> — "
                      "<why>` (drawn once with scene.World, one camera per slide) or `world: none — <%s>: <why>`"
                      % " | ".join(WORLD_NONE))
    elif "bad" in w:
        faults.append("the `world:` line must be `<what> — slides <n-m>` or `none — <category>: <why>`, not %r"
                      % w["bad"][:60])
    elif "slides" in w and len(w["slides"]) < 2:
        faults.append("`world:` names one slide — a world is seen through two or more cameras; one drawing on one "
                      "page is a figure, write `world: none — <category>: <why>`")
    elif "none" in w and w["none"] not in WORLD_NONE:
        faults.append("`world: none` needs a category from: %s (got %r)" % (", ".join(WORLD_NONE), w["none"]))
    found = _checks_answered(_plain(text))
    if len(found) < MIN_CHECKS:
        faults.append("carries %d of the 19 Design self-verify checks (a)–(s); the plan is not ready until "
                      "at least %d are answered" % (len(found), MIN_CHECKS))
    return faults


def ground_faults(grounds, render_dir: str) -> list[str]:
    """Planned flips the BUILT deck does not carry, read from the rendered pages; [] when they hold or when
    there is nothing to measure (no renders, or a single-ground plan)."""
    if not isinstance(grounds, dict) or not grounds.get("flips"):
        return []
    import glob
    files = sorted(glob.glob(os.path.join(render_dir or "", "slide[0-9]*.png")))
    if not files:
        return []
    from PIL import Image, ImageStat
    lum = [ImageStat.Stat(Image.open(f).convert("L").resize((96, 54))).mean[0] / 255 for f in files]
    med = sorted(lum)[len(lum) // 2]
    out = []
    dark = med < DARK_DECK
    for n in grounds["flips"]:
        if not 1 <= n <= len(lum):
            out.append("planned flip on slide %d, but the deck has %d slides" % (n, len(lum)))
        elif dark and lum[n - 1] > DARK_FLIP[1]:
            out.append("planned flip on slide %d jumps to a near-white page (luminance %.2f) in a dark deck "
                       "(%.2f) — it reads as another deck cutting in. Lift the ground to a tinted mid tone "
                       "from the palette instead (a slate or steel, luminance %.2f-%.2f; light cards on it "
                       "carry a chart that needs a light field)" % (n, lum[n - 1], med, med + DARK_FLIP[0],
                                                                   DARK_FLIP[1]))
        elif dark and lum[n - 1] - med < DARK_FLIP[0]:
            out.append("planned flip on slide %d is not built — its page reads on the deck's own dark ground "
                       "(luminance %.2f vs %.2f). Lift it to a tinted mid tone (luminance %.2f-%.2f) or change "
                       "the plan" % (n, lum[n - 1], med, med + DARK_FLIP[0], DARK_FLIP[1]))
        elif not dark and abs(lum[n - 1] - med) <= FLIP_DELTA \
                and _painted_share(Image.open(files[n - 1]), _deck_ground(files)) < HERO_FIELD:
            out.append("planned flip on slide %d is not built — its page reads on the deck's own ground "
                       "(luminance %.2f vs the deck's %.2f). Paint the flipped ground "
                       "(`dk.slide_background(slide, <the deck's deep tone, or its lead's pale field>)`, ink re-chosen for it) or "
                       "change the plan"
                       % (n, lum[n - 1], med))
    return out


def _sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _resolve(path, deck_dir):
    return path if os.path.isabs(path) else os.path.join(deck_dir, path)


def gate_faults(design: dict, deck_dir: str) -> list[str]:
    """What the hand-off gate refuses about the recorded art-director plan; [] when it holds."""
    pf = design.get("plan_file") if isinstance(design, dict) else None
    if not isinstance(pf, dict) or not pf.get("path"):
        return ["no art-director plan on record. Dispatch agents/slide-design.md (`python3 scripts/"
                "dispatch_brief.py prompt --brief <brief> --role design`), save the Design plan it returns "
                "as a .md file, and record it: `python3 scripts/design_plan_record.py <design-plan.md> "
                "--deck %s --dispatched`" % (deck_dir or ".")]
    path = _resolve(pf["path"], deck_dir)
    if not os.path.isfile(path):
        return ["the recorded design plan %s does not exist — record the file the art director returned"
                % pf["path"]]
    faults = []
    if pf.get("sha256") != _sha(path):
        faults.append("the design plan %s changed after it was recorded — re-run design_plan_record.py on "
                      "the version the deck was built from" % pf["path"])
    with open(path, encoding="utf-8", errors="replace") as f:
        faults += validate(f.read())
    if pf.get("dispatched") is not True:
        if pf.get("waived_category") not in WAIVER_CATEGORIES or not str(pf.get("waived") or "").strip():
            faults.append("the design plan is SELF-AUTHORED (dispatched: false) with no allowed waiver — "
                          "dispatch the art director, or record why one could not run: --waived \"<why>\" "
                          "--category %s" % " | ".join(WAIVER_CATEGORIES))
    return faults


def record(plan_path, deck_dir, dispatched, waived=None, category=None) -> dict:
    if not os.path.isfile(plan_path):
        raise SystemExit("[design_plan_record] no such file: %s" % plan_path)
    with open(plan_path, encoding="utf-8", errors="replace") as f:
        faults = validate(f.read())
    if faults:
        raise SystemExit("[design_plan_record] %s is not a complete Design plan:\n  - %s"
                         % (plan_path, "\n  - ".join(faults)))
    if not dispatched and (category not in WAIVER_CATEGORIES or not (waived or "").strip()):
        raise SystemExit("[design_plan_record] a self-authored plan needs --waived \"<why>\" and --category "
                         "one of: %s" % ", ".join(WAIVER_CATEGORIES))
    gp = os.path.join(deck_dir, GATES)
    try:
        with open(gp, encoding="utf-8") as f:
            gates = json.load(f)
    except FileNotFoundError:
        gates = {}
    except ValueError as e:
        raise SystemExit("[design_plan_record] %s is not valid JSON: %s" % (gp, e))
    design = gates.get("design_plan")
    if not isinstance(design, dict):
        design = {}
    # Keep the plan WITH the deck: a plan recorded by a scratchpad path broke the hand-off gate once the
    # scratchpad was wiped (reported by a test build, 2026-11-27). A hidden folder keeps the deliverable clean.
    keep_dir = os.path.join(deck_dir, ".slide-maker")
    os.makedirs(keep_dir, exist_ok=True)
    kept = os.path.join(keep_dir, "design-plan.md")
    if os.path.abspath(plan_path) != os.path.abspath(kept):
        import shutil
        shutil.copyfile(plan_path, kept)
    plan_path = kept
    abs_plan, abs_deck = os.path.abspath(plan_path), os.path.abspath(deck_dir)
    rel = os.path.relpath(abs_plan, abs_deck) if abs_plan.startswith(abs_deck + os.sep) else abs_plan
    with open(plan_path, encoding="utf-8", errors="replace") as f:
        grounds = parse_grounds(f.read())
    with open(plan_path, encoding="utf-8", errors="replace") as f:
        hero = parse_hero(f.read())
    with open(plan_path, encoding="utf-8", errors="replace") as f:
        headlines = parse_headlines(f.read())
    with open(plan_path, encoding="utf-8", errors="replace") as f:
        world = parse_world(f.read())
    pf = {"path": rel, "sha256": _sha(plan_path), "dispatched": bool(dispatched), "grounds": grounds,
          "hero": hero, "headlines": headlines, "world": world}
    if not dispatched:
        pf.update(waived=waived, waived_category=category)
    design["plan_file"] = pf
    gates["design_plan"] = design
    with open(gp, "w", encoding="utf-8") as f:
        json.dump(gates, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return pf


# ── Density: whose decision a dense deck is (formerly density_choice.py) ─────────────────────────────
# density_choice — whose decision a dense deck is. Imported by the density gate in render_deck.py.
#
# 🔴 WHY THIS EXISTS. Measured 2026-11-07/08: twelve real runs of the current skill shipped presented
# decks at a median of 83–168 words a slide by writing `"density": {"waived": "<my reason>"}`, while the
# older skill's runs sat at 54–66 and won a blind design comparison on 11 of 11 consistent pairs. Dense
# pages force small type and leave no room for a hero page — exactly what the reviewers faulted. The
# waiver was meant to record a USER who wants a read-alone deck; it had become the author's way past
# the budget.
#
# So a density waiver counts only when the recorded interview density is text-heavy AND the user chose
# it. A picks row marked `delegated` is the author's preference, not the user's. Balanced (图文均衡 — the
# default) and diagram-heavy decks get no free-text waiver: move the prose to the speaker notes or split
# the slide. Too sparse is a design smell too, but only a note — a statement slide is meant to be bare.

TEXT_HEAVY = ("text-heavy", "text heavy", "textheavy", "文字为主", "文字多", "文字密集", "重文字")
SPARSE_MEDIAN = 6       # words a slide; below this, across 4+ slides, the deck says almost nothing


def _density_pick(gates):
    iv = gates.get("interview") if isinstance(gates, dict) else None
    picks = (iv or {}).get("picks") if isinstance(iv, dict) else None
    for p in picks if isinstance(picks, list) else ():
        if isinstance(p, dict) and str(p.get("axis") or "").lower() == "density":
            return str(p.get("source") or "").strip().lower()
    return None


def density_waiver_allowed(gates: dict) -> tuple[bool, str]:
    """(True, "") when a density waiver records the user's own text-heavy choice; else (False, why)."""
    iv = gates.get("interview") if isinstance(gates, dict) else None
    dens = str((iv or {}).get("density") or "").strip().lower() if isinstance(iv, dict) else ""
    if not any(k in dens for k in TEXT_HEAVY):
        return False, ("the recorded density is %r, not text-heavy — a waiver is for a user who asked for "
                       "a read-alone deck. Move the prose into the speaker notes or split the slide "
                       "(balanced / 图文均衡 is one short sentence per point beside a visual)."
                       % (dens or "unrecorded"))
    if _density_pick(gates) == "delegated":
        return False, ("text-heavy was a `delegated` pick — your preference, not the user's — so it cannot "
                       "waive the budget. Cut to the budget, or ask the user.")
    return True, ""


def density_sparse_note(median: float, total: int) -> str | None:
    """A note (never a block) when a deck of 4+ slides says almost nothing on its pages."""
    if total >= 4 and median < SPARSE_MEDIAN:
        return ("density: very sparse — median %s words a slide. Fine for statement slides; on content "
                "slides a short takeaway line beside the visual reads better than a label alone." % median)
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("plan")
    ap.add_argument("--deck", required=True)
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--dispatched", action="store_true", help="the plan came from a dispatched art director")
    who.add_argument("--waived", help="why no art director could be dispatched")
    ap.add_argument("--category", choices=WAIVER_CATEGORIES)
    a = ap.parse_args(argv)
    try:
        pf = record(a.plan, a.deck, a.dispatched, a.waived, a.category)
    except SystemExit as e:
        print(e, file=sys.stderr)
        return 2
    print("[design_plan_record] recorded %s (%s)" % (pf["path"], "dispatched" if pf["dispatched"]
                                                     else "SELF-AUTHORED — " + pf["waived_category"]))
    # The file is one field of the design record. The next render refused with "STEP 2 NOT DONE" right after this said
    # "recorded", because nothing had named the others (audit 2026-12-29).
    import deck_gates
    left = [p.split(".", 1)[1].split("`")[0] for p in deck_gates.check(deck_gates._load(a.deck)) if p.startswith("`design_plan.")]
    left = [k for k in dict.fromkeys(k.split(".")[0].split("[")[0] for k in left)
            if k not in ("signature_proof", "material_probe", "composition")]           # these three wait for a render
    if left:
        print("[design_plan_record] the plan's other fields go in .deck-gates.json beside it, before the first full render: {}\n"
              "  one at a time: python3 {} set {} design_plan.<field> '<value>'   (all at once: merge)".format(
                  ", ".join(left), os.path.join(os.path.dirname(os.path.abspath(__file__)), "deck_gates.py"), a.deck))
    return 0


try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a character, never kill the report
    safe_stdio()
except Exception:
    pass


if __name__ == "__main__":
    sys.exit(main())
