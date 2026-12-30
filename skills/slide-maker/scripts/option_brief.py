#!/usr/bin/env python3
"""The whole method of the options page on one screen, for any agent: `option_pages.py --brief "<what the user asked for and answered>"`.

WHY ONE SCREEN. The method used to be spread over four reference files of 25,000 to 90,000 characters. Codex keeps about 40,000
characters of a command's output and drops the middle without a word, so on a measured run a third of it never arrived, among it the
rule that a look must fit this user (2026-12-30). What has to be known while the options are made is therefore printed by the tool
that makes them, small enough to arrive whole on any host (tests/test_codex_host.py holds the size).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ME = Path(__file__).resolve().parent / "option_pages.py"

BRIEF = """THE OPTIONS PAGE: three looks the user picks one from, as real slides. Everything this step needs is on this screen.
Read no reference and no script's source for it, and write no notes, README or review file: the effort belongs in the pages.

THE OCCASION
{occasion}
{turned_down}First, in one line: who watches, where and from how far, what they should feel, what the user wants and does not want. Every choice
below answers to it.

1. THE WORDS, `words.json`: the pages THIS deck will have, in the user's own words (`--help` shows the shape). Always a title and subtitle,
   `points` (2-4) and `steps` (3-5: the evening's programme, a method, a road). Add `moment` for a deck that lives on one thing said large
   (an award, a prize draw, a reveal, the one sentence of a launch, a question to the class). Add `chart` only where the deck has figures:
   nobody at a party wants one. No invented name, number or prize.

2. THE SET: three options; two questions settle which, the same for every agent.
   a. WATCHED OR READ? {use}
      - WATCHED: the pages are the scenery of a moment. People come to feel, to celebrate, to be told a story; nobody goes back to a page (a
        gala, a wedding, a launch on a stage, a keynote, a travel story, a lesson for small children). THREE LOOKS, nothing structured.
      - READ: somebody compares, checks, decides, learns or takes notes from the pages (a report, a review, a bid, a pitch for money, a
        course, a defence). TWO LOOKS AND ONE STRUCTURED deck: soft blocks, icons, numbered steps; `--forms` lists thirteen and how to
        write your own (no boxes wanted: `brief` and `table` have none).
      - Both: what most of the time is for. Still open: read. The user's own wish goes first (no structured one, only such, a look they
        named): do that, and `use` begins with "asked".
      Write the answer into words.json: "use": "watched: <why, from what the user said>", or "read: ...", or "asked: <their words>".
   b. DOES A READY-MADE LOOK FIT? It may take ONE of the places for a look, never two. {looks}
      `--looks` shows all thirty in one picture, `--try <name>,<name>` sets up to three in the user's words. Ask of each: 1. Was it made for
      such an occasion, and would this user show it there as it is? 2. Does its world say something true about the subject? A ledger for a
      quarter's figures does; a sports board for "team spirit" is a pun. 3. Can its pages carry what this deck is made of (figures, long
      text, the user's photographs: those marked (P) are built on them)? Three yeses: it takes the place. One no, or turned down, or worn by their last deck: it is out. Never the least bad one.
      Write which into <deck folder>/.deck-gates.json: {{"direction_gate": {{"native_fit": {{"language": "<name>", "why": "..."}}}}}}, or {{"language": "none", "nearest": "<name>", "why": "<the question it failed>"}}.
   c. EVERY OTHER PLACE IS A NEW DESIGN of yours, so there is always one:
        watched   a look fits: 1 ready + 2 new            none fits: 3 new
        read      a look fits: 1 ready + 1 new + 1 structured      none fits: 2 new + 1 structured

