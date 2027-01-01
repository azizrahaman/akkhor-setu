# -*- coding: utf-8 -*-
"""Self-check.  python run_tests.py                -> built-in word tests
               python run_tests.py my_bijoy.docx  -> also checks a real document (never changes it)"""
import os, re, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
from bijoy_tool.engine import bijoy_to_unicode as f, unicode_to_bijoy as r
from bijoy_tool.docx_io import convert_docx

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"; q = lambda t: "{%s}%s" % (W, t)
fails = 0
def N(t):
    """canonical form for comparisons: composed য় ড় ঢ় ো ৌ, no joiners, no space before ঃ ।"""
    t = t.replace("\u09AF\u09BC", "\u09DF").replace("\u09A1\u09BC", "\u09DC").replace("\u09A2\u09BC", "\u09DD")
    t = t.replace("\u09C7\u09BE", "\u09CB").replace("\u09C7\u09D7", "\u09CC")
    return re.sub(r"[ \u00a0]+(?=[ঃ।])", "", t)
def check(name, ok, detail=""):
    global fails
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "   -> " + detail)); fails += (not ok)

WORDS = [  # (Bijoy typing, expected Unicode)
 ("Avwg evsjvq Mvb MvB|", "আমি বাংলায় গান গাই।"), ("KZ…©K", "কর্তৃক"), ("KZ©„cÿ", "কর্তৃপক্ষ"), ("ch©šÍ", "পর্যন্ত"),
 ("cÖv_x©i", "প্রার্থীর"), ("`x©Nw`b", "দীর্ঘদিন"), ("DwjøwLZ", "উল্লিখিত"), ("PÆMÖvg", "চট্টগ্রাম"), ("weÁ", "বিজ্ঞ"),
 ("Z`šÍ", "তদন্ত"), ("g„Zz¨", "মৃত্যু"), ("wKš‘", "কিন্তু"), ("welqt", "বিষয়ঃ"), ("Puv`v", "চাঁদা"), ("†PŠayix", "চৌধুরী"),
 ("ewY©Z", "বর্ণিত"), ("A_v©r", "অর্থাৎ"), ("m¤§vb", "সম্মান"), ("iæ`ª", "রুদ্র"), ("cywjk", "পুলিশ"), ("Rb¨", "জন্য"),
 ("i¨ve", "র\u200d্যাব"), ("D`&NvUb", "উদ্ঘাটন"), ("†iwRóªvi", "রেজিষ্ট্রার"), ("`wjj", "দলিল"), ("mvÿx", "সাক্ষী"),
 ("‡gvevBj", "মোবাইল"), ("evwo", "বাড়ি"), ("01000-000000", "০১০০০-০০০০০০"),
]
for b, u in WORDS: check("Bijoy→Unicode  %-16s" % b, f(b, protect_english=False) == N(u), f(b, protect_english=False))
for b, u in WORDS:
    back = f(r(N(u)), protect_english=False)
    check("Unicode→Bijoy→Unicode  %-12s" % u, back == N(u), back)
check("English words kept inside Bijoy text", f("GKwU Navy blue i‡Oi oppo ‡gvevBj") == N("একটি Navy blue রঙের oppo মোবাইল"))
check("Roman/English-only text not touched by words", f("Navy blue") == "Navy blue")
check("Space before ঃ/। tidied", f("welq   t Avmvgx |") == N("বিষয়ঃ আসামী।"), f("welq   t Avmvgx |"))
check("dash after consonant is u-kar, standalone dash kept", f("wgjb –cywjk)") == N("মিলন –পুলিশ)"), f("wgjb –cywjk)"))

# --- syllables split over several Word runs (e.g. 'ে' in one run, 'ল' in the next)
from bijoy_tool.engine import bijoy_to_unicode_segments as seg
check("split syllable: ‡ | jvnvMvov → লোহাগাড়া", seg(["‡", "jvnvMvov"])[0] + seg(["‡", "jvnvMvov"])[1] == N("লোহাগাড়া"), str(seg(["‡", "jvnvMvov"])))
check("split syllable: ¯^v‡ | ÿ | ¨ | i → স্বাক্ষ্যের", "".join(seg(["¯^v‡", "ÿ", "¨", "i"])) == N("স্বাক্ষ্যের"), str(seg(["¯^v‡", "ÿ", "¨", "i"])))
check("reph in the next run: দী | © | Nw`b → দীর্ঘদিন", "".join(seg(["`x", "©", "Nw`b"])) == "দীর্ঘদিন", str(seg(["`x", "©", "Nw`b"])))
check("lone ঃ run after a word", "".join(seg(["welq ", " t "])) == N("বিষয়ঃ "), str(seg(["welq ", " t "])))
# --- English typed without a font (passport data) must not be treated as Bijoy
from bijoy_tool.docx_io import looks_english
check("English passport text recognised", looks_english(" BR0442209, ISSUE DATE 09/01/2018, PLACE OF ISSUE- BANDARBAN "))
check("English names recognised", looks_english("MD IQBAL CHOWDURY, Father\u2019s name-MD ABDUL"))
check("Bijoy text not mistaken for English", not looks_english("welqt Avmvgx †cÖiY cÖm‡½") and not looks_english("Ges Aci GKwU gvgjv"))
check("English phrase inside Bijoy stays English", f("SENT UP IN C/S Avmvgx") == N("SENT UP IN C/S আসামী"), f("SENT UP IN C/S Avmvgx"))

