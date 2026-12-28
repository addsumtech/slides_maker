"""Where a Chinese or Japanese title may be broken: at its WORDS, not after any character.

A Chinese line may break between any two characters, so every title that wrapped was broken wherever the measure ended or
the lines came out even: "海水涨到三 / 米的那一夜" cut a number from its unit on fourteen of the thirty visual languages
(2026-12-24). Nothing knew where the words are. The system's own ICU library does (macOS, Windows 10+ and Linux all carry
one); without it the grammar rules below still hold: a number keeps its unit, a line never starts with a particle.
"""
import ctypes
import ctypes.util
import re
import sys
from functools import lru_cache

_PARTICLE = frozenset("的了着过们吗呢吧啊得地之者性化儿々はがをにでとものへやかよね")       # may not start a line
_TIED = frozenset("，。、；：！？…—）》」』】”’％℃·•｜|,;:!?)")                                 # stays with what it follows
_HOLDS = frozenset("一不第最很更太把被从向对在到与和或及是有让给为将用以每各这那如跟比")        # may not end one
_AFTER = frozenset("内上下里后前中外间时"                                                        # belongs to the word before it
                   "馆院厅室站厂店园区局署部组会人员师车端器体库线链书率量额度价费型类版级期")               # a noun's ending: ICU knows 图书, not 图书馆
_DIGIT = frozenset("0123456789０１２３４５６７８９〇零一二三四五六七八九十百千万亿两半几.")
_CLAUSE = frozenset("，。、；：！？…—, ;:!?")


@lru_cache(1)
def _icu():
    """(library, symbol suffix) or None."""
    try:
        if sys.platform == "darwin":
            return ctypes.CDLL("/usr/lib/libicucore.A.dylib"), ""
        if sys.platform.startswith("win"):
            return ctypes.CDLL("icu"), ""
        name = ctypes.util.find_library("icuuc")
        lib = ctypes.CDLL(name)
        for suffix in ("_" + re.sub(r"\D", "", name.split(".so")[-1]), ""):
            if hasattr(lib, "ubrk_open" + suffix):
                return lib, suffix
    except (OSError, TypeError, AttributeError):
        pass
    return None


