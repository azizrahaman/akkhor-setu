# -*- coding: utf-8 -*-
"""Run-by-run .docx / .txt conversion. Text is converted inside each w:t only; tabs, line breaks,
run structure, spacing attributes and all formatting are left untouched."""
import re, zipfile, io, datetime
from lxml import etree
from .engine import bijoy_to_unicode, bijoy_to_unicode_segments, unicode_to_bijoy, _load_english_big

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML = "http://www.w3.org/XML/1998/namespace"
def q(t): return "{%s}%s" % (W, t)

DEFAULT_SETTINGS = {
    "unicode_font": "Nikosh",
    "bijoy_font": "SutonnyMJ",
    "tidy_spaces": True,
    "protect_english": True,
    "weak_digits": "follow",        # follow (convert digits next to Bijoy text) | keep (leave English digits alone)
    "nofont_mode": "auto",          # auto | always | never
    "bijoy_fonts": ["SutonnyMJ", "SutonnyEMJ", "SutonnyBanglaMJ", "AdarshaLipi", "AdarshaLipiExp", "Bornomala", "BornomalaMJ", "Rupali ANSI", "RupaliANSI", "KalpurushANSI", "ShonarBanglaMJ", "ShonarBangla"],
    "parts": ["document", "header", "footer", "footnotes", "endnotes", "comments"],
}
_PART_RE = re.compile(r"^word/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml$")

def _norm(name): return re.sub(r"[\s_\-]", "", name or "").lower()

def run_fonts(run):
    """fonts that draw Latin letters (Bijoy text is typed with Latin letters): ascii / hAnsi only"""
    rpr = run.find(q("rPr"))
    names = []
    if rpr is not None:
        rf = rpr.find(q("rFonts"))
        if rf is not None:
            for a in ("ascii", "hAnsi"):
                v = rf.get(q(a))
                if v: names.append(v)
    return names

def is_bijoy_font(name, settings):
    n = _norm(name)
    return any(n == _norm(b) for b in settings["bijoy_fonts"])

_LAT = re.compile(r"[A-Za-z]")
def looks_english(text):
    """True when a run without a font is ordinary English (passport data, names, addresses ...), not Bijoy typing.
    Bijoy text is mostly made of non-words; English text is mostly dictionary words or CAPITALISED names."""
    big = _load_english_big()
    if _GLYPH.search(text): return False
    toks = [t for t in re.findall(r"[A-Za-z][A-Za-z'\u2019]*", text)]
    toks = [re.sub(r"['\u2019]s$", "", t) for t in toks]
    toks = [t for t in toks if len(t) >= 3]
    if not toks or not big: return False
    good = 0
    for t in toks:
        tl = t.lower()
        if tl in big or (t.isupper() and len(t) >= 5): good += 1
    return good / len(toks) >= 0.6

_GLYPH = re.compile("[\u00a1-\u00ff\u0152\u0153\u0160\u0161\u0178\u0192\u02c6\u2020\u2021\u2030\u2039\u203a\u2026\u2022]")
_ROMAN = re.compile(r"^\s*[IVX]{1,4}\s*$")
def classify(run, text, settings, direction):
    """b2u categories: 'font' (explicit Bijoy font), 'strong' (no font, clearly Bijoy), 'weak' (no font, ambiguous: digits,
    danda, lone capitals, roman numerals - converted only when the paragraph/table row has strong Bijoy text), 'skip'."""
    if not text.strip(): return "skip"
    fonts = run_fonts(run)
    if direction == "u2b":
        return "font" if (re.search(r"[\u0980-\u09FF]", text) and not any(is_bijoy_font(f, settings) for f in fonts)) else "skip"
    if fonts:
        return "font" if any(is_bijoy_font(f, settings) for f in fonts) else "skip"
    mode = settings["nofont_mode"]
    if mode == "never": return "skip"
    if mode == "always": return "strong" if (_LAT.search(text) or "|" in text or re.search(r"\d", text)) else "skip"
    if _GLYPH.search(text) and _LAT.search(text): return "strong"
    if _LAT.search(text):
        if looks_english(text): return "skip"
        toks = [t for t in re.findall(r"[A-Za-z]+", text)]
        if _ROMAN.match(text) or all(len(t) <= 2 for t in toks) and not re.search(r"[a-z][A-Z]|[A-Z][a-z]", text) and len(toks) <= 1:
            return "weak"
        return "strong"
    if "|" in text or re.search(r"\d", text): return "weak"
    return "skip"