3. YOUR NEW DESIGNS, AND HOW THEY DIFFER. Before you draw, write six ideas, a line each: what it is a picture of | what carries it | its ground
   (dark, light, one strong colour) and colours | where the title stands. Strike what would do for anybody's event, and what everyone
   thinks of first. Of the rest keep those furthest apart: no two share what carries them, their colours, or the place of the title.
   (The build refuses two in the same colours or places.)
   What can carry one, a different answer for each:
   - a THING of the occasion, drawn: the stage and its curtain, the product, the vine, the bridge. `--new "<Name>"` starts it.
   - a PICTURE made for it{picture}. Ask for the
     scene with its light, a quiet part for the words, no letters; one or two per option, never the same view on two pages, words native on top.
   - TYPE as the picture: the words of the occasion as large as the page holds, on fields of strong colour that change from page to page.
   - LIGHT, PATTERN or MATERIAL over the whole page: fireworks, confetti, ripples, woven cloth, paper, neon. Words stand in its quiet part.
   The object may come from the trade: a bicycle chain's quarterly review has the bicycle. With none at all (a policy, a budget), draw
   one or two pages of ONE option on a ready-made look (`--new "<Name>" --on <look>`).

4. WHAT MAKES IT LOOK FINISHED. Options turned down as rough lacked these:
   - LIGHT. A shape in one flat colour is clip art. Fill with na.lit("B5121B") for cloth, paper, skin, wood; na.metal("D9A441") for gold and
     steel; na.haze("FFE6A8") for a beam, glass, water; na.radial_glow behind what matters. One light source for the page. (Flat on purpose,
     as in cut paper or a poster, is a style too: then size, colour and composition carry it alone.)
   - DEPTH. Something near, the thing, something far; they overlap, and the near one is cut by the edge of the page.
   - DETAIL. A finished drawing has a hundred parts and more, made in loops (folds, windows, leaves, bubbles, stitches). Twenty parts are an icon.
     curve() bends an outline: nothing alive or cloth has straight edges.
   - SIZE. The picture fills the page and runs off it; the title is large enough for the last row (a stage: 80 points and more; a talk: 50).
   - A NEW COMPOSITION PER PAGE in one world: other camera, other side, other half dark. Never four times a title on top and a row below.
   - INNER PAGES carry the idea like the cover: with the words of `steps` covered, what is left tells how many there are and what each
     does. Draw it or picture it; what nobody would know at a glance from a few lines, take from one icon family (`icons.icon_png`). A list on
     the ground is no page.
   - COLOUR from the thing itself: one ground, one lead, two or three more, each meaning something.
   - WORDS lie on no busy part, no line touches them, and nobody has to search for them.

5. THE LOOP
   a. {python} {me} <deck folder>/_directions --images photos|illustrations|none     builds, checks, writes pages/all.jpg; mend every line marked with a cross
   b. LOOK at pages/all.jpg, then at each page at full size. Name the three weakest points of each of your own options, as a demanding art
      director would; mend them and build again.
   c. The command then prints a short text for one fresh reader. Replace the option that reader finds weakest or made for something else. Once.
   d. Give the user the link it prints, and which one you would take and why, in a sentence.

COMMANDS (after `{python} .../option_pages.py`, as in 5a)
   <folder> --new "<Name>"                 start an option of your own; the file it writes explains the drawing kit
   <folder> --new "<Name>" --on <look>     draw pages of it on a ready-made look        <folder> --new "<Name>" --like <form>    a structured form of your own
   <folder> --looks                        every ready-made look in one picture         <folder> --try starlit,vinyl             some of them (or forms) in your words
   --forms    the structured forms          --help    the shape of the two files
{host}"""

REVIEW = """REVIEW ONCE, before the user sees it. Give one fresh reader (a subagent that has not seen this work; without one, open the picture again and
read as that person) the picture {sheet} and only this:
   These are proposals for the look of a deck, one per row, for: <the user's request in one line>. 1. Row by row: what kind of occasion does it look
   made for, and is it finished enough to be shown there tomorrow? 2. Which row is the weakest, and which page makes it so? 3. Do two rows look
   like the same idea? Three short answers, no praise.
