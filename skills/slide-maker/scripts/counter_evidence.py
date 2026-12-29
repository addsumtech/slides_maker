#!/usr/bin/env python3
"""The COUNTER-EVIDENCE ledger — what the material shows AGAINST the deck's own claims.

The claim ledger proves each claim is in the source. The open ledger catches a hypothesis promoted to
a result. Neither asks the question an expert room asks first: *what in your own results does NOT
support this?* — the metric where the method loses, the subset where it fails, the ablation that
went the other way, the baseline that wins on speed. A deck that shows only the supporting rows reads
as selected, and the room finds the missing row in the paper. The planner already quotes the
limitations the AUTHORS stress; this ledger is the sweep for the results they did not stress.

    "content": {
      "counter_evidence": [
        {"claim":    "<the deck claim it weakens — a claim-ledger id or the claim's words>",
         "evidence": "<what the material shows against it>",
         "source":   "<where — table / figure / page / file:line>",
         "in_deck":  "shown on slide N | in the notes of slide N | omitted — <why it does not change the conclusion>"}
      ]
    }

`[]` is a legitimate value: it records that the sweep happened and found nothing.

SCOPE. An argument deck that carries evidence: the chosen arc names claim-ledger `evidence` and its
shape is not an instructional one. A lecture, a deck with no arc competition (waived), or a deck
with no evidence is out of scope, and nothing here speaks.

ADVISORY ONLY. `notes()` returns lines to print; there is deliberately no `faults()`. Every gate path
prints them and none blocks — the user's call (2026-12-14): a result that weakens a claim is a
judgement about the material, and a gate that forces a row out of a deck with nothing against it
teaches boilerplate.

CLI:  python3 counter_evidence.py <.deck-gates.json | evidence.json>     # print the notes
      python3 counter_evidence.py --selftest
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arc_divergence import _TEACHING_SHAPES  # noqa: E402  (one vocabulary, never a copy)
from written_reason import reason_width  # noqa: E402

KEY = "counter_evidence"
ROW_FIELDS = ("claim", "evidence", "source", "in_deck")
MIN_WHY = 8      # width of the reason an omitted row owes (reason_width: CJK counts double)
_PH = re.compile(r"<[^<>]{1,120}>")
# An `in_deck` that says the result is NOT on a slide or in the notes. Everything else ("shown on
# slide 7", "notes of slide 7", "第7页") is a placement and owes nothing more.
_OMITTED = re.compile(r"^\s*(?:(?:omitted|absent|not shown|left out|dropped|cut)(?=\s|[—–:：,(]|$)|省略|未展示|未呈现|没有放|删去)",
                      re.I)


_SPOKEN = re.compile(r"\bnot(?:e|es|as?|izen|ities|ater)\b|anteckning|备注|備註|讲稿|講稿|ノート|노트|замет", re.I)


def chosen_arc(content) -> dict:
    arc = content.get("arc") if isinstance(content, dict) else None
    if not isinstance(arc, dict):
        return {}
    chosen = str(arc.get("chosen") or "").strip()
    for c in arc.get("candidates") or []:
        if isinstance(c, dict) and str(c.get("name") or "").strip() == chosen:
            return c
    return {}


def in_scope(content) -> bool:
    """An argument arc that carries claim-ledger evidence."""
    if not isinstance(content, dict) or content.get("waived"):
        return False
    arc = chosen_arc(content)
    if not arc:
        return False
    if str(arc.get("shape") or "").strip() in _TEACHING_SHAPES:
        return False
    ev = arc.get("evidence")
    return isinstance(ev, list) and bool(ev)


def _text(v) -> str:
    return str(v or "").strip()


def notes(content, pptx=None) -> list[str]:
    """Advisory lines about the ledger. Empty when it is recorded and complete, or out of scope. With the finished deck, also the
    rows whose figures are not on the slide they name."""
    if not in_scope(content):
        return []
    if KEY not in content:
        return ["`content.{}` is not recorded. Sweep the material for results that WEAKEN the deck's "
                "claims — the metric where the method loses, the subset where it fails, the ablation "
                "that went the other way — and record one row each (claim · evidence · source · "
                "in_deck: shown on slide N | omitted — why). `[]` records a sweep that found nothing. "
                "An expert room looks for the missing row first.".format(KEY)]
    rows = content.get(KEY)
    if not isinstance(rows, list):
        return ["`content.{}` must be a LIST of rows (`[]` when the sweep found nothing).".format(KEY)]
    out: list[str] = []
    for i, r in enumerate(rows):
        if not isinstance(r, dict):
            out.append("`content.{}[{}]` must be an object.".format(KEY, i))
            continue
        missing = [f for f in ROW_FIELDS if not _text(r.get(f)) or _PH.search(_text(r.get(f)))]
        if missing:
            out.append("`content.{}[{}]` has no {} (or still the template's placeholder)."
                       .format(KEY, i, " / ".join(missing)))
            continue
        where = _text(r.get("in_deck"))
        if _OMITTED.match(where):
            why = re.split(r"[—–:：\-]", where, maxsplit=1)
            if not why[1:] or reason_width(why[1]) < MIN_WHY:
                out.append("`content.{}[{}]` is omitted from the deck with no reason — say why "
                           "{!r} does not change the conclusion, or put it on a slide."
                           .format(KEY, i, _text(r.get("evidence"))[:70]))
    return out + (misplaced(content, pptx) if pptx else [])


def misplaced(content, pptx) -> list[str]:
    """Rows that say "shown on slides 3 and 9" while a figure of theirs stands on neither. A row without a figure, a year, and a
    row placed in the notes are left to the reader: a spoken script writes "forty-eight". Advisory, like the rest."""
    rows = content.get(KEY) if in_scope(content) else None
    if not isinstance(rows, list) or not rows:
        return []
    import deck_versions as dv                                          # noqa: PLC0415
    from pptx import Presentation                                       # noqa: PLC0415
    from source_check import _tokens                                    # noqa: PLC0415
    a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    shown = [["".join(t.text or "" for t in p.iter(a + "t")) for p in s._element.iter(a + "p")] for s in Presentation(str(pptx)).slides]
    text = {s["index"]: "\n".join(s["text_lines"] + every) for s, every in zip(dv.read_deck(pptx), shown)}   # charts, and lone figures
    comma = dv.decimal_comma("\n".join(text.values()))
    said = {i: {(p["mantissa"], p["pct"]) for p in _tokens(dv.dot_notation(t, comma))} for i, t in text.items()}
    out = []
    for i, r in enumerate(rows):
        where = _text(r.get("in_deck")) if isinstance(r, dict) else ""
        named = [int(n) for n in re.findall(r"\d+", where) if int(n) in said]
        if not named or _OMITTED.match(where) or _SPOKEN.search(where):
            continue
        ev = _text(r.get("evidence"))
        gone = [p["token"] for p in _tokens(dv.dot_notation(ev, comma))
                if (p["pct"] or p["mantissa"] > 12 and not re.fullmatch(r"(?:19|20)\d\d", p["token"])) and not any((p["mantissa"], p["pct"]) in said[n] for n in named)]
        if gone:
            out.append("`content.{}[{}]` says {!r}, and {} is not on it. Put it there, or say where it is."
                       .format(KEY, i, where[:60], ", ".join(gone)))
    return out


def summary(content) -> str | None:
    """One line for the gate output when the ledger is recorded; None when out of scope or absent."""
    if not in_scope(content) or not isinstance(content.get(KEY), list):
        return None
    if not content[KEY]:
        return "counter-evidence: swept — nothing in the material weakens the deck's claims"
    # Only FILLED rows count: the template's placeholder row is not a result against anything.
    rows = [r for r in content[KEY] if isinstance(r, dict)
            and all(_text(r.get(f)) and not _PH.search(_text(r.get(f))) for f in ROW_FIELDS)]
    if not rows:
        return None
    om = sum(1 for r in rows if _OMITTED.match(_text(r.get("in_deck"))))
    return "counter-evidence: {} result(s) against the claims — {} recorded as on the deck, {} omitted with a reason" \
        .format(len(rows), len(rows) - om, om)


def _selftest() -> int:
    fails: list[str] = []

    def arc(shape="contribution-first", evidence=("c1",)):
        return {"arc": {"chosen": "A", "candidates": [{"name": "A", "shape": shape,
                                                       "evidence": list(evidence)}]}}

    row = {"claim": "c1 — INR beats L+S", "evidence": "L+S wins SSIM at 4x (Table 2)",
           "source": "paper.pdf p.7 Table 2", "in_deck": "shown on slide 9"}
    if not notes(arc()):
        fails.append("an argument deck with no ledger said nothing")
    if notes(dict(arc(), counter_evidence=[])):
        fails.append("an empty ledger (a sweep that found nothing) was flagged")
    if notes(dict(arc(), counter_evidence=[row])):
        fails.append("a complete, placed row was flagged: {}".format(notes(dict(arc(), counter_evidence=[row]))))
    for label, bad in (("no reason", dict(row, in_deck="omitted")),
                       ("thin reason", dict(row, in_deck="omitted — n/a")),
                       ("placeholder", dict(row, evidence="<what the material shows against it>")),
                       ("missing source", {k: v for k, v in row.items() if k != "source"})):
        if not notes(dict(arc(), counter_evidence=[bad])):
            fails.append("{}: not flagged".format(label))
    for ok_why in ("omitted — the 4x SSIM gap is inside the reported noise band",
                   "省略：4倍下的差距在报告的噪声范围内"):
        if notes(dict(arc(), counter_evidence=[dict(row, in_deck=ok_why)])):
            fails.append("an omitted row WITH a reason was flagged: {!r}".format(ok_why))
    if notes(arc(shape="concept-example-check")):
        fails.append("a teaching deck was asked for counter-evidence")
    if notes(arc(evidence=())):
        fails.append("an arc carrying no evidence was asked for counter-evidence")
    if notes({"waived": "one possible arc"}) or notes({}) or notes(None):
        fails.append("a deck with no arc competition was asked for counter-evidence")
    if notes(dict(arc(), counter_evidence="none")) == []:
        fails.append("a non-list ledger passed silently")
    if summary(dict(arc(), counter_evidence=[{f: "<{}>".format(f) for f in ROW_FIELDS}])):
        fails.append("summary counted the template's placeholder row as a result")
    s = summary(dict(arc(), counter_evidence=[row, dict(row, in_deck="omitted — inside the noise band")]))
    if not s or "2 result" not in s or "1 omitted" not in s:
        fails.append("summary does not count rows and omissions: {!r}".format(s))
    for f in fails:
        print("FAIL " + f)
    print("[counter_evidence selftest] {}".format("FAILED: {}".format(len(fails)) if fails else "ok"))
    return 1 if fails else 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--selftest"]:
        return _selftest()
    if len(argv) != 1:
        print(next(b for b in __doc__.split("\n\n") if b.startswith("CLI:")))
        return 2
    rec = json.loads(Path(argv[0]).expanduser().read_text(encoding="utf-8"))
    content = rec.get("content") if isinstance(rec, dict) else None
    for m in notes(content):
        print("[warn] COUNTER-EVIDENCE: " + m)
    s = summary(content)
    if s:
        print("[ok] " + s)
    return 0


if __name__ == "__main__":
    from _console import helped
    helped(__doc__)
    sys.exit(main())