import copy
_BN_CH = re.compile(r"[\u0980-\u09FF\u200c\u200d]")
def _segments(text):
    """split text into [(kind, piece)] where kind is 'bn' or 'en'; neutral characters stick to the previous piece"""
    segs = []; cur = None; buf = ""
    pend = ""
    for ch in text:
        if _BN_CH.match(ch): k = "bn"
        elif ch.isascii() and ch.isalnum(): k = "en"
        elif (not ch.isascii()) and not ch.isspace() and ch not in "\u2018\u2019\u201C\u201D": k = "en"      # dashes, bullets, symbols stay out of the Bijoy run
        else: k = None
        if k is None:
            if cur is None: pend += ch
            else: buf += ch
            continue
        if cur is None: cur = k; buf = pend + ch; pend = ""
        elif k != cur: segs.append((cur, buf)); cur = k; buf = ch
        else: buf += ch
    if cur is None: return [("en", text)] if text else []
    segs.append((cur, buf + pend if pend else buf))
    return segs

def _split_run(run):
    """Unicode->Bijoy: a run that mixes Bangla and English is split so that only the Bangla pieces become Bijoy."""
    kids = [c for c in run if c.tag != q("rPr")]
    pieces = []     # (kind, element)
    last = "bn"
    for c in kids:
        if c.tag == q("t"):
            txt = c.text or ""
            for kind, seg in _segments(txt):
                t = etree.Element(q("t")); t.text = seg
                if seg != seg.strip() or "  " in seg: t.set("{%s}space" % XML, "preserve")
                pieces.append((kind, t)); last = kind
        else:
            pieces.append((last, c))
    has_bn = any(k == "bn" and e.tag == q("t") for k, e in pieces); has_en = any(k == "en" and e.tag == q("t") and re.search(r"[A-Za-z0-9]|[^\s\x00-\x7f]", e.text or "") for k, e in pieces)
    if not (has_bn and has_en): return None
    groups = []
    for kind, el in pieces:
        if groups and groups[-1][0] == kind: groups[-1][1].append(el)
        else: groups.append((kind, [el]))
    parent = run.getparent(); idx = parent.index(run); rpr = run.find(q("rPr")); out = []
    for gi, (kind, els) in enumerate(groups):
        nr = etree.Element(run.tag, attrib=dict(run.attrib))
        if rpr is not None: nr.append(copy.deepcopy(rpr))
        for e in els: nr.append(e)
        parent.insert(idx + 1 + gi, nr); out.append(nr)
    parent.remove(run)
    return out

def set_run_font(run, name):
    rpr = run.find(q("rPr"))
    if rpr is None:
        rpr = etree.Element(q("rPr")); run.insert(0, rpr)
    rf = rpr.find(q("rFonts"))
    if rf is None:
        rf = etree.Element(q("rFonts"))
        idx = 0
        rs = rpr.find(q("rStyle"))
        if rs is not None: idx = list(rpr).index(rs) + 1
        rpr.insert(idx, rf)
    for k in list(rf.attrib):
        if k.split("}")[-1] in ("ascii", "hAnsi", "cs", "eastAsia", "asciiTheme", "hAnsiTheme", "cstheme", "csTheme", "eastAsiaTheme"):
            del rf.attrib[k]
    for a in ("ascii", "hAnsi", "cs", "eastAsia"):
        rf.set(q(a), name)

_VALID = [
    ("দুটি বিজোড় স্বরচিহ্ন পরপর", re.compile(r"[\u09BE-\u09CC][\u09BE-\u09CC]")),
    ("হসন্তের পরে স্পেস/শেষ", re.compile("\u09CD(?=\\s|$)")),
    ("শব্দের শুরুতে স্বরচিহ্ন", re.compile(r"(?:^|\s)[\u09BE-\u09CC]")),
    ("বাংলা ও ইংরেজি অক্ষর মেশানো শব্দ", re.compile(r"[\u0980-\u09FF][A-Za-z]|[A-Za-z][\u0980-\u09FF]")),
]
def validate(text):
    out = []
    for label, rx in _VALID:
        for m in rx.finditer(text):
            s = max(0, m.start() - 14); out.append((label, text[s:m.end() + 10].replace("\n", " ")))
    return out

