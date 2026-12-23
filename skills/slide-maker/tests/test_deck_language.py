#!/usr/bin/env python3
"""A deck saves tagged with its own language, a French deck keeps its marks off the line start, a Japanese deck in a
Chinese face is named, and the interview asks in seven languages.

Measured 2026-12-04: every run inherited `en-US` from python-pptx's stock parts, so PowerPoint proofed French,
Spanish, Japanese and Korean decks as English; a Japanese deck set in Hiragino Sans GB (Chinese) rendered its kana
low and small with no finding; the interview questions existed in English and Chinese only."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import io, re, sys, contextlib, subprocess, tempfile, zipfile, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
warnings.simplefilter("ignore")
fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


import deckkit as dk
import deck_gates as dg
from pptx import Presentation

td = Path(tempfile.mkdtemp())
INK = dk.RGBColor(0x22, 0x22, 0x22)


def deck(lines, ea=None, lang=None, face=None):
    dk.EAFONT, dk.LANG = ea, lang
    prs = dk.blank_deck(13.333, 7.5)
    s = dk.add_slide(prs)
    for i, t in enumerate(lines):
        run = (t, 18, INK, False, False) + ((face,) if face else ())
        dk.text(s, 0.8, 0.6 + i * 0.9, 11, 0.8, [[run]])
    return prs


def langs(path):
    z = zipfile.ZipFile(str(path))
    out = {}
    for n in z.namelist():
        if n.endswith(".xml"):
            for v in re.findall(r'lang="([^"]+)"', z.read(n).decode("utf-8", "ignore")):
                out[v] = out.get(v, 0) + 1
    return out, z.read("ppt/slides/slide1.xml").decode("utf-8")


# 1. what the text reads as
for text, want in (("Tres razones para abrir una cafetería: los viajeros pasan y el precio es muy bajo con su equipo", "es-ES"),
                   ("Nous prévoyons six mois avant l'ouverture et les travaux avancent avec le recrutement dans la ville", "fr-FR"),
                   ("Prevemos seis meses até à abertura e as obras avançam com a equipa em paralelo, não há atrasos na obra", "pt-BR"),
                   ("新しいカフェを駅前に開く三つの理由", "ja-JP"), ("역 앞에 새 카페를 여는 세 가지 이유 출근하는 사람들이", "ko-KR"),
                   ("营收同比增长百分之四十，新客户贡献过半，下一步要做两项决定并确认预算", "zh-CN"),
                   ("這個季度我們的營收成長，新客戶貢獻過半，下一步還要對兩項決定進行確認與開會", "zh-TW"),
                   ("Our Tokyo office (東京オフィス) opened and the team will grow; this is the plan we are following with our partners.", "en-US"),
                   ("Q3 review", None)):
    check(dk._detect_lang(text) == want, "detect {!r}: {} != {}".format(text[:30], dk._detect_lang(text), want))

# 2. a French deck: every run tagged, the stock en-US gone everywhere, non-breaking spaces before the marks
fr = deck(["Nous ouvrirons le café ; les travaux avancent avec le recrutement dans la ville",
           "Pourquoi maintenant ? Parce que « la gare » est pleine et nous sommes prêts pour les travaux",
           "print(a : b)"])
code_run = list(fr.slides[0].shapes)[-1].text_frame.paragraphs[0].runs[0]
dk.set_font(code_run, 12, INK, font=dk.MONO)                        # a code line keeps its spaces
p = td / "fr.pptx"; fr.save(str(p))
got, sl = langs(p)
check(set(got) == {"fr-FR"}, "every lang in a French deck is fr-FR: {}".format(got))
check("café ;" in sl and "maintenant ?" in sl and "« la gare »" in sl,
      "French marks get a non-breaking space before ; ? » and after «")
check("print(a : b)" in sl, "a MONO run keeps its spaces")
fr.save(str(p))
check(langs(p)[1] == sl, "a second save changes nothing")

# 3. an English deck is byte-identical to a save without the language pass
en = deck(["The plan for the next quarter is to open two stores and hire the team we need for them"])
a = td / "en.pptx"; en.save(str(a))
en2 = deck(["The plan for the next quarter is to open two stores and hire the team we need for them"])
dk._deck_titles(en2); dk._deck_glue(en2); dk._deck_theme(en2); b = td / "en-raw.pptx"; type(en2).save(en2, str(b))
za, zb = zipfile.ZipFile(str(a)), zipfile.ZipFile(str(b))
check(all(za.read(n) == zb.read(n) for n in za.namelist() if not n.startswith("docProps")),
      "an English deck is left byte-identical")

# 4. LANG wins over detection; an explicit run tag stays
de = deck(["Der Plan für das nächste Quartal"], lang="de-DE")
r0 = list(de.slides[0].shapes)[0].text_frame.paragraphs[0].runs[0]
r0._r.get_or_add_rPr().set("lang", "en-GB")
p = td / "de.pptx"; de.save(str(p)); got, sl = langs(p)
check(got.get("de-DE") and "en-US" not in got and 'lang="en-GB"' in sl,
      "LANG tags the deck and an explicit run tag stays: {}".format(got))
dk.LANG = None

# 5. a template deck is tagged too, and keeps its own theme
tpl = td / "tpl.pptx"; Presentation().save(str(tpl))
t = dk.open_template(str(tpl)); s = dk.add_slide(t)
dk.text(s, 1, 1, 8, 1, [[("Les travaux avancent avec le recrutement et nous ouvrirons dans la ville", 18, INK, False, False)]])
p = td / "tpl-fr.pptx"; t.save(str(p)); got, _ = langs(p)
check(set(got) == {"fr-FR"}, "a template deck is tagged fr-FR: {}".format(got))
check('name="Office Theme"' in zipfile.ZipFile(str(p)).read("ppt/theme/theme1.xml").decode(), "the template keeps its theme")

# 6. a Japanese deck: tagged ja-JP, the theme's Japanese slot carries the deck's face; a Chinese face is named
ja = deck(["新しいカフェを駅前に開く三つの理由", "開店までの準備期間は約六か月を見込んでいます"], ea="Hiragino Sans")
p = td / "ja.pptx"; ja.save(str(p)); got, _ = langs(p)
check(set(got) == {"ja-JP"}, "a Japanese deck is tagged ja-JP: {}".format(got))
check('script="Jpan" typeface="Hiragino Sans"' in zipfile.ZipFile(str(p)).read("ppt/theme/theme1.xml").decode(),
      "the theme's Jpan slot is the deck's East-Asian face")


def codes(prs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        dk.lint_layout(prs)
    return buf.getvalue()


check("JA_IN_CHINESE_FACE" not in codes(ja), "a Japanese face on a Japanese deck is not named")
check("JA_IN_CHINESE_FACE" in codes(deck(["新しいカフェを駅前に開く三つの理由"], ea="Hiragino Sans GB")),
      "Japanese in Hiragino Sans GB is named")
check("JA_IN_CHINESE_FACE" not in codes(deck(["营收同比增长百分之四十"], ea="Hiragino Sans GB")),
      "Chinese in a Chinese face is not named")
dk.EAFONT = None

# 7. the interview asks in seven languages, the same four axes in each
check(set(dg.INTERVIEW_QUESTIONS) == {"en", "zh", "ja", "ko", "es", "pt", "fr", "ru", "ar"}, "interview languages")
check(all([a for a, _ in q] == list(dg.INTERVIEW_AXES) for q in dg.INTERVIEW_QUESTIONS.values()),
      "every language asks the four axes in order")
out = subprocess.run([sys.executable, str(ROOT / "scripts" / "deck_gates.py"), "interview", str(td / "iv"), "--lang",
                      "ja", "--ask"], capture_output=True, text=True).stdout
check("スライドは何語にしますか" in out, "--lang ja prints the Japanese questions")

# 8. more scripts are read: Cyrillic, Arabic, Hebrew, Devanagari, Thai, Greek; Vietnamese and German among Latin
for text, want in (("До открытия нужно около шести месяцев подготовки и набора персонала", "ru-RU"),
                   ("До відкриття потрібно близько шести місяців підготовки і навчання персоналу", "uk-UA"),
                   ("نتوقع نحو ستة أشهر من التحضير قبل الافتتاح", "ar-SA"),
                   ("ما پیش‌بینی می‌کنیم که آماده‌سازی شش ماه طول بکشد و گروه", "fa-IR"),
                   ("אנחנו צופים כשישה חודשי הכנה לפני הפתיחה", "he-IL"),
                   ("खुलने से पहले लगभग छह महीने की तैयारी चाहिए", "hi-IN"),
                   ("เราคาดว่าจะใช้เวลาเตรียมการประมาณหกเดือนก่อนเปิดร้าน", "th-TH"),
                   ("Αναμένουμε περίπου έξι μήνες προετοιμασίας πριν από το άνοιγμα", "el-GR"),
                   ("Chúng tôi dự kiến cần khoảng sáu tháng chuẩn bị trước khi khai trương", "vi-VN"),
                   ("Bis zur Eröffnung rechnen wir mit etwa sechs Monaten und die Vorbereitung ist nicht fertig, aber wir "
                    "sind auf dem Weg", "de-DE"),
                   ("The loss uses α and β with the learning rate η; this is the setting we use for our runs and the "
                    "results are stable", "en-US")):
    check(dk._detect_lang(text) == want, "detect {!r}: {} != {}".format(text[:30], dk._detect_lang(text), want))

# 9. an Arabic deck: right-to-left paragraphs, right-aligned, bullet markers on the right; a left-to-right line stays
AR = "نتوقع نحو ستة أشهر من التحضير قبل الافتتاح"
dk.CSFONT = "Geeza Pro"
ar = deck([AR, "Q3 revenue grew in every region we serve"])
dk.bullet(ar.slides[0], 0.8, 3.0, 6.0, [("الموقع", " يمر المسافرون دون انقطاع")])
p = td / "ar.pptx"; ar.save(str(p)); got, sl = langs(p)
paras = re.findall(r"<a:p>(.*?)</a:p>", sl, re.S)
rtl = [x for x in paras if 'rtl="1"' in x]
check(set(got) == {"ar-SA"}, "an Arabic deck is tagged ar-SA: {}".format(got))
check(len(rtl) == 2 and all('algn="r"' in x for x in rtl), "the Arabic lines read right to left, right-aligned")
check(not any('rtl="1"' in x for x in paras if "Q3 revenue" in x), "a Latin line in it stays left to right")
q = Presentation(str(p)); shp = list(q.slides[0].shapes)
mk, tx = shp[-2], shp[-1]                                      # the bullet's marker, then its text
check(mk.left > tx.left + tx.width - 914400 * 0.2, "an Arabic bullet's marker sits at the right of its text")
check('<a:cs typeface="Geeza Pro"/>' in sl, "CSFONT reaches the runs as <a:cs>")
check('script="Arab" typeface="Geeza Pro"' in zipfile.ZipFile(str(p)).read("ppt/theme/theme1.xml").decode(),
      "the theme's Arabic slot is the deck's complex-script face")
check("CS_NO_FONT" not in codes(ar), "an Arabic deck with CSFONT is not named")
dk.CSFONT = None
check("CS_NO_FONT" in codes(deck([AR])), "Arabic with no complex-script face is named")
check("CS_NO_FONT" not in codes(deck(["До открытия нужно около шести месяцев"])), "Cyrillic needs no complex-script face")

# 10. a left-to-right bullet is unchanged
lt = dk.blank_deck(13.333, 7.5); s = dk.add_slide(lt)
dk.bullet(s, 0.8, 1.0, 6.0, [("Lead", " the rest of the line")])
m2, t2 = list(s.shapes)
check(abs(m2.left - 914400 * 0.8) < 10 and t2.left > m2.left, "a left-to-right bullet keeps its marker on the left")


# 11. words with a mark in them (° “ ” —) and no East-Asian text beside them name their own face in the East-Asian slot too: PowerPoint may set
# ° “ ” — in that slot's face, where they are a full em wide; seven rows of temperatures broke in two and pushed a table
# over the foot of its page (2026-12-23)
def ea_of(path, words):
    x = zipfile.ZipFile(str(path)).read("ppt/slides/slide1.xml").decode("utf-8")
    m = [r for r in re.findall(r"<a:r>.*?</a:r>", x, re.S) if words in r]
    assert m, words
    return re.search(r'<a:ea typeface="([^"]+)"', m[0]).group(1), re.search(r'<a:latin typeface="([^"]+)"', m[0]).group(1)


TEMP, QUOTE = "15 to 25 °F (−9 to −4 °C)", "He called it “the best” — of all of them, and we agree with him on that"
ZH, EA_ = "营收同比增长百分之四十，新客户贡献过半，下一步要做两项决定并确认预算", "Hiragino Sans GB"
en = deck([TEMP, QUOTE, "Our Tokyo office, 東京オフィス", "Three stars ★ in the guide"], ea=EA_)
dk.table(en.slides[0], 0.8, 5.0, 8, [["Day", "Cold"], ["Monday", "5 to 20 °F"]], col_w=[2, 3])
p = td / "marks.pptx"; en.save(str(p))
for w in (TEMP, QUOTE, "5 to 20 °F"):
    e_, l_ = ea_of(p, w)
    check(e_ == l_, "Latin run {!r} keeps its own face in the East-Asian slot: {} / {}".format(w[:20], e_, l_))
check(ea_of(p, "東京")[0] == EA_, "a run with East-Asian text keeps the East-Asian face")
check(ea_of(p, "★")[0] == EA_, "a symbol the Latin face may lack keeps the East-Asian face")
check(ea_of(p, "Monday")[0] == EA_, "a run without such a mark is left as it was: Chinese typed into it later finds its face")
zh = deck([ZH, ZH, TEMP, "Q3 2025", "——"], ea=EA_)
dk.text(zh.slides[0], 0.8, 5.6, 11, 0.8, [[("他说的", 18, INK, False, False), ("“GDP” 25 °C", 18, INK, True, False), ("很重要", 18, INK, False, False)]])
p = td / "marks-zh.pptx"; zh.save(str(p))
e_, l_ = ea_of(p, TEMP)
check(e_ == l_, "in a Chinese deck, a paragraph of Latin words and figures is set as it was measured: {} / {}".format(e_, l_))
check(ea_of(p, "GDP")[0] == EA_, "marks inside a Chinese sentence keep the Chinese face")
check(ea_of(p, "——")[0] == EA_ and ea_of(p, "Q3 2025")[0] == EA_, "a Chinese dash on its own, and plain figures, are left as they were")

print("\n".join("FAIL " + f for f in fails) if fails else "", end="")
print("[test_deck_language] {}".format("FAILED: {} problem(s)".format(len(fails)) if fails else "ok"))
sys.exit(1 if fails else 0)
