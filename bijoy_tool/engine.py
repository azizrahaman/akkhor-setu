# -*- coding: utf-8 -*-
"""Bijoy (ANSI / SutonnyMJ) <-> Unicode conversion engine.

Forward  : glyph table  ->  re-ordering (pre-base vowels, reph, phalas, candrabindu, split vowels).
Reverse  : syllable parser -> glyph encoding with conjunct table.
"""
import os, re
from .bijoy_map import BIJOY_TO_UNICODE as M, VARIANTS

CAND = "\u0981"            # ঁ
HAS = "\u09CD"             # ্
ZWNJ, ZWJ = "\u200C", "\u200D"
CONS_CHARS = "কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ\u09DC\u09DD\u09DF\u09CE"
PRE_SIGNS = "িেৈ"
POST_SIGNS = "ািীুূৃৗ"

# ---------------------------------------------------------------- lexicon (used only to resolve ambiguous reph)
_LEX = None
def _load_lexicon():
    global _LEX
    if _LEX is None:
        _LEX = set()
        import sys
        here = os.path.dirname(os.path.abspath(__file__))
        exe_dir = os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv and sys.argv[0] else here
        places = [(here, "words_bn.txt"), (here, "user_words.txt"), (exe_dir, "user_words.txt"), (os.getcwd(), "user_words.txt"),
                  (os.path.expanduser("~"), "user_words.txt")]
        for d, name in places:
            p = os.path.join(d, name)
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    _LEX.update(w.strip() for w in f if w.strip() and not w.startswith("#"))
    return _LEX
def add_user_words(words):
    lex = _load_lexicon(); lex.update(words)

_BIG = None
def _load_english_big():
    global _BIG
    if _BIG is None:
        _BIG = set()
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "english_big.txt")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                _BIG = set(w.strip() for w in f if w.strip())
    return _BIG

_ENG = None
def _load_english():
    global _ENG
    if _ENG is None:
        _ENG = set()
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "english_words.txt")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                _ENG = set(w.strip().lower() for w in f if w.strip())
    return _ENG

# ---------------------------------------------------------------- forward
SEG = "\uE000"            # marks the boundary between two Word text pieces (runs) that belong to the same paragraph

class Tok:
    __slots__ = ("k", "t", "seg")
    def __init__(s, k, t, seg=0): s.k = k; s.t = t; s.seg = seg
    def __repr__(s): return "%s:%s" % (s.k, s.t)

def _tokenize(text, seg0=0):
    out = []; seg = seg0
    for pos, ch in enumerate(text):
        if ch == SEG:
            seg += 1; continue
        if ch in ("\u201C", "\u2013"):                      # u-kar variants when they follow a consonant
            if out and out[-1].k in ("C", "H", "PH"):
                out.append(Tok("POST", "ু", seg)); continue
            out.append(Tok("O", ch, seg)); continue
        if ch == "&":                                         # explicit hasanta: keep only when it joins two consonants
            nxt = M.get(text[pos + 1]) if pos + 1 < len(text) else None
            if out and out[-1].k == "C" and nxt is not None and nxt[0] in ("C", "H"):
                prev = out[-1]
                out[-1] = Tok("H", prev.t + HAS, prev.seg)      # consonant + hasanta: becomes a half-form joined to the next consonant
            continue
        if ch in M:
            k, t = M[ch]; out.append(Tok(k, t, seg))
        else:
            out.append(Tok("O", ch, seg))
    return out