@lru_cache(512)
def word_starts(text):
    """The offsets at which a word of `text` starts, or None where this machine has no ICU."""
    found = _icu()
    if not found or not text:
        return None
    lib, sfx = found
    try:
        openit, nextit, closeit = (getattr(lib, n + sfx) for n in ("ubrk_open", "ubrk_next", "ubrk_close"))
        openit.restype, nextit.argtypes, closeit.argtypes = ctypes.c_void_p, [ctypes.c_void_p], [ctypes.c_void_p]
        openit.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(ctypes.c_int)]
        raw, status = text.encode("utf-16-" + ("le" if sys.byteorder == "little" else "be")), ctypes.c_int(0)
        it = openit(1, b"ja" if re.search("[\u3040-\u30ff]", text) else b"zh", raw, len(raw) // 2, ctypes.byref(status))
        if not it or status.value > 0:
            return None
        units, at = set(), nextit(it)
        while at != -1:
            units.add(at)
            at = nextit(it)
        closeit(it)
    except (AttributeError, OSError, ValueError):
        return None
    out, u = {0}, 0
    for i, ch in enumerate(text):                               # UTF-16 units back to characters
        if u in units:
            out.add(i)
        u += 2 if ord(ch) > 0xFFFF else 1
    return frozenset(out)


def cut_cost(text, i):
    """How bad is a line break before text[i]? 0 after a clause mark, under 1 between phrases, 2 and up is a fault:
    a word cut in two, a number without its unit, a particle at the start of a line."""
    before, after = text[:i].rstrip(), text[i:].lstrip()
    if not before or not after:
        return 0.0
    a, b = before[-1], after[0]
    if ord(a) <= 0x2E7F and ord(b) <= 0x2E7F and not text[i - 1:i].isspace():
        return 9.0                                              # inside a Latin word or a number
    if b in _TIED:
        return 3.0
    if a in _CLAUSE or a in "·•｜|":
        return 0.0
    if b in _PARTICLE or (a in _DIGIT and b not in _CLAUSE and not b.isspace() and text[i - 1:i] != " "):
        return 3.0
    starts = word_starts(text)
    if starts is not None and i not in starts and ord(a) > 0x2E7F and ord(b) > 0x2E7F:
        return 2.0
    if a in "的了着":
        return 0.2
    if starts is not None and i - 1 in starts and (i + 1 in starts or i + 1 == len(text)):
        return 1.3                                              # two loose characters: likely one word ICU does not know
    if b in _AFTER and (starts is None or i + 1 in starts):
        return 1.2
    return 1.0 if a in _HOLDS else 0.5


def faulty(lines):
    """Does a break between these lines cut a word, or a number from its unit, or start a line with a particle?"""
    text, at = "".join(lines), 0
    for ln in lines[:-1]:
        at += len(ln)
        if cut_cost(text, at) >= 2.0:
            return True
    return False


def stub(lines, last=False):
    """Is one line under half its even share (工单量、 alone over sixteen characters)? A last line that is a clause of its own
    (…的地方， / 而不是随手扔掉) is not one, unless `last`; the end of a list, or one or two characters, is."""
    short = 0.5 * sum(map(len, lines)) / len(lines)
    own = not last and len(lines[-1]) > 2 and not lines[-2].rstrip().endswith("、")
    return any(len(ln) < short for ln in (lines[:-1] if own else lines))


def choose(text, n, width, limit, least=3):
    """`text` in exactly n lines, broken at its words and as even as they go, each at most `limit` wide by
    `width(piece)`; None when no such lines exist or one would hold fewer than `least` characters."""
    size, best, seen = len(text), {}, {}

    def wide(i, j):
        if (i, j) not in seen:
            seen[(i, j)] = width(text[i:j].strip())
        return seen[(i, j)]
    whole = max(wide(0, size), 1e-6)

    def uneven(i, j):
        """How far a line is from its even share; a stub (工单量、 over a line four times as long) costs as much as a phrase cut."""
        share = wide(i, j) / whole * n
        return abs(share - 1.0) / n + (0.6 if share < 0.5 else 0.0)

    def solve(i, left):
        if (i, left) not in best:
            out = None
            if left == 1:
                if size - i >= least and wide(i, size) <= limit:
                    out = (uneven(i, size), [size])
            else:
                for j in range(i + least, size):
                    c = cut_cost(text, j)
                    if c >= 2.0:
                        continue
                    if wide(i, j) > limit:
                        break
                    rest = solve(j, left - 1) if c < 2.0 else None
                    if rest is not None:
                        c += uneven(i, j) + rest[0]
                        if out is None or c < out[0]:
                            out = (c, [j] + rest[1])
            best[(i, left)] = out
        return best[(i, left)]
    got = solve(0, n)
    if got is None:
        return None
    ends = got[1]
    return [text[a:b].strip() for a, b in zip([0] + ends, ends)]


def fit(text, w, size, face, ea=None, bold=False):
    """The lines a heading is set in at `size` points in `w` inches: one if it fits, else as few as hold it, broken between
    words and as even as they go. Set each as its own paragraph (or join them with a line break) in a box a little wider
    than `w`. A caller's own line breaks are kept."""
    import deckkit as dk
    import display_type as dt
    if "\n" in text:
        return [ln for part in text.split("\n") for ln in fit(part, w, size, face, ea, bold)]

    def width(s):
        return dt.line_width(s, size, face, ea or dk.EAFONT, bold)
    whole = width(text)
    if whole <= w or not text.strip():
        return [text]
    for n in range(max(2, int(-(-whole // w))), 7):
        got = choose(text, n, width, 0.98 * w, 2)
        if got:
            return got
    return [text]
