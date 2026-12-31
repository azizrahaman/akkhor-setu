# -*- coding: utf-8 -*-
"""Browser based interface (the default). It runs only on this PC (127.0.0.1) and opens in its own 'app window'
(Edge / Chrome) so Bangla is drawn by the browser's text engine (correct conjuncts everywhere)."""
import json, mimetypes, os, secrets, shutil, socket, subprocess, sys, tempfile, threading, time, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from . import settings_store, jobs
from .engine import bijoy_to_unicode, unicode_to_bijoy
from .branding import APP_NAME, VERSION, SUBTITLE, load_about, editable_about_path, appdata_dir
from .web_page import PAGE

TOKEN = secrets.token_urlsafe(18)
STATE = {"settings": settings_store.load(), "last_ping": time.time(), "seen_ping": False, "bye": 0.0, "started": time.time()}
JOBS = {}
SETTING_KEYS = {"unicode_font": str, "bijoy_font": str, "tidy_spaces": bool, "protect_english": bool, "save_report": bool, "nofont_mode": str,
                "weak_digits": str, "bijoy_fonts": list, "theme": str, "include_sub": bool, "folder_mode": str}
CHOICES = {"nofont_mode": ("auto", "always", "never"), "weak_digits": ("follow", "keep"), "theme": ("light", "dark", "auto"), "folder_mode": ("suffix", "sub")}