def _reorder(toks, notes=None, defer_at=frozenset()):
    """returns [(segment, text)] ; a syllable that is spread over several runs is emitted in the run of its consonant"""
    res = []; i = 0; n = len(toks); pending = False
    def cluster_end(j):
        k = j
        while k < n and toks[k].k == "H": k += 1
        return k + 1 if (k < n and toks[k].k == "C") else j
    def tail(k):
        phalas = []; posts = []; cand = False; reph = False; defer = False; seen_post = False
        while k < n:
            t = toks[k]
            if t.k == "PH": phalas.append(t.t); k += 1
            elif t.k == "POST":
                if not posts or posts[-1] != t.t: posts.append(t.t)
                seen_post = True; k += 1
            elif t.k == "MARK" and t.t == CAND: cand = True; k += 1
            elif t.k == "REPH":
                nxt = toks[k + 1] if k + 1 < n else None
                if seen_post and nxt is not None and nxt.k in ("C", "H") and nxt.t not in ("র", "\u09CE"):
                    if notes is not None: notes.append(k)
                    if k in defer_at:
                        defer = True; k += 1; break
                reph = True; k += 1
            else: break
        return phalas, posts, cand, reph, k, defer
    while i < n:
        t = toks[i]
        if t.k == "PRE":
            e = cluster_end(i + 1)
            if e == i + 1:
                res.append((t.seg, t.t)); i += 1; continue
            owner = toks[i + 1].seg
            cl = "".join(x.t for x in toks[i + 1:e])
            phalas, posts, cand, reph, k, defer = tail(e)
            if cl == "র" and phalas and phalas[0] == "্য": cl = "র" + ZWJ
            vowel = t.t
            if t.t == "ে" and posts and posts[0] == "া": vowel = "ো"; posts = posts[1:]
            elif t.t == "ে" and posts and posts[0] == "ৗ": vowel = "ৌ"; posts = posts[1:]
            pre = "র্" if (reph or pending) else ""
            res.append((owner, pre + cl + "".join(phalas) + vowel + "".join(posts) + (CAND if cand else "")))
            pending = defer; i = k; continue
        if t.k in ("C", "H"):
            e = cluster_end(i)
            if e == i: res.append((t.seg, t.t)); i += 1; continue
            cl = "".join(x.t for x in toks[i:e])
            phalas, posts, cand, reph, k, defer = tail(e)
            if cl == "র" and phalas and phalas[0] == "্য": cl = "র" + ZWJ
            pre = "র্" if (reph or pending) else ""
            res.append((t.seg, pre + cl + "".join(phalas) + "".join(posts) + (CAND if cand else "")))
            pending = defer; i = k; continue
        if t.k == "V" and t.t == "অ" and i + 1 < n and toks[i + 1].k == "POST" and toks[i + 1].t == "া":
            res.append((t.seg, "আ")); i += 2; continue
        if t.k == "REPH":
            res.append((t.seg, "র্")); i += 1; continue
        if pending: res.append((t.seg, "র্")); pending = False
        res.append((t.seg, t.t)); i += 1
    if pending: res.append((toks[-1].seg if toks else 0, "র্"))
    return res

_BN = re.compile(r"[\u0980-\u09FF\u200c\u200d]+")
def _core(word):
    return "".join(_BN.findall(word))
def _join(pieces): return "".join(t for _, t in pieces)

def _convert_token(tok, seg0=0, report=None):
    toks = _tokenize(tok, seg0)
    notes = []
    best = _reorder(toks, notes)
    if notes:
        lex = _load_lexicon()
        cands = [best]
        uniq = sorted(set(notes))
        if len(uniq) <= 3:
            for mask in range(1, 1 << len(uniq)):
                sel = frozenset(u for b, u in enumerate(uniq) if mask >> b & 1)
                cands.append(_reorder(toks, None, sel))
        pick = best
        if lex and _core(_join(best)) not in lex:
            for c in cands[1:]:
                if _core(_join(c)) in lex: pick = c; break
        if report is not None and not (lex and _core(_join(pick)) in lex):      # only flag when the lexicon could not confirm
            report.append(("ambiguous-reph", tok.replace(SEG, ""), _join(pick), [_join(c) for c in cands if c is not pick][:1]))
        best = pick
    return best

_TOKEN_SPLIT = re.compile(r"(\s+)")
_PUNCT = ".,;:!?()[]{}\"'|-/\\=+%*&#@<>\u2018\u2019\u201C\u201D"
_MODEL = re.compile(r"^[A-Za-z]{0,3}\d+[A-Za-z+]*$")
_SHORT = set("up in on of to by at no is it as an or be we my me he so do go if us the and for".split())
_UPPER = re.compile(r"^[A-Z]{1,4}(/[A-Z]{1,4})*$")

def _is_protected_english(tok):
    eng = _load_english()
    if not eng: return False
    core = tok.strip(_PUNCT)
    return len(core) >= 4 and core.isascii() and core.isalpha() and core.lower() in eng