Replace or mend the weakest where answer 1 names another occasion or says no. One round, then go on."""


# What each kind of deck is for, and the ready-made looks made for such decks: where every agent starts, never the verdict. A kind that
# may be either says what decides; one the library has nothing for says so, and no word of the request brings a look back in ("a review of
# the year" led a small model from a gala to the starry page of a letter, 2026-12-30).
WATCHED, READ = "An occasion like this is WATCHED.", "A deck like this is READ."
STARTS = {
    "celebration": (WATCHED, "None was made for a lively evening: expect to design all three. `starlit` is for a quiet one (thanks, a remembrance), `collage` for "
                             "one told in the family's own photographs."),
    "product_pitch": ("A launch on a stage is WATCHED; a sales meeting or a product introduction is READ.", ("interface", "poster")),
    "teaching": ("A lesson for small children is WATCHED; a course people take notes in is READ.", ("chalkboard", "bricks", "periodic")),
    "all_hands": ("A keynote or a kick-off that should lift the room is WATCHED; a town hall with updates and figures is READ.", ("broadsheet", "poster")),
    "grant": (READ, ("journal", "drafting")),
    "committee": (READ, ("journal",)),
    "journal_club": (READ, ("journal",)),
    "clinical_case": (READ, ("journal",)),
    "defense": (READ, ("journal",)),
    "conference_talk": (READ, ("journal", "drafting")),
    "job_talk": (READ, ("journal",)),
    "research_meeting": (READ, ("journal", "chalkboard")),
    "exec_readout": (READ, ("tally", "broadsheet")),
    "work_status": (READ, ("tally", "broadsheet")),
    "client_proposal": (READ, ("wayfinding", "drafting")),
    "investor_pitch": (READ, ("poster", "interface")),
    "student_presentation": (READ, ("chalkboard", "comic")),
    "training": (READ, ("chalkboard", "boardgame", "wayfinding")),
}


def start(ask):
    """(watched or read, where to look first among the ready-made looks) for this request, as two sentences."""
    import purposes
    import vl_specs
    p = purposes.resolve(ask)
    use, looks = STARTS[p.name] if p else ("Say which this one is.", ())
    if isinstance(looks, str):
        return use, looks
    low = ask.lower()
    by_word = {}
    for n, spec in vl_specs.load().items():
        said = [t for t in spec["offer"].get("en", []) + spec["offer"].get("zh", []) if re.search(r"(?<![a-z]){}(?![a-z])".format(re.escape(t.lower())), low)]
        if said and n not in looks:
            by_word[n] = said[0]
    first = ([", ".join(looks) + " (this kind of deck)"] if looks else []) + ["{} (\"{}\")".format(n, w) for n, w in list(by_word.items())[:3]]
    return use, ("Look first at {}; a start, not a verdict.".format(", ".join(first)) if first else
                 "No word of this request names one, which says nothing yet: go through the library before you say none fits.")


def occasion(ask):
    """What the genre registry knows about this occasion, or how to find out."""
    import purposes
    p = purposes.resolve(ask)
    if p is None:
        return ("No kind of deck is recognised in {!r}. That is no fault: say yourself what this occasion is and what people at one expect to "
                "see.".format(" ".join(ask.split())[:80]))
    out = ["{}. {}".format(p.label, p.note), purposes.REGISTERS[p.register][1]]
    if p.arc:
        out.append("Its usual moments: " + "; ".join(p.arc) + ".")
    return "\n".join(out)


def turned_down():
    """What this user has vetoed on earlier decks, and the last look they were given, from their own memory on this machine."""
    import memory
    try:
        known = memory.recall("interview")
    except (OSError, ValueError, KeyError):                    # no memory, or one that cannot be read: the step goes on without it
        return ""
    out = ["THIS USER HAS TURNED DOWN: " + "; ".join(str(v)[:220] for v in known["nogos"][:6]) + ". Hold every option to it, a ready-made one and a form too."] if known["nogos"] else []
    if known["last_look"]:
        out.append("Their last deck looked like this, so do not offer the same again: " + str(known["last_look"])[:200])
    return "\n".join(out + [""]) if out else ""


def brief(ask):
    from generate_images_codex import _have_codex
    from render_deck import sandbox_block
    picture = (" with the free image tool here (Codex: your own; else scripts/generate_images_codex.py). A WATCHED deck\n     has one "
               "option like this, unless the user wants no pictures" if _have_codex() else ", only if you have a free image tool of your own: none was found here")
    host = "\nTHIS HOST: " + sandbox_block() if sandbox_block() else ""
    use, looks = start(ask)
    return BRIEF.format(occasion=occasion(ask), use=use, looks=looks, turned_down=turned_down(), picture=picture, me=ME, python="python3" if sys.platform != "win32" else "python", host=host)