class Report:
    def __init__(self): self.lines = []; self.stats = {"runs_total": 0, "runs_converted": 0, "runs_skipped_latin": 0, "files": 0}; self.flags = []
    def flag(self, kind, para, text, extra=""): self.flags.append((kind, para, text, extra))

def _convert_part(xml_bytes, part, settings, direction, rep):
    root = etree.fromstring(xml_bytes)
    para_idx = {}
    for i, p in enumerate(root.iter(q("p")), 1): para_idx[p] = i
    def para_of(el):
        while el is not None and el.tag != q("p"): el = el.getparent()
        return para_idx.get(el, 0)
    changed = False
    target_font = settings["unicode_font"] if direction == "b2u" else settings["bijoy_font"]
    def anc(el, tag):
        while el is not None and el.tag != q(tag): el = el.getparent()
        return el
    runs_info = []
    strong_p, strong_r = set(), set()
    if direction == "u2b":
        for run in list(root.iter(q("r"))):
            if any(c.tag == q("t") for c in run) and re.search(r"[\u0980-\u09FF]", "".join(t.text or "" for t in run if t.tag == q("t"))) \
               and not any(is_bijoy_font(f, settings) for f in run_fonts(run)):
                parts = _split_run(run)
                if parts: rep.stats["runs_split"] = rep.stats.get("runs_split", 0) + 1
    for run in root.iter(q("r")):
        rep.stats["runs_total"] += 1
        ts = [c for c in run if c.tag == q("t")]
        if not ts: continue
        text = "".join(t.text or "" for t in ts)
        cat = classify(run, text, settings, direction)
        runs_info.append((run, ts, text, cat))
        if cat in ("font", "strong"):
            strong_p.add(anc(run, "p")); tr = anc(run, "tr")
            if tr is not None: strong_r.add(tr)
    # ambiguous (weak) runs: Bijoy only if directly next to Bijoy text in the same paragraph (propagates),
    # or if they are the only text in their paragraph (e.g. a table cell) and the table row contains clear Bijoy text.
    by_par = {}
    for e in runs_info:
        by_par.setdefault(anc(e[0], "p"), []).append(e)
    cats = {id(e[0]): e[3] for e in runs_info}
    def visible(e): return bool(e[2].strip(" \t\u00a0\n"))
    for _ in range(3):
        for par, ents in by_par.items():
            vis = [e for e in ents if visible(e)]
            for k, e in enumerate(vis):
                if cats[id(e[0])] != "weak": continue
                nb = [vis[k - 1]] if k > 0 else []
                if k + 1 < len(vis): nb.append(vis[k + 1])
                punct_like = re.fullmatch(r"[\s|t]+", e[2]) is not None
                bn_nb = punct_like and any(re.search(r"[\u0980-\u09FF]", x[2]) for x in nb)
                if settings.get("weak_digits", "follow") == "keep" and not punct_like:
                    continue
                if bn_nb or any(cats[id(x[0])] in ("font", "strong", "weakyes") for x in nb):
                    cats[id(e[0])] = "weakyes"
                elif len(vis) == 1:
                    tr = anc(e[0], "tr")
                    if tr is not None and tr in strong_r: cats[id(e[0])] = "weakyes"
    final = []
    for run, ts, text, cat in runs_info:
        cat = cats[id(run)]
        if cat in ("weakyes", "strong"): cat = "font"
        elif cat == "weak": cat = "skip"
        final.append((run, ts, text, cat))
        if cat == "skip" and direction == "b2u" and not run_fonts(run) and _LAT.search(text) and text.strip():
            rep.stats["runs_skipped_latin"] += 1
            rep.flag("ইংরেজি ধরে ছেড়ে দেওয়া হয়েছে", para_of(run), text.strip()[:60])

    def _apply(t, new):
        if new != (t.text or ""):
            t.text = new
            if new != new.strip() or "  " in new: t.set("{%s}space" % XML, "preserve")

    if direction == "b2u":
        # consecutive Bijoy text pieces of one paragraph are converted together, so that a syllable that Word split
        # into several runs (e.g. 'ে' in one run, 'ল' in the next) is re-ordered correctly.
        group = []
        def flush():
            if not group: return
            notes = []
            parts = [t.text or "" for t, _ in group]
            outs = bijoy_to_unicode_segments(parts, settings["tidy_spaces"], settings["protect_english"], notes)
            for (t, _), o in zip(group, outs): _apply(t, o)
            pr = para_of(group[0][1])
            for kind, tok, pick, alt in notes:
                if kind == "ambiguous-reph":
                    rep.flag("রেফ অস্পষ্ট (একটা বেছে নেওয়া হয়েছে)", pr, "%s  (বিকল্প: %s)" % (pick, ", ".join(alt) if alt else "-"))
                elif kind == "kept-english":
                    rep.flag("ইংরেজি শব্দ রেখে দেওয়া হয়েছে", pr, tok)
            for label, ctx in validate("".join(outs)):
                rep.flag("যাচাই: " + label, pr, ctx)
            group.clear()
        cur_par = None
        for run, ts, text, cat in final:
            if cat != "font": flush(); continue
            par = anc(run, "p")
            if group and par is not cur_par: flush()
            cur_par = par
            for ch in run:
                if ch.tag == q("t"): group.append((ch, run))
                elif ch.tag != q("rPr"): flush()                  # tab, line break, picture ... end a group
        flush()
        for run, ts, text, cat in final:
            if cat == "font":
                set_run_font(run, target_font); rep.stats["runs_converted"] += 1; changed = True
    else:
        for run, ts, text, cat in final:
            if cat != "font": continue
            notes = []
            for t in ts:
                src = t.text or ""
                if src: _apply(t, unicode_to_bijoy(src, notes))
            set_run_font(run, target_font); rep.stats["runs_converted"] += 1; changed = True

    if not changed: return xml_bytes
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)