def bijoy_to_unicode_segments(parts, tidy_spaces=True, protect_english=True, report=None):
    """parts: Bijoy strings of consecutive Word text pieces. Returns one Unicode string per piece.
    Reordering (pre-vowel signs, reph, phalas) works across the piece boundaries."""
    text = SEG.join(parts)
    pieces_in = _TOKEN_SPLIT.split(text)
    toks = [(k, p) for k, p in enumerate(pieces_in) if p and not p.isspace()]
    prot = {}
    if protect_english:
        for k, p in toks:
            c = p.replace(SEG, "")
            prot[k] = _is_protected_english(c)
        order = [k for k, _ in toks]
        changed = True
        while changed:
            changed = False
            for idx, k in enumerate(order):
                if prot[k]: continue
                c = pieces_in[k].replace(SEG, "")
                core = c.strip(_PUNCT)
                nb = [order[idx - 1]] if idx > 0 else []
                if idx + 1 < len(order): nb.append(order[idx + 1])
                near = any(prot[x] for x in nb)
                if near and core and ((core.isascii() and core.isdigit() is False and _MODEL.match(core)) or core.lower() in _SHORT or _UPPER.match(core)):
                    prot[k] = True; changed = True
    out = []; seg = 0
    for k, p in enumerate(pieces_in):
        if not p: continue
        nm = p.count(SEG)
        if p.isspace():
            out.append((seg, p)); continue
        if protect_english and prot.get(k):
            cur = seg
            for chunk in p.split(SEG):
                out.append((cur, chunk)); cur += 1
            if report is not None: report.append(("kept-english", p.replace(SEG, ""), p.replace(SEG, ""), []))
        else:
            out.extend(_convert_token(p, seg, report))
        seg += nm
    if tidy_spaces:                                    # no space before ঃ or ।
        for idx, (sg, tx) in enumerate(out):
            if tx and tx[0] in "ঃ।":
                j = idx - 1
                while j >= 0 and (out[j][1] == "" or out[j][1].strip(" \u00a0") == ""):
                    out[j] = (out[j][0], ""); j -= 1
                if j >= 0 and out[j][1] != out[j][1].rstrip(" \u00a0"):
                    out[j] = (out[j][0], out[j][1].rstrip(" \u00a0"))
            elif tx and tx[-1:] in () : pass
        # spaces inside a piece directly before ঃ/। (same piece)
        out = [(sg, re.sub(r"[ \u00a0]+(?=[ঃ।])", "", tx)) for sg, tx in out]
    res = [""] * len(parts)
    for sg, tx in out:
        res[min(sg, len(parts) - 1)] += tx
    return res

def bijoy_to_unicode(text, tidy_spaces=True, protect_english=True, report=None):
    return bijoy_to_unicode_segments([text], tidy_spaces, protect_english, report)[0]

# ---------------------------------------------------------------- reverse (Unicode -> Bijoy)
_FULL = {}      # conjunct text -> glyph (full conjunct glyphs ending in a consonant)
_HALF = {}      # 'ন্' -> glyph
_PHALA = {}     # '্ত' -> glyph
_ALT_BASE = {"ন": "š", "স": "¯", "ম": "¤", "ষ": "®"}
_BASE = {}      # single consonant -> glyph
_PREFER = ["ÿ", "Á", "Î", "³", "Æ", "Ë", "ß", "½", "Ø", "ã", "Û", "ó", "÷", "µ"]
def _build_reverse():
    if _BASE: return
    for g, (k, t) in M.items():
        if k == "C" and len(t) == 1 and t in CONS_CHARS:
            if g.isascii() or t not in _BASE: _BASE.setdefault(t, g)
    for t, g in (("র", "i"),): _BASE[t] = g
    for g, (k, t) in M.items():
        if g in _ALT_BASE.values(): continue
        if k == "C" and len(t) > 1 and HAS in t:
            if t not in _FULL or g in _PREFER: _FULL[t] = g
        elif k == "H": _HALF.setdefault(t, g)
        elif k == "PH": _PHALA.setdefault(t, g)
    _PHALA["্র"] = "Ö"; _PHALA["্য"] = "¨"; _PHALA["্ব"] = "¡"; _PHALA["্ম"] = "§"
    _PHALA["্ত"] = "Í"; _PHALA["্থ"] = "’"; _PHALA["্ক"] = "‹"; _PHALA["্প"] = "ú"; _PHALA["্ভ"] = "¢"
    _PHALA["্ল"] = "ø"; _PHALA["্ন"] = "œ"
    _HALF["ন্"] = "›"; _HALF["চ্"] = "”"; _HALF["ঙ্"] = "•"; _HALF["দ্"] = "˜"
    _FULL["ত্র"] = "Î"; _FULL["জ্ঞ"] = "Á"; _FULL["ক্ষ"] = "ÿ"; _FULL["ক্ত"] = "³"
