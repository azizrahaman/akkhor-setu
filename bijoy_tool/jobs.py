# -*- coding: utf-8 -*-
"""File / folder jobs shared by the GUI and the command line."""
import os, zipfile
from .docx_io import convert_docx, convert_txt, write_report

SUPPORTED = (".docx", ".txt")

def suffix_for(direction): return "_unicode" if direction == "b2u" else "_bijoy"

def out_path_for(path, direction, out_dir=None):
    base, ext = os.path.splitext(os.path.basename(path))
    folder = out_dir or os.path.dirname(path)
    cand = os.path.join(folder, base + suffix_for(direction) + ext)
    n = 2
    while os.path.exists(cand):                      # never overwrite anything
        cand = os.path.join(folder, "%s%s_%d%s" % (base, suffix_for(direction), n, ext)); n += 1
    return cand

def convert_file(path, direction, settings, out_path=None, save_report=True, progress=None):
    """Converts one file; raises ValueError with a readable Bangla message when something is wrong."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".doc":
        raise ValueError("এটি পুরনো .doc ফরম্যাট। Word-এ খুলে 'Save As → Word Document (.docx)' করে আবার দিন।")
    if ext not in SUPPORTED:
        raise ValueError("সমর্থিত নয়: %s (শুধু .docx ও .txt)" % (ext or "এক্সটেনশন নেই"))
    if not os.path.isfile(path): raise ValueError("ফাইল পাওয়া যায়নি: " + path)
    out_path = out_path or out_path_for(path, direction)
    try:
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        if ext == ".docx": rep = convert_docx(path, out_path, direction, settings, progress)
        else: rep = convert_txt(path, out_path, direction, settings)
    except zipfile.BadZipFile:
        raise ValueError("ফাইলটি সঠিক Word (.docx) ফাইল নয় — নষ্ট, পাসওয়ার্ড-দেওয়া বা অন্য ফরম্যাট হতে পারে।")
    except KeyError:
        raise ValueError("এই .docx ফাইলে প্রধান লেখার অংশ (word/document.xml) নেই — ফাইলটি নষ্ট হতে পারে।")
    except PermissionError:
        raise ValueError("ফাইলটি লেখা/পড়া যাচ্ছে না। ফাইলটি Word বা অন্য প্রোগ্রামে খোলা থাকলে বন্ধ করুন, বা অন্য ফোল্ডার বাছুন।")
    rpath = None
    if save_report and ext == ".docx":
        rpath = os.path.splitext(out_path)[0] + "_report.txt"
        try: write_report(rep, rpath, os.path.basename(path))
        except OSError: rpath = None
    return out_path, rpath, rep

def list_files(folder, include_sub=False):
    res = []
    if include_sub:
        for r, _, fs in os.walk(folder):
            for f in sorted(fs): res.append(os.path.join(r, f))
    else:
        for f in sorted(os.listdir(folder)): res.append(os.path.join(folder, f))
    skip = ("_unicode", "_bijoy")
    out = []
    for p in res:
        b, e = os.path.splitext(os.path.basename(p))
        if e.lower() in SUPPORTED and not b.startswith("~$") and not any(b.endswith(s) or ("%s_" % s) in b for s in skip) and os.path.isfile(p):
            out.append(p)
    return out
