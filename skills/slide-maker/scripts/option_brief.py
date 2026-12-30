#!/usr/bin/env python3
"""The whole method of the options page on one screen, for any agent: `option_pages.py --brief "<what the user asked for and answered>"`.

WHY ONE SCREEN. The method used to be spread over four reference files of 25,000 to 90,000 characters. Codex keeps about 40,000
characters of a command's output and drops the middle without a word, so on a measured run a third of it never arrived, among it the
rule that a look must fit this user (2026-12-30). What has to be known while the options are made is therefore printed by the tool
that makes them, small enough to arrive whole on any host (tests/test_codex_host.py holds the size).
"""
from __future__ import annotations

import sys
from pathlib import Path

ME = Path(__file__).resolve().parent / "option_pages.py"

BRIEF = """THE OPTIONS PAGE: three looks the user picks one from, as real slides. Everything this step needs is on this screen.
The look is half the deck: a set in which nothing feels made for the occasion loses the user here.

THE OCCASION
{occasion}
{turned_down}Write down in one line, before anything else: who watches, where and from how far, what they should feel, and what the user said about
tone, colour and what they do not want. Every choice below answers to that line.

1. THE WORDS, `words.json`: the pages THIS deck will have, in the user's own words (`--help` shows the shape). Always a title and subtitle,
   `points` (2-4) and `steps` (3-5: the evening's programme, a method, a road). Add `moment` for a deck that lives on one thing said large
   (an award, a prize draw, a reveal, the one sentence of a launch, a question to the class). Add `chart` only where the deck has figures:
   nobody at a party wants one. No invented name, number or prize.

2. THE SET: three options, each one you would be glad to see picked. No kind has a reserved place.
   - AT LEAST ONE is yours, made for this occasion. Where nothing ready was made for it (a gala, a wedding, a festival, a launch, a
     brand's own world) take two or all three of your own, each carried by something else (3).
   - A READY-MADE LOOK earns its place, it is not owed one. Look there first all the same: `--looks` shows all of them in one picture,
     `--try <name>,<name>` sets up to three in the user's words. Then ask of each: was this made for such an occasion, and would the user show it there as it is? A pun
     on a word (a sports board for "team spirit") is a no. Two yeses: offer it. None left: never offer the least bad one, record
     direction_gate.native_fit {{"language": "none", "nearest": "<name>", "why": "<what about this user it does not fit>"}}; an offered one
     records {{"language": "<name>", "why": "..."}}.
   - A STRUCTURED deck (soft blocks, icons, numbered steps; `--forms` lists thirteen, and how to write your own) is for decks that are read,
     decided on or learned from: a report, a review, a bid, a course. There it is often the best one, and two different forms may
     take two places. Not for an evening, a launch or a story.

3. WHAT CARRIES YOUR OWN OPTION. Pick for each one a different answer:
   - a THING of the occasion, drawn: the stage and its curtain, the product, the vine, the bridge. `--new "<Name>"` starts it.
   - a PICTURE made for it, where a free image tool exists (Codex: your own image tool; elsewhere scripts/generate_images_codex.py): ask for the
     scene with its light, a quiet part where the words will stand, and no letters in it; one plate or two per option, cropped
     differently from page to page, words and shapes set natively on top.
   - TYPE as the picture: the words of the occasion as large as the page holds, on fields of strong colour that change from page to page.
   - LIGHT, PATTERN or MATERIAL over the whole page: fireworks, confetti, ripples, woven cloth, paper, neon. Words stand in its quiet part.
   Look for the object in the trade, not only in the occasion: a bicycle chain's quarterly review has the bicycle on the stand. When there
   is none at all (a policy, a budget): draw one or two pages on a ready-made look instead (`--new "<Name>" --on <look>`).

4. WHAT MAKES IT LOOK FINISHED. The options that were turned down as rough or plain lacked these:
   - LIGHT. A shape in one flat colour is clip art. Fill with na.lit("B5121B") for cloth, paper, skin, wood; na.metal("D9A441") for gold and
     steel; na.haze("FFE6A8") for a beam, glass, water; na.radial_glow behind what matters. One light source for the page. (Flat on purpose,
     as in cut paper or a poster, is a style too: then size, colour and composition carry it alone.)
   - DEPTH. Something near, the thing, something far; they overlap, and the near one is cut by the edge of the page.
   - DETAIL. A finished drawing has a hundred parts and more, made in loops (folds, windows, leaves, bubbles, stitches). Twenty parts are an icon.
     curve() bends an outline: nothing alive or cloth has straight edges.
   - SIZE. The picture fills the page and runs off it; the title is large enough for the last row (a stage: 80 points and more; a talk: 50).
   - A NEW COMPOSITION PER PAGE in one world: other camera, other side, other half dark. Never four times a title on top and a row below.
   - COLOUR from the thing itself: one ground, one lead, two or three more, each meaning something. Red and gold is one answer to a feast, not
     the only one.
   - WORDS never lie across a busy part, and nobody has to search for them.

5. THE LOOP
   a. {python} {me} <deck folder>/_directions --images photos|illustrations|none     builds, checks, writes pages/all.jpg; mend every line marked with a cross
   b. LOOK at pages/all.jpg, then at each page at full size. Write down the three weakest points of each of your own options, as a demanding art
      director would. Mend them and build again. A first version is never the one to show.
   c. The command then prints a short text for one fresh reader. Replace the option that reader finds weakest or made for something else. Once.
   d. Give the user the link it prints, and which one you would take and why, in a sentence.

COMMANDS (all: {python} {me} ...)
   <folder> --new "<Name>"                 start an option of your own; the file it writes explains the drawing kit
   <folder> --new "<Name>" --on <look>     draw pages of it on a ready-made look        <folder> --new "<Name>" --like <form>    a structured form of your own
   <folder> --looks                        every ready-made look in one picture         <folder> --try starlit,vinyl             some of them (or forms) in your words
   <folder> --images ...                   build everything                             --forms · --help                        forms · the shape of the two files
{host}"""

REVIEW = """REVIEW ONCE, before the user sees it. Give one fresh reader (a subagent that has not seen this work; without one, open the picture again and
read as that person) the picture {sheet} and only this:
   These are proposals for the look of a deck, one per row, for: <the user's request in one line>. 1. Row by row: what kind of occasion does it look
   made for, and is it finished enough to be shown there tomorrow? 2. Which row is the weakest, and which page makes it so? 3. Do two rows look
   like the same idea? Three short answers, no praise.
Replace or mend the weakest where answer 1 names another occasion or says no. One round, then go on."""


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
    from render_deck import sandbox_block
    host = "\nTHIS HOST: " + sandbox_block() if sandbox_block() else ""
    return BRIEF.format(occasion=occasion(ask), turned_down=turned_down(), me=ME, python="python3" if sys.platform != "win32" else "python", host=host)