def log_error(text):
    try:
        os.makedirs(appdata_dir(), exist_ok=True)
        with open(os.path.join(appdata_dir(), "error.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text + "\n")
    except Exception:
        pass

def clean_path(p):
    p = (p or "").strip().strip('"').strip("'").strip()
    return os.path.expandvars(os.path.expanduser(p)) if p else ""

def public_settings():
    s = STATE["settings"]
    return {k: s.get(k) for k in SETTING_KEYS}

def update_settings(new):
    s = STATE["settings"]
    for k, typ in SETTING_KEYS.items():
        if k not in new: continue
        v = new[k]
        if typ is bool: v = bool(v)
        elif typ is list: v = [str(x).strip() for x in v if str(x).strip()] if isinstance(v, list) else None
        else: v = str(v).strip()
        if v is None or (typ is str and k in ("unicode_font", "bijoy_font") and not v): continue
        if k in CHOICES and v not in CHOICES[k]: continue
        if k == "bijoy_fonts" and not v: continue
        s[k] = v
    settings_store.save(s)
    return public_settings()

def open_path(path):
    path = os.path.normpath(path)
    if not os.path.exists(path): return False
    try:
        if sys.platform.startswith("win"):
            if os.path.isdir(path): os.startfile(path)
            else: subprocess.Popen(["explorer", "/select," + path])
        elif sys.platform == "darwin": subprocess.Popen(["open", path if os.path.isdir(path) else os.path.dirname(path)])
        else: subprocess.Popen(["xdg-open", path if os.path.isdir(path) else os.path.dirname(path)])
        return True
    except Exception:
        return False

def open_text_editor(path):
    try:
        if sys.platform.startswith("win"): subprocess.Popen(["notepad.exe", path])
        elif sys.platform == "darwin": subprocess.Popen(["open", "-t", path])
        else: subprocess.Popen(["xdg-open", path])
        return True
    except Exception:
        return False

def run_picker(kind, initial):
    """Native file / folder dialog, run in a separate process (so the browser page never freezes)."""
    out = tempfile.NamedTemporaryFile(delete=False, suffix=".txt"); out.close()
    cmd = [sys.executable] + ([] if getattr(sys, "frozen", False) else [os.path.abspath(sys.argv[0])]) + ["--pick", kind, "--out", out.name, "--init", initial or ""]
    try:
        subprocess.run(cmd, timeout=900)
        with open(out.name, encoding="utf-8") as f: return f.read().strip()
    except Exception:
        log_error("picker failed: " + traceback.format_exc())
        return ""
    finally:
        try: os.remove(out.name)
        except OSError: pass

def start_folder_job(path, direction, sub, mode):
    files = jobs.list_files(path, bool(sub))
    jid = secrets.token_hex(4)
    job = {"total": len(files), "done": 0, "items": [], "finished": not files, "ok": 0, "bad": 0}
    JOBS[jid] = job
    def work():
        for f in files:
            try:
                od = os.path.join(os.path.dirname(f), "converted") if mode == "sub" else None
                o = jobs.out_path_for(f, direction, od)
                out, rp, rep = jobs.convert_file(f, direction, STATE["settings"], o, STATE["settings"].get("save_report", True))
                job["items"].append("✔ %s  →  %s   (অংশ %d, মন্তব্য %d)" % (os.path.relpath(f, path), os.path.basename(out), rep.stats["runs_converted"], len(rep.flags)))
                job["ok"] += 1
            except Exception as e:
                msg = str(e) if isinstance(e, ValueError) else "অপ্রত্যাশিত ত্রুটি"
                if not isinstance(e, ValueError): log_error(traceback.format_exc())
                job["items"].append("✖ %s : %s" % (os.path.relpath(f, path), msg)); job["bad"] += 1
            job["done"] += 1
        job["finished"] = True
    if files: threading.Thread(target=work, daemon=True).start()
    return jid, job

class H(BaseHTTPRequestHandler):
    server_version = "AkkhorSetu"
    def log_message(self, *a): pass
    def _host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        return host in ("127.0.0.1", "localhost")
    def _send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff"); self.end_headers(); self.wfile.write(body)
    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        if not self._host_ok(): return self._json({"error": "forbidden"}, 403)
        u = urlparse(self.path)
        try:
            if u.path == "/":
                return self._send(200, PAGE.replace("__TOKEN__", TOKEN).encode("utf-8"), "text/html; charset=utf-8")
            if u.path == "/api/state":
                a = load_about(); photo = False
                if a.get("photo"):
                    photo = os.path.isfile(os.path.join(a.get("_dir", ""), os.path.basename(a["photo"])))
                about = {k: v for k, v in a.items() if not k.startswith("_") and k != "photo"}
                about["photo"] = photo
                return self._json({"app": APP_NAME, "version": VERSION, "subtitle": SUBTITLE, "about": about, "photo": photo, "settings": public_settings()})
            if u.path == "/api/about":      # kept for simple external checks
                return self._json({"app": APP_NAME, "version": VERSION, "subtitle": SUBTITLE, "about": load_about()})
            if u.path == "/api/ping":
                STATE["last_ping"] = time.time(); STATE["seen_ping"] = True
                return self._json({"ok": True})
            if u.path == "/api/job":
                q = parse_qs(u.query); j = JOBS.get((q.get("id") or [""])[0])
                if not j: return self._json({"error": "job not found"})
                frm = int((q.get("from") or ["0"])[0] or 0)
                return self._json({"items": j["items"][frm:], "next": len(j["items"]), "done": j["done"], "total": j["total"], "finished": j["finished"], "ok": j["ok"], "bad": j["bad"]})
            if u.path == "/about_photo":
                a = load_about(); p = os.path.join(a.get("_dir", ""), os.path.basename(a.get("photo") or ""))
                if a.get("photo") and os.path.isfile(p) and os.path.splitext(p)[1].lower() in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
                    return self._send(200, open(p, "rb").read(), mimetypes.guess_type(p)[0] or "image/png")
            return self._json({"error": "not found"}, 404)
        except Exception:
            log_error(traceback.format_exc()); return self._json({"error": "server error"}, 500)

    def do_POST(self):
        if not self._host_ok(): return self._json({"error": "forbidden"}, 403)
        path = urlparse(self.path).path
        if path == "/api/bye":
            STATE["bye"] = time.time(); return self._json({"ok": True})
        if self.headers.get("X-Token") != TOKEN: return self._json({"error": "অনুমতি নেই (পেজটি রিফ্রেশ করুন)"}, 403)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            req = json.loads(self.rfile.read(n).decode("utf-8") or "{}") if n else {}
            s = STATE["settings"]; d = "u2b" if req.get("direction") == "u2b" else "b2u"
            if path == "/api/text":
                notes = []
                out = bijoy_to_unicode(req.get("text", ""), s["tidy_spaces"], s["protect_english"], notes) if d == "b2u" else unicode_to_bijoy(req.get("text", ""), notes)
                return self._json({"out": out, "amb": sum(1 for x in notes if x[0] == "ambiguous-reph")})
            if path == "/api/settings":
                return self._json({"settings": update_settings(req)})
            if path == "/api/convert_path":
                p = clean_path(req.get("path"))
                try:
                    out, rp, rep = jobs.convert_file(p, d, s, None, s.get("save_report", True))
                except ValueError as e:
                    return self._json({"error": str(e)})
                notes = ["[অনুচ্ছেদ %s] %s: %s" % (para, kind, text) for kind, para, text, _ in rep.flags[:12]]
                return self._json({"out": out, "report": rp, "runs": rep.stats["runs_converted"], "flags": len(rep.flags), "notes": notes})
            if path == "/api/folder_start":
                p = clean_path(req.get("path"))
                if not os.path.isdir(p): return self._json({"error": "ফোল্ডার পাওয়া যায়নি: " + p})
                jid, job = start_folder_job(p, d, req.get("sub"), "sub" if req.get("mode") == "sub" else "suffix")
                return self._json({"id": jid, "total": job["total"]})
            if path == "/api/pick":
                kind = req.get("kind") if req.get("kind") in ("file", "folder") else "file"
                return self._json({"path": run_picker(kind, clean_path(req.get("initial")))})
            if path == "/api/open":
                return self._json({"ok": open_path(clean_path(req.get("path")))})
            if path == "/api/about_edit":
                try:
                    p = editable_about_path()
                    return self._json({"path": p, "opened": open_text_editor(p)})
                except OSError as e:
                    return self._json({"error": "ফাইল তৈরি করা যায়নি: %s" % e})
            return self._json({"error": "unknown"}, 404)
        except Exception:
            log_error(traceback.format_exc())
            return self._json({"error": "অপ্রত্যাশিত ত্রুটি — বিস্তারিত error.log ফাইলে"}, 500)

def _browser_candidates():
    pf = os.environ.get("ProgramFiles", r"C:\Program Files"); pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"); la = os.environ.get("LOCALAPPDATA", "")
    return [pf86 + r"\Microsoft\Edge\Application\msedge.exe", pf + r"\Microsoft\Edge\Application\msedge.exe", pf + r"\Google\Chrome\Application\chrome.exe",
            pf86 + r"\Google\Chrome\Application\chrome.exe", la + r"\Google\Chrome\Application\chrome.exe"]

def open_app_window(url):
    """Own window without tabs/address bar (Edge / Chrome '--app' mode); falls back to the default browser."""
    try:
        if sys.platform.startswith("win"): exes = [e for e in _browser_candidates() if os.path.isfile(e)]
        else: exes = [shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge") if shutil.which(n)]
        if exes:
            subprocess.Popen([exes[0], "--app=" + url, "--window-size=1200,860"])
            return True
    except Exception:
        log_error(traceback.format_exc())
    return webbrowser.open(url)

def show_message(title, text):
    try:
        if sys.platform.startswith("win"):
            import ctypes; ctypes.windll.user32.MessageBoxW(0, text, title, 0x40)
        else: print(title + ": " + text)
    except Exception:
        pass

def run(open_browser=True, app_window=True, autoexit=True):
    with socket.socket() as s0:
        s0.bind(("127.0.0.1", 0)); port = s0.getsockname()[1]
    srv = ThreadingHTTPServer(("127.0.0.1", port), H); srv.daemon_threads = True
    url = "http://127.0.0.1:%d/" % port
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try: print("অক্ষরসেতু চালু:", url)
    except Exception: pass
    if open_browser:
        ok = open_app_window(url) if app_window else webbrowser.open(url)
        if not ok: show_message(APP_NAME, "ব্রাউজার নিজে খোলেনি। নিজের ব্রাউজারে এই ঠিকানা খুলুন:\n" + url)
    try:
        while True:
            time.sleep(1); now = time.time()
            if not autoexit: continue
            if STATE["seen_ping"]:
                if STATE["bye"] and now - STATE["bye"] > 8 and STATE["last_ping"] < STATE["bye"]: break      # window closed
                if now - STATE["last_ping"] > 180: break                                                        # nobody is talking to us any more
            elif now - STATE["started"] > 180: break                                                            # window never opened
    except KeyboardInterrupt:
        pass
    srv.shutdown()

def pick_dialog(kind, out, init):
    """--pick : show a native dialog and write the chosen path (utf-8) to a file."""
    import tkinter as tk
    from tkinter import filedialog
    r = tk.Tk(); r.withdraw()
    try: r.attributes("-topmost", True)
    except tk.TclError: pass
    init = init if init and os.path.exists(init) else ""
    initdir = init if os.path.isdir(init) else (os.path.dirname(init) if init else "")
    if kind == "folder": p = filedialog.askdirectory(initialdir=initdir or None, parent=r)
    else: p = filedialog.askopenfilename(initialdir=initdir or None, parent=r, filetypes=[("Word / Text", "*.docx *.txt"), ("All files", "*.*")])
    with open(out, "w", encoding="utf-8") as f: f.write(p or "")
    r.destroy()