def convert_docx(in_path, out_path, direction="b2u", settings=None, progress=None):
    settings = dict(DEFAULT_SETTINGS, **(settings or {}))
    rep = Report(); rep.stats["files"] = 1
    zin = zipfile.ZipFile(in_path)
    if "word/document.xml" not in zin.namelist(): raise KeyError("word/document.xml")
    allowed = set(settings["parts"])
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            m = _PART_RE.match(item.filename)
            if m and re.sub(r"\d+$", "", m.group(1)) in allowed:
                data = _convert_part(data, item.filename, settings, direction, rep)
                if progress: progress(item.filename)
            zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    with open(out_path, "wb") as f: f.write(buf.getvalue())
    return rep

def read_text_file(path):
    raw = open(path, "rb").read()
    if raw.startswith(b"\xef\xbb\xbf"): return raw.decode("utf-8-sig"), "utf-8"
    try: return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError: return raw.decode("cp1252", errors="replace"), "cp1252"

def convert_txt(in_path, out_path, direction="b2u", settings=None):
    settings = dict(DEFAULT_SETTINGS, **(settings or {}))
    text, enc = read_text_file(in_path)
    rep = Report(); rep.stats["files"] = 1; notes = []
    if direction == "b2u":
        out = bijoy_to_unicode(text, settings["tidy_spaces"], settings["protect_english"], notes); oenc = "utf-8"
    else:
        out = unicode_to_bijoy(text, notes); oenc = "cp1252"
    with open(out_path, "w", encoding=oenc, errors="replace", newline="") as f: f.write(out)
    rep.stats["runs_converted"] = 1
    return rep

def write_report(rep, path, title):
    L = ["রূপান্তর রিপোর্ট — " + title, "তৈরি: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "",
         "মোট রান: %d | রূপান্তরিত রান: %d | ইংরেজি ধরে ছেড়ে দেওয়া: %d" % (rep.stats["runs_total"], rep.stats["runs_converted"], rep.stats["runs_skipped_latin"]), ""]
    by = {}
    for kind, para, text, extra in rep.flags: by.setdefault(kind, []).append((para, text))
    for kind, items in by.items():
        L.append("== %s (%d) ==" % (kind, len(items)))
        for para, text in items[:400]: L.append("[অনুচ্ছেদ %d] %s" % (para, text))
        if len(items) > 400: L.append("... আরও %d টি" % (len(items) - 400))
        L.append("")
    if not by: L.append("কোনো সতর্কতা নেই।")
    with open(path, "w", encoding="utf-8") as f: f.write("\n".join(L) + "\n")