# --- .txt files (Bijoy text files are usually saved in the Windows-1252 code page)
from bijoy_tool.docx_io import convert_txt
_d = tempfile.mkdtemp(); _a = os.path.join(_d, "t.txt"); _b = os.path.join(_d, "t_unicode.txt"); _c = os.path.join(_d, "t_back.txt")
open(_a, "w", encoding="cp1252", errors="replace").write("welqt Avmvgx †cÖiY cÖm‡½|")
convert_txt(_a, _b, "b2u"); check(".txt file Bijoy → Unicode", open(_b, encoding="utf-8").read() == N("বিষয়ঃ আসামী প্রেরণ প্রসঙ্গে।"))
convert_txt(_b, _c, "u2b"); check(".txt file Unicode → Bijoy", open(_c, encoding="cp1252").read() == "welqt Avmvgx †cÖiY cÖm‡½|")

def runs_of(path):
    z = zipfile.ZipFile(path); root = etree.fromstring(z.read("word/document.xml")); out = []
    for run in root.iter(q("r")):
        rf = run.find(q("rPr")); fonts = []
        if rf is not None and rf.find(q("rFonts")) is not None:
            fonts = [v for k, v in rf.find(q("rFonts")).attrib.items()]
        t = "".join((c.text or "") if c.tag == q("t") else ("\t" if c.tag == q("tab") else ("\n" if c.tag == q("br") else "")) for c in run)
        sig = "|".join(sorted(etree.tostring(c).decode().split(">")[0] for c in (rf if rf is not None else []) if c.tag != q("rFonts")))
        out.append((fonts, t, sig))
    return out

# --- fictional mixed document fixture (Bijoy + Unicode + English + table + header)
_fx = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "fixtures", "mixed_document.docx")
if os.path.exists(_fx):
    _td = tempfile.mkdtemp(); _out = os.path.join(_td, "mixed_unicode.docx")
    convert_docx(_fx, _out, "b2u")
    _z = zipfile.ZipFile(_out)
    _doc = etree.fromstring(_z.read("word/document.xml"))
    _txt = " ".join(t.text or "" for t in _doc.iter(q("t")))
    check("fixture: Bijoy heading converted", N("বিষয়ঃ আসামী প্রেরণ প্রসঙ্গে।") in N(_txt), _txt)
    check("fixture: Bijoy sentence converted", N("আমি বাংলায় গান গাই।") in N(_txt), _txt)
    check("fixture: existing Unicode run untouched", "এই অংশ আগেই ইউনিকোড।" in _txt, _txt)
    check("fixture: English run untouched", "File No. 123/2027" in _txt, _txt)
    check("fixture: table Bijoy cell converted, English cell kept",
          N("পুলিশ") in N(_txt) and "Police Station" in _txt, _txt)
    _hdr = etree.fromstring(_z.read("word/header1.xml"))
    _htxt = " ".join(t.text or "" for t in _hdr.iter(q("t")))
    check("fixture: header converted", N("বাংলাদেশ পুলিশ") in N(_htxt), _htxt)

if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
    src = sys.argv[1]; print("\n--- real document:", src)
    td = tempfile.mkdtemp(); out = os.path.join(td, "out.docx")
    rep = convert_docx(src, out, "b2u")
    A, B = runs_of(src), runs_of(out)
    bijoy_names = ("sutonnymj", "sutonnyemj", "adarshalipi")
    isb = lambda fs: any(x.lower().replace(" ", "") in bijoy_names for x in fs)
    check("same number of runs", len(A) == len(B))
    check("runs in Unicode/English fonts unchanged", all(A[i][1] == B[i][1] for i in range(len(A)) if A[i][0] and not isb(A[i][0])),
          str([i for i in range(len(A)) if A[i][0] and not isb(A[i][0]) and A[i][1] != B[i][1]][:5]))
    st = lambda t: [c for c in t if c in "\t\n"]
    check("tabs / line breaks identical in every run", all(st(A[i][1]) == st(B[i][1]) for i in range(len(A))))
    check("bold / italic / underline / size identical", all(A[i][2] == B[i][2] for i in range(len(A))))
    glyph = re.compile("[‡†„³¯Öœ×ÿŠŒ©¨¤¦§ª«¬®°±²´µ¶·¸¹º»¼½¾¿ÆÍÎÏÐÑÒÓÔÕØÙÚÛÜÝÞß]")
    check("no Bijoy-only characters left", not any(glyph.search(t) for _, t, _ in B))
    check("no Bijoy font left on any run that has text", not any(isb(fs) and t.strip(" \t\n\u00a0") for fs, t, _ in B))
    u2 = os.path.join(td, "bijoy.docx"); rt = os.path.join(td, "rt.docx")
    convert_docx(out, u2, "u2b"); convert_docx(u2, rt, "b2u")
    def paras(path):
        z = zipfile.ZipFile(path); root = etree.fromstring(z.read("word/document.xml")); res = []
        for p in root.iter(q("p")):
            s = ""
            for run in p.iter(q("r")):
                for c in run:
                    s += (c.text or "") if c.tag == q("t") else ("\t" if c.tag == q("tab") else "")
            res.append(s)
        return res
    nm = lambda t: N(t).replace("\u200c", "").replace("\u200d", "")
    P1, P2 = paras(out), paras(rt)
    bad = [i for i in range(len(P1)) if nm(P1[i]) != nm(P2[i])]
    check("whole document round trip (Unicode → Bijoy docx → Unicode)", not bad, "%d paragraphs differ" % len(bad))
    print("      converted runs: %d | report notes: %d" % (rep.stats["runs_converted"], len(rep.flags)))
print("\n%s" % ("ALL TESTS PASSED" if not fails else "%d TEST(S) FAILED" % fails))
sys.exit(1 if fails else 0)
