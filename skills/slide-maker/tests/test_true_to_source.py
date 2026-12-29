#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""What the source says is what the slide shows: numbers, files, charts, tables, signs and photos.

Every case here is one a real or an audited run got wrong while each gate was green (2026-12-29): "11,4 h" read as 11 and 4,
a month without a reading drawn as zero, a loss drawn as a white bar, a table whose wrapped rows ran under the block below it,
"−12%" with an upward arrow, a phone photo on its side, a sentence a colleague had inserted that never reached the reader, and
charts put together from rectangles nobody can edit.

Run:  python3 tests/test_true_to_source.py
"""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib
import io
import pathlib
import re
import sys
import tempfile
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import component_audit as ca                                          # noqa: E402
import deck_versions as dv                                            # noqa: E402
import deckkit as dk                                                  # noqa: E402
import designed_charts as dc                                          # noqa: E402
import ingest                                                         # noqa: E402
import lint_deck                                                      # noqa: E402
import source_check as sc                                             # noqa: E402
from PIL import Image                                                 # noqa: E402
from pptx import Presentation                                         # noqa: E402
from pptx.oxml.ns import qn                                           # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp())
PASS, FAIL = [], []


def check(cond, name, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + ("  — " + str(detail)[:200] if detail != "" and not cond else ""))


def tried(fn):
    try:
        return fn()
    except Exception as e:                                            # noqa: BLE001 — shown as the value that matches nothing
        return "raised {}: {}".format(type(e).__name__, str(e)[:120])


def quiet(fn, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = fn(*a, **k)
    return r, out.getvalue()


# ---- how a text writes its numbers
for text, want in (("Stillstand 11,4 h und 7,9 h, einmalig 48.000 €", ["11.4", "7.9", "48,000"]), ("Ausschuss 3,0 %", ["3.0%"]),
                   ("CA 1 234,5 k€, marge 12,5 %", ["1,234.5", "12.5%"]), ("Выручка 1 234,5 млн, рост 3,5 %", ["1,234.5", "3.5%"]),
                   ("Revenue 1,234.5 up 12.5%", ["1,234.5", "12.5%"]), ("See tables 3,4 and 5; 41 lifts", ["3", "4", "5", "41"]),
                   ("累计 1,246 个单元，61.8 万元", ["1,246", "61.8万"]), ("₹12,34,567 raised", ["1,234,567"]),
                   ("acc 0.912, 1,860 units", ["0.912", "1,860"])):
    got = tried(lambda: dv.numbers_in(dv.dot_notation(text, dv.decimal_comma(text))))
    check(got == want, "numbers of {!r}".format(text), got)
check(tried(lambda: dv.decimal_comma("Am 18.01.2027 und 31.12.2026")) is None, "dates say nothing about the decimal sign")

# ---- csv and spreadsheets
f = TMP / "m.csv"
f.write_text("Monat;Wert\nJan;3,5\nFeb;1.234,5\nMar;\nApr;n/a\nMai;(300)\nJun;−2 %\nJul;12 €\n", encoding="utf-8")
check(tried(lambda: dk.series_from_csv(str(f), "Monat", ["Wert"])[1][0][1]) == [3.5, 1234.5, None, None, -300.0, -2.0, 12.0],
      "a German csv: decimal commas, empty cells as gaps, brackets and minus signs", tried(lambda: dk.series_from_csv(str(f), "Monat", ["Wert"])))
f.write_text("m,v\nJ,\"1,200\"\nF,twelve\n", encoding="utf-8")
check("row 3" in str(tried(lambda: dk.series_from_csv(str(f), "m", ["v"]))), "a word in a value column is an error naming its row, not a zero")
f.write_bytes("月份,金额\n一月,1200\n二月,1350\n".encode("gb18030"))
check(tried(lambda: dk.series_from_csv(str(f), "月份", ["金额"])) == (["一月", "二月"], [("金额", [1200.0, 1350.0])]), "a csv saved by a Chinese Excel")
f.write_bytes("Maßnahme;Kosten\nTafel;12,5\nÜbung;3\n".encode("cp1252"))
check(tried(lambda: dk.series_from_csv(str(f), "Maßnahme", ["Kosten"])) == (["Tafel", "Übung"], [("Kosten", [12.5, 3.0])]), "a csv saved by a German Excel")
src = sc.Source(f, "x") if False else sc._read_source(f)
check(len((src.settle() if hasattr(src, "settle") else src).tables[0]["rows"][1]) == 2, "source_check cuts a semicolon file into its columns")

import openpyxl                                                       # noqa: E402
import datetime                                                       # noqa: E402
wb = openpyxl.Workbook()
ws = wb.active
ws.append(["Tag", "Stück"])
ws.append([datetime.date(2026, 3, 14), 1860])
ws.append([datetime.date(2026, 3, 15), 1905])
wb.save(TMP / "b.xlsx")
rows = sc._read_source(TMP / "b.xlsx").tables[0]["rows"]
check("2026-03-14" in [str(c) for r in rows for c in r], "a date cell is a date, not a count of days", rows)
with zipfile.ZipFile(TMP / "b.xlsx") as zi, zipfile.ZipFile(TMP / "c.xlsx", "w") as zo:
    for n in zi.namelist():
        d = zi.read(n)
        zo.writestr(n, re.sub(rb'<dimension ref="[^"]*"', b'<dimension ref="A1"', d) if n.endswith("sheet1.xml") else d)
check("1905" in quiet(ingest.sheet, str(TMP / "c.xlsx"))[1], "a sheet whose file states the wrong size is read whole")

# ---- Word: what the reader of the document sees
import docx                                                           # noqa: E402
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
d = docx.Document()
d.add_heading("Budget", 1)
d.add_paragraph("KEEP")
t = d.add_table(3, 2)
t.cell(0, 0).text, t.cell(0, 1).text = "Bezirk", "Aufzüge"
t.cell(1, 0).merge(t.cell(2, 0)).text = "Ost"
t.cell(1, 1).text, t.cell(2, 1).text = "3,5", "4,5"
d.save(TMP / "a.docx")
body = ('<w:p xmlns:w="{0}"><w:r><w:t xml:space="preserve">The budget is </w:t></w:r><w:ins w:id="1" w:author="a"><w:r><w:t>1,860</w:t></w:r></w:ins>'
        '<w:del w:id="2" w:author="a"><w:r><w:delText>900</w:delText></w:r></w:del><w:r><w:t xml:space="preserve"> lifts</w:t></w:r></w:p>'
        '<w:sdt xmlns:w="{0}"><w:sdtContent><w:p><w:r><w:t>Deadline: 30 June</w:t></w:r></w:p></w:sdtContent></w:sdt>').format(W).encode()
with zipfile.ZipFile(TMP / "a.docx") as zi, zipfile.ZipFile(TMP / "b.docx", "w") as zo:
    for n in zi.namelist():
        x = zi.read(n)
        zo.writestr(n, re.sub(rb"<w:p>(?:(?!</w:p>).)*KEEP.*?</w:p>", body, x, flags=re.S) if n == "word/document.xml" else x)
out = quiet(ingest.doctext, str(TMP / "b.docx"))[1]
check("The budget is 1,860 lifts" in out and "900" not in out, "a tracked insertion is read and a tracked deletion is not", out)
check("Deadline: 30 June" in out and "## Budget" in out, "a content control and a heading are read", out)
lines = [t_ for _w, t_ in sc._read_source(TMP / "b.docx").lines]
check(any("1,860 lifts" in x for x in lines) and any("30 June" in x for x in lines), "source_check reads the same words", lines)
check(any(x.replace(" ", "").startswith("Ost|4") for x in lines), "a name merged over two rows names both", lines)

# ---- a source line names its source in any language, and a German figure traces
prs = dk.blank_deck(13.333, 7.5)
s = dk.add_slide(prs)
dk.text(s, 1, 1, 10, 0.6, [[("Stillstand sinkt von 21,2 auf 15,0 Stunden, Ausschuss 3,0 %", 20, dk.DEEP, False, False)]])
dk.text(s, 1, 6, 10, 0.4, [[("Quelle: Werksbericht 2025, Seite 14", 11, dk.DEEP, False, False)]])
prs.save(TMP / "de.pptx")
toks = [q[1] for q in sc.deck_numbers(TMP / "de.pptx")]
check(toks == ["21,2", "15,0", "3,0%"], "a German slide states three figures, written as it writes them, and its source line none", toks)
check(all(lint_deck._SRC_PHRASE.search(q) for q in ("Quelle: X", "Fuente: X", "Źródło: X", "Источник: X", "来源：X", "Source: X")),
      "lint knows a source line in the deck's language")

# ---- charts
prs = dk.blank_deck(13.333, 7.5)


def chart(vals, kind="column", cats=None, h=4, **kw):
    cats = cats or [chr(65 + i) for i in range(len(vals))]
    return quiet(dk.native_chart, dk.add_slide(prs), 1, 1, 8, h, cats, [("s", vals)], kind=kind, **kw)[0]


for kw in ({}, {"emphasize": 1}, {"kind": "bar"}):
    ch = chart([12, -8, 5], **kw)
    els = ch._chartSpace.xpath(".//c:ser") + ch._chartSpace.xpath(".//c:dPt")
    flags = [[c.get("val") for c in e.findall(qn("c:invertIfNegative"))] for e in els]
    check(all(q == ["0"] for q in flags), "a loss keeps its colour {}".format(kw or ""), flags)
    check([e.get("val") for e in ch._chartSpace.xpath(".//c:catAx/c:tickLblPos")] == ["low"], "its names stand under the plot {}".format(kw or ""))
check(tried(lambda: chart([82, 90, None, 86]).value_axis.minimum_scale) == 0, "a gap in the data does not lose the zero baseline")
check(chart([1, 5, 2], kind="line")._chartSpace.xpath(".//c:smooth[@val='1']") == [], "a line goes from reading to reading")
ch = quiet(dk.native_pareto, dk.add_slide(prs), 1, 1, 8, 4, [("A", 210), ("B", 198), ("C", 190)])[0]
mins = [[m.get("val") for m in ax.xpath("./c:scaling/c:min")] for ax in ch._chartSpace.xpath(".//c:valAx")]
check(len(mins) == 2 and all(m and float(m[0]) == 0 for m in mins), "a pareto counts from zero on both axes", mins)
ch = quiet(dk.native_donut, dk.add_slide(prs), 1, 1, 4, 4, [(c, 5) for c in "ABCDEFGHIJ"])[0]
fills = [str(p.format.fill.fore_color.rgb) for p in list(ch.series[0].points)]
check(len(set(fills)) == 10, "ten shares, ten colours", fills)
ch = quiet(dk.native_bubble, dk.add_slide(prs), 1, 1, 4, 4, [(1, 2, 3, "Alpha"), (2, 3, 4)])[0]
check("Alpha" in "".join(t_.text or "" for t_ in ch._chartSpace.iter(qn("a:t"))), "a bubble's name is drawn")
seq = getattr(dk, "is_sequence", lambda c: "missing")
for cats, want in (([str(y) for y in range(2001, 2020)], True), (["{:02d}:00".format(h) for h in range(20)], True), (["Epoch {}".format(i) for i in range(20)], True),
                   (["{} 2024".format(m) for m in ("Jan", "Feb", "Mar", "Apr")], True), (["2024年{}月".format(i) for i in range(1, 13)], True), (["Q1 2024", "Q2 2024", "Q3 2024"], True),
                   (["iPhone 12", "iPhone 13 Pro", "iPhone SE 3", "Pixel 8"], False), (["Model 3", "Model 7", "Model 8"], False), (["B12", "C4", "K9"], False)):
    check(seq(cats) is want, "{} {} be thinned".format(cats[:3], "may" if want else "may not"), seq(cats))
ch = chart(list(range(1, 41)), kind="bar", cats=["Site " + chr(65 + i % 26) * 3 for i in range(40)])
check([e.get("val") for e in ch._chartSpace.xpath(".//c:tickLblSkip")] == ["1"], "forty bars keep forty names")
was, dk.LANG = dk.LANG, "de-DE"
ch = tried(lambda: chart([3.5, 4.25], value_labels=True))
dk.LANG = was
fmt = [] if isinstance(ch, str) else [e.get("formatCode") for e in ch._chartSpace.xpath(".//c:ser/c:dLbls/c:numFmt")]
check(fmt == ["[$-407]#,##0.00"], "a German chart writes 3,50 on its bars", ch if isinstance(ch, str) else fmt)
check(dc._numlabel(1250000) == "1.25M" and dc._numlabel(3.5) == "3.5", "no figure is written 1.25e+06", dc._numlabel(1250000))
s = dk.add_slide(prs)
quiet(dk.sankey, s, 0.6, 1.2, 11.0, 4.0, [("a", "b", 1.5), ("a", "c", 2.25)])
said = " ".join(q.text_frame.text for q in s.shapes if q.has_text_frame)
check("1.5" in said and "2.25" in said, "a flow of 1.5 is not labelled 2", said)

# ---- what the text says against the tables, and against itself
check([dv.dot_notation(x, True) for x in ("3,5, 4,2 und 5,1", "geliefert 2.310, storniert 0,5.", "3,4,5")] == ["3.5, 4.2 und 5.1", "geliefert 2,310, storniert 0.5.", "3,4,5"],
      "a comma or full stop of the sentence may follow a number", [dv.dot_notation(x, True) for x in ("3,5, 4,2", "2.310, x")])
(TMP / "groups.csv").write_text("Werk;Bestellt;Quote\nNord;1.200;1.234\nSüd;800;1.500\nWest;450;2.125\n", encoding="utf-8")
got = tried(lambda: dk.series_from_csv(str(TMP / "groups.csv"), "Werk", ["Bestellt"]))
check(got == (["Nord", "Süd", "West"], [("Bestellt", [1200.0, 800.0, 450.0])]), "1.200 above 800 is twelve hundred", got)
(TMP / "dots.csv").write_text("Run,Dose,Loss\n1,1.234,0.512\n2,1.500,0.498\n3,2.125,0.471\n", encoding="utf-8")
got = tried(lambda: dk.series_from_csv(str(TMP / "dots.csv"), "Run", ["Dose", "Loss"]))
check(got == (["1", "2", "3"], [("Dose", [1.234, 1.5, 2.125]), ("Loss", [0.512, 0.498, 0.471])]), "a column of three decimals stays that", got)
(TMP / "mixed.csv").write_text("Run,Dose,Beds\n1,1.234,450\n2,2.125,300\n", encoding="utf-8")
got = tried(lambda: dk.series_from_csv(str(TMP / "mixed.csv"), "Run", ["Dose", "Beds"]))
check(got == (["1", "2"], [("Dose", [1.234, 2.125]), ("Beds", [450.0, 300.0])]), "one column does not decide for another that differs", got)


def told(name, table, text):
    d = TMP / ("told-" + name)
    d.mkdir()
    (d / "t.csv").write_text(table, encoding="utf-8")
    (d / "n.txt").write_text(text, encoding="utf-8")
    got = tried(lambda: sc.material([str(d / "t.csv"), str(d / "n.txt")]))
    return got if isinstance(got, str) else [(f["kind"], f["detail"].split(",")[0]) for f in got["findings"]]


DE = "Werk;Bestellt;Geliefert;Storniert\nNord;1.200;1.100;35\nSüd;800;760;12\nWest;450;400;21\n"
check(told("de", DE, "Bestellt wurden 2.450 Teile, geliefert 2.310, storniert 68.") == [("text-vs-table", "the text says 2.310")],
      "German: 2.310 delivered in the text, 2.260 in the table", told("de2", DE, "Bestellt wurden 2.450 Teile, geliefert 2.310, storniert 68."))
EN_T = "Site,Visits,Referred,Admitted\nA,300,40,12\nB,210,35,9\nTotal,510,75,21\n"
prs2 = dk.blank_deck(13.333, 7.5)
dk.text(dk.add_slide(prs2), 1, 1, 10, 1, [[("Bestellt wurden 2.450 Teile", 24, dk.DEEP, True, False)]])
prs2.save(str(TMP / "de-deck.pptx"))
got = tried(lambda: sc.trace(str(TMP / "de-deck.pptx"), [str(TMP / "told-de" / "n.txt"), str(TMP / "told-de" / "t.csv")]))
check(not isinstance(got, str) and not got["untraced"] and got["traced"], "and a slide that says 2.450 traces to it", got if isinstance(got, str) else got["untraced"])
check(told("en", EN_T, "There were 510 visits, of which 75 were referred and 24 admitted.") == [("text-vs-table", "the text says 24")], "English: 24 admitted against 21")
check(told("ok", EN_T, "There were 510 visits, 75 referred and 21 admitted. In March 24 were admitted.") == [], "a figure that agrees, or another scope beside it, is no finding")
check(told("far", EN_T, "Site A alone admitted 12. The ward has 30 beds.") == [], "a line that states no totals is not compared")
check(told("sh", EN_T, "Die Kosten verteilen sich auf Personal 52 %, Energie 31 % und Miete 14 %.") == [("share-not-100", "the shares it lists add up to 97%")], "shares in a sentence that miss 100 %")
check(told("shok", EN_T, "The budget split is staff 33%, energy 33% and rent 33%. Satisfaction was 81%, 74% and 90%.") == [], "rounded thirds and three separate results are fine")

# ---- a table ends where it says
s = dk.add_slide(prs)
long_rows = [["Maßnahme", "Kosten", "Verantwortung"],
             ["Verlegung der Tafel an Linie 2 näher zur Umkleide, damit alle sie sehen", "12.000 EUR", "Betriebsleitung und Instandhaltung"],
             ["Schulung aller Beschäftigten der Linien 3 und 4", "0 EUR", "Personalabteilung"]]
bottom = dk.table(s, 0.5, 0.5, 5.5, long_rows)
tb = s.shapes[-1].table
check(abs(bottom - 0.5 - sum(r.height for r in tb.rows) / 914400) < 0.01 and bottom - 0.5 > 3 * 0.34 + 0.2, "a wrapped row is taller, and the returned bottom knows", bottom)
check(tried(lambda: abs(dk.measure_table(long_rows, w=5.5) - (bottom - 0.5)) < 0.01) is True, "measure_table(w=) says so beforehand")
widths = [c.width / 914400 for c in tb.columns]
check(all(dk._natural_width_in([(w_, i_ == 0)], 13, None) + 14 / 72 <= widths[j] for i_, r in enumerate(long_rows) for j, c in enumerate(r) for w_ in c.split()),
      "no column is narrower than its longest word", widths)
check(abs(dk.table(s, 0.5, 4, 6, [["a", "b"], ["1", "2"]]) - 4.68) < 1e-6, "a table of short cells is as it was")

# ---- the direction of a change
for d_, arrow in (("-12%", "▼"), ("−12%", "▼"), ("–3 pts", "▼"), ("(4)", "▼"), ("+3.2pp", "▲"), ("3%", "▲"), ("0 %", ""), ("+0.0", ""), ("▼ 5", "▼")):
    s = dk.add_slide(prs)
    dk.scorecard(s, 1, 1, 3, 2.4, "Cost", "61.8", delta=d_, good_up=False)
    got = "".join(ch_ for q in s.shapes if q.has_text_frame for ch_ in q.text_frame.text if ch_ in "▲▼")
    check(got == arrow, "{!r} is drawn {!r}".format(d_, arrow), got)

# ---- a phone photo stands upright
im = Image.new("RGB", (600, 300), "#88AACC")
im.paste("#D03030", (0, 0, 600, 60))
ex = im.getexif()
ex[0x0112] = 6
im.rotate(90, expand=True).save(TMP / "p.jpg", exif=ex)
pic = dk.picture(dk.add_slide(prs), str(TMP / "p.jpg"), 1, 1, 5, 4)
got = Image.open(io.BytesIO(pic.image.blob)).convert("RGB")
check(got.size[0] > got.size[1] and got.getpixel((got.size[0] // 2, 5))[0] > 180 and pic.width > pic.height, "the photo's top edge is up", (got.size, pic.width > pic.height))

# ---- a chart put together from rectangles
prs = dk.blank_deck(13.333, 7.5)
s = dk.add_slide(prs)
for i, (n_, v) in enumerate((("Nord", 94), ("Süd", 81), ("West", 57), ("Ost", 68))):
    dk.text(s, 0.5, 1 + i, 2, 0.5, [[(n_, 16, dk.DEEP, False, False)]])
    dk.box(s, 3, 1 + i, v / 94 * 6, 0.5, fill=dk.BLUE)
    dk.text(s, 9.4, 1 + i, 1.5, 0.5, [[("{} %".format(v), 16, dk.DEEP, True, False)]])
s = dk.add_slide(prs)                                                 # what is no chart: cards, a kit progress row, a native one
for i in range(4):
    dk.box(s, 0.5 + 3 * i, 1, 2.6, 2, fill=dk.LIGHT)
    dk.text(s, 0.6 + 3 * i, 1.2, 2.4, 0.5, [[("Step {}".format(i + 1), 16, dk.DEEP, True, False)]])
s = dk.add_slide(prs)
for i, v in enumerate((0.94, 0.61, 0.35)):
    dk.meter_bar(s, 1, 1 + i, 6, v, value="{:.0f}%".format(100 * v))
quiet(dk.native_chart, s, 1, 4, 8, 3, ["a", "b", "c"], [("s", [1, 2, 3])], kind="bar", value_labels=True) if "value_labels" in dk.native_chart.__kwdefaults__ else None
found = ca.drawn_charts(prs) if hasattr(ca, "drawn_charts") else []
check([(q["slide"], q["kind"], q["names"], q["values"]) for q in found] == [(1, "bar", ["Nord", "Süd", "West", "Ost"], [94.0, 81.0, 57.0, 68.0])],
      "four drawn bars are recognised as a chart; cards, progress rows and native charts are not", found)

print("\n{} passed, {} failed".format(len(PASS), len(FAIL)))
sys.exit(1 if FAIL else 0)