# Which phalas pair with the alternate base glyphs (š ¯ ¤ ®) - learned from real documents.
_WIDE = {"ন": {"্ত", "্ত্র", "্তু"},
         "স": {"্থ", "্ব", "্ত", "্ত্র", "্ম", "্প", "্ক", "্তু"},
         "ম": {"্ম", "্প", "্ব", "্ন", "্ভ"},
         "ষ": {"্প", "্ক", "্ম"}}
# phala glyph choice depends on the base glyph in front of it
_PH_BY_BASE = {"্র": ({"প": "Ö", "গ": "Ö", "শ": "Ö"}, "ª"),
               "্ব": ({"ত": "¡", "শ": "¦", "ব": "Ÿ", "ধ": "Ÿ"}, "¡"),
               "্ম": ({"ন": "¥", "ত": "¥", "গ": "¥"}, "¥")}
def _ph_glyph(ph, base_char, alt):
    if ph == "্ব" and alt: return "^"
    if ph == "্ম" and alt: return "§"
    if ph in _PH_BY_BASE:
        table, default = _PH_BY_BASE[ph]
        return table.get(base_char, default)
    return _PHALA.get(ph)

_VOWEL_IND = {"অ": "A", "আ": "Av", "ই": "B", "ঈ": "C", "উ": "D", "ঊ": "E", "ঋ": "F", "এ": "G", "ঐ": "H", "ও": "I", "ঔ": "J"}
_SIGN_BASIC = {"া": "v", "ি": "w", "ী": "x", "ং": "s", "ঃ": "t", "ঁ": "u", "\u09CE": "r", "ৗ": "Š"}
_DIGITS = dict(zip("০১২৩৪৫৬৭৮৯", "0123456789"))
_CONS_ALL = set(CONS_CHARS)

def _norm_unicode(s):
    s = s.replace("\u09AF\u09BC", "\u09DF").replace("\u09A1\u09BC", "\u09DC").replace("\u09A2\u09BC", "\u09DD")
    s = s.replace("\u09C7\u09BE", "\u09CB").replace("\u09C7\u09D7", "\u09CC")
    return s

def _encode_cluster(cons):
    """cons: consonants joined by hasanta -> Bijoy glyph string."""
    _build_reverse()
    out = []; i = 0; n = len(cons); joined = False
    def ph_available(key):
        return key in _PHALA or key in ("্র", "্ব", "্ম")
    while i < n:
        c = cons[i]
        if joined:                                    # this consonant is attached to the previous glyph by a hasanta
            if i + 1 < n and (HAS + c + HAS + cons[i + 1]) in _PHALA:
                out.append(_PHALA[HAS + c + HAS + cons[i + 1]]); i += 2; joined = i < n; continue
            key = HAS + c
            if ph_available(key):
                base_char = cons[i - 1]
                out.append(_ph_glyph(key, base_char, False)); i += 1; joined = i < n; continue
            out.append("&"); out.append(_BASE.get(c, c)); i += 1; joined = False; continue
        done = False
        for L in (3, 2):
            if i + L <= n:
                key = HAS.join(cons[i:i + L])
                if key in _FULL:
                    out.append(_FULL[key]); i += L; joined = i < n; done = True; break
        if done: continue
        if i + 1 < n:
            if i + 2 < n and (HAS + cons[i + 1] + HAS + cons[i + 2]) in _PHALA:
                ph = HAS + cons[i + 1] + HAS + cons[i + 2]
                alt = c in _ALT_BASE and ph in _WIDE.get(c, ())
                out.append(_ALT_BASE[c] if alt else _BASE.get(c, c)); out.append(_PHALA[ph]); i += 3; joined = i < n; continue
            ph = HAS + cons[i + 1]
            if ph_available(ph):
                alt = c in _ALT_BASE and ph in _WIDE.get(c, ())
                out.append(_ALT_BASE[c] if alt else _BASE.get(c, c)); out.append(_ph_glyph(ph, c, alt)); i += 2; joined = i < n; continue
            hf = c + HAS
            if hf in _HALF:
                out.append(_HALF[hf]); i += 1; joined = False; continue
            out.append(_BASE.get(c, c)); out.append("&"); i += 1; joined = False; continue
        out.append(_BASE.get(c, c)); i += 1
    return "".join(out)

_LIGATURE = {("গ", "ু"): "¸", ("শ", "ু"): "ï", ("হ", "ু"): "û", ("হ", "ৃ"): "ü"}

def unicode_to_bijoy(text, report=None):
    _build_reverse()
    s = _norm_unicode(text)
    out = []; i = 0; n = len(s)
    while i < n:
        ch = s[i]
        reph = False; j = i
        if ch == "র" and i + 2 < n and s[i + 1] == HAS and s[i + 2] in _CONS_ALL:
            reph = True; j = i + 2
        if reph or ch in _CONS_ALL:
            cons = [s[j]]; k = j + 1
            while True:
                if k + 1 < n and s[k] == HAS and s[k + 1] in _CONS_ALL:
                    cons.append(s[k + 1]); k += 2
                elif k + 2 < n and s[k] in (ZWNJ, ZWJ) and s[k + 1] == HAS and s[k + 2] in _CONS_ALL:
                    cons.append(s[k + 2]); k += 3
                else: break
            trailing = ""
            if k + 1 < n and s[k] == HAS and s[k + 1] in (ZWNJ, ZWJ): k += 2; trailing = "&"
            signs = []
            while k < n and s[k] in "িেৈোৌািীুূৃৗঁংঃ":
                signs.append(s[k]); k += 1
            glyphs = ""
            lig = None
            if len(cons) == 1 and not reph:
                for sg in signs:
                    if (cons[0], sg) in _LIGATURE: lig = (sg, _LIGATURE[(cons[0], sg)]); break
            if lig:
                glyphs = lig[1]; signs.remove(lig[0])
            else:
                glyphs = _encode_cluster(cons)
            if "ু" in signs and glyphs.endswith("Í"):          # ্তু has its own glyph
                glyphs = glyphs[:-1] + "‘"; signs.remove("ু")
            last = glyphs[-1] if glyphs else ""
            first = glyphs[0] if glyphs else ""
            # Bijoy variant glyphs depend on the base character
            base_for_var = glyphs[-2] if (glyphs.endswith("¨") and len(glyphs) > 1) else last
            pre = ""; posts = ""; cand = ""; marks = ""
            for v in signs:
                if v == "ি": pre += "w"
                elif v == "ে": pre += VARIANTS["ে"].get(first, "‡")
                elif v == "ৈ": pre += VARIANTS["ৈ"].get(first, "‰")
                elif v == "ো": pre += VARIANTS["ে"].get(first, "‡"); posts += "v"
                elif v == "ৌ": pre += VARIANTS["ে"].get(first, "‡"); posts += "Š"
                elif v in "ুূৃ":
                    g = VARIANTS[v].get(base_for_var, {"ু": "y", "ূ": "~", "ৃ": "„"}[v])
                    if glyphs.endswith("¨"):                      # vowel sign is typed before the ya-phala
                        glyphs = glyphs[:-1]; posts += g; posts += "¨"
                    else: posts += g
                elif v == "ঁ": cand = "u"
                elif v in "ংঃ": marks += _SIGN_BASIC[v]
                else: posts += _SIGN_BASIC[v]
            out.append(pre + glyphs + cand + posts + ("©" if reph else "") + marks + trailing)
            i = k; continue
        if ch in _VOWEL_IND:
            g = _VOWEL_IND[ch]
            if i + 2 < n + 1 and i + 2 <= n - 0 and s[i + 1:i + 3] == HAS + "য":     # এ্যা : vowel + ya-phala
                out.append(g + "¨"); i += 3; continue
            out.append(g)
        elif ch in _DIGITS: out.append(_DIGITS[ch])
        elif ch == "।": out.append("|")
        elif ch in _SIGN_BASIC: out.append(_SIGN_BASIC[ch])
        elif ch == "\u201C": out.append("Ò")
        elif ch == "\u201D": out.append("Ó")
        elif ch == "\u2018": out.append("Ô")
        elif ch == "\u2019": out.append("Õ")
        elif ch == "\u2014": out.append("Ñ")           # em / en dash: Bijoy has its own dash glyphs; the raw characters
        elif ch == "\u2013": out.append("Ð")           # would be read as Bijoy letters (্ত / ু) when converting back
        elif ch in (ZWNJ, ZWJ): pass
        else: out.append(ch)
        i += 1
    return "".join(out)
