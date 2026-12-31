# -*- coding: utf-8 -*-
"""অক্ষরসেতু - Bijoy <-> Unicode converter : desktop interface (tkinter, no extra packages)."""
import os, sys, threading, queue, subprocess, webbrowser, tkinter as tk
from tkinter import ttk, filedialog, messagebox, font as tkfont
from . import settings_store, jobs
from .engine import bijoy_to_unicode, unicode_to_bijoy
from .branding import APP_NAME, VERSION, SUBTITLE, WINDOW_TITLE, load_about, editable_about_path

LIGHT = dict(bg="#F3F7F7", card="#FFFFFF", ink="#1B2B34", muted="#667985", accent="#0E7C86", accent_d="#0A5F67", accent_dis="#8FC4C9",
             border="#D3DEDF", ok="#1E7F4F", warn="#B45309", err="#B3261E", h1="#0A5A63", h2="#17A1AE", h_sub="#D3F1F4",
             select="#BFE6E9", input="#FBFDFD", tab="#E2EBEC", btn="#E2EBEC", btn_a="#D0DFE0", status="#E2EBEC", row2="#F3F8F8")
DARK = dict(bg="#10171B", card="#182227", ink="#E5EEF0", muted="#8FA3AB", accent="#2BB3C0", accent_d="#1F8F9A", accent_dis="#2D5A60",
            border="#2B3A41", ok="#4CC38A", warn="#F0A34B", err="#F2766E", h1="#0A3A41", h2="#0F6A75", h_sub="#BFE3E8",
            select="#245A62", input="#131C20", tab="#1E2A30", btn="#263339", btn_a="#31424A", status="#151E22", row2="#1C282E")
FONT_CANDIDATES = ["Nirmala UI", "Kalpurush", "Nikosh", "SolaimanLipi", "Vrinda", "Noto Sans Bengali", "FreeSans", "DejaVu Sans"]
UNI_FONTS = ["Nikosh", "Kalpurush", "SolaimanLipi", "Nirmala UI", "Vrinda", "Noto Sans Bengali", "Siyam Rupali"]

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(WINDOW_TITLE)
        self.geometry("1100x780"); self.minsize(960, 660)
        self.s = settings_store.load()
        self.q = queue.Queue(); self.busy = False; self._after_id = None
        fams = set(tkfont.families())
        self.ui_font = next((f for f in FONT_CANDIDATES if f in fams), "TkDefaultFont")
        self.bijoy_font = "SutonnyMJ" if "SutonnyMJ" in fams else None
        self.direction = tk.StringVar(value="b2u")
        self.P = DARK if self.s.get("theme") == "dark" else LIGHT
        self.raw = []                                   # plain tk widgets that must be re-coloured on theme change
        self.about = load_about()
        self._build()
        self.apply_theme()
        self._poll_id = self.after(120, self._poll)
        self.bind_all("<Control-Return>", lambda e: self._convert_text())
        self.protocol("WM_DELETE_WINDOW", self._close)

    # ------------------------------------------------------------------ theme
    def apply_theme(self):
        P = self.P; st = ttk.Style(self)
        try: st.theme_use("clam")
        except tk.TclError: pass
        f = (self.ui_font, 11)
        st.configure(".", font=f, background=P["bg"], foreground=P["ink"], bordercolor=P["border"], focuscolor=P["accent"])
        st.configure("TFrame", background=P["bg"]); st.configure("Card.TFrame", background=P["card"])
        st.configure("TLabel", background=P["bg"], foreground=P["ink"], font=f)
        st.configure("Card.TLabel", background=P["card"], foreground=P["ink"])
        st.configure("CardBold.TLabel", background=P["card"], foreground=P["ink"], font=(self.ui_font, 11, "bold"))
        st.configure("CardMuted.TLabel", background=P["card"], foreground=P["muted"], font=(self.ui_font, 10))
        st.configure("Head.TLabel", background=P["bg"], foreground=P["muted"], font=(self.ui_font, 11, "bold"))
        st.configure("TButton", padding=(14, 8), font=f, background=P["btn"], foreground=P["ink"], borderwidth=0, relief="flat")
        st.map("TButton", background=[("active", P["btn_a"]), ("disabled", P["btn"])], foreground=[("disabled", P["muted"])])
        st.configure("Accent.TButton", background=P["accent"], foreground="#FFFFFF", font=(self.ui_font, 11, "bold"), padding=(18, 9))
        st.map("Accent.TButton", background=[("active", P["accent_d"]), ("disabled", P["accent_dis"])], foreground=[("disabled", "#E8F4F5")])
        st.configure("Seg.Toolbutton", font=(self.ui_font, 11, "bold"), padding=(18, 8), background=P["btn"], foreground=P["ink"], borderwidth=0, relief="flat")
        st.map("Seg.Toolbutton", background=[("selected", P["accent"]), ("active", P["btn_a"])], foreground=[("selected", "#FFFFFF")])
        st.configure("TNotebook", background=P["bg"], borderwidth=0, tabmargins=(0, 6, 0, 0))
        st.configure("TNotebook.Tab", font=(self.ui_font, 11, "bold"), padding=(18, 9), background=P["tab"], foreground=P["muted"], borderwidth=0)
        st.map("TNotebook.Tab", background=[("selected", P["card"])], foreground=[("selected", P["accent"])])
        st.configure("TCheckbutton", background=P["card"], foreground=P["ink"], font=f)
        st.configure("TRadiobutton", background=P["card"], foreground=P["ink"], font=f)
        st.map("TCheckbutton", background=[("active", P["card"])]); st.map("TRadiobutton", background=[("active", P["card"])])
        st.configure("TEntry", fieldbackground=P["input"], foreground=P["ink"], insertcolor=P["ink"], bordercolor=P["border"], padding=6)
        st.configure("TCombobox", fieldbackground=P["input"], foreground=P["ink"], arrowcolor=P["muted"], bordercolor=P["border"], padding=5)
        st.map("TCombobox", fieldbackground=[("readonly", P["input"])])
        self.option_add("*TCombobox*Listbox.background", P["input"]); self.option_add("*TCombobox*Listbox.foreground", P["ink"])
        self.option_add("*TCombobox*Listbox.selectBackground", P["accent"]); self.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
        st.configure("Horizontal.TProgressbar", troughcolor=P["tab"], background=P["accent"], bordercolor=P["tab"], lightcolor=P["accent"], darkcolor=P["accent"], thickness=10)
        st.configure("TScrollbar", background=P["btn"], troughcolor=P["bg"], bordercolor=P["bg"], arrowcolor=P["muted"])
        st.map("TScrollbar", background=[("active", P["btn_a"])])
        st.configure("Treeview", font=(self.ui_font, 10), rowheight=28, background=P["card"], fieldbackground=P["card"], foreground=P["ink"], bordercolor=P["border"])
        st.configure("Treeview.Heading", font=(self.ui_font, 10, "bold"), background=P["tab"], foreground=P["ink"], borderwidth=0)
        st.map("Treeview", background=[("selected", P["accent"])], foreground=[("selected", "#FFFFFF")])
        self.configure(bg=P["bg"])
        for w, kind in self.raw:
            try:
                if kind == "input": w.configure(bg=P["input"], fg=P["ink"], insertbackground=P["ink"], selectbackground=P["select"], selectforeground=P["ink"], highlightbackground=P["border"], highlightcolor=P["accent"])
                elif kind == "plain": w.configure(bg=P["card"], fg=P["ink"], insertbackground=P["ink"], selectbackground=P["select"])
                elif kind == "status": w.configure(bg=P["status"]); [c.configure(bg=P["status"], fg=P["muted"]) for c in w.winfo_children()]
            except tk.TclError: pass
        if hasattr(self, "tree"):
            self.tree.tag_configure("odd", background=P["row2"]); self.tree.tag_configure("ok", foreground=P["ok"]); self.tree.tag_configure("bad", foreground=P["err"])
        self._draw_header()

    def set_theme(self, mode):
        """mode: 'light' | 'dark' | 'auto' (auto = light in this window)"""
        self.s["theme"] = mode if mode in ("light", "dark", "auto") else "auto"
        self.P = DARK if self.s["theme"] == "dark" else LIGHT
        self.apply_theme(); settings_store.save(self.s)

    def _draw_header(self, _e=None):
        c = self.header; w = max(c.winfo_width(), 400); h = 104
        c.delete("all")
        r1, g1, b1 = [int(self.P["h1"][i:i + 2], 16) for i in (1, 3, 5)]; r2, g2, b2 = [int(self.P["h2"][i:i + 2], 16) for i in (1, 3, 5)]
        steps = 90
        for i in range(steps):
            t = i / (steps - 1)
            col = "#%02x%02x%02x" % (int(r1 + (r2 - r1) * t), int(g1 + (g2 - g1) * t), int(b1 + (b2 - b1) * t))
            c.create_rectangle(w * i / steps, 0, w * (i + 1) / steps + 1, h, fill=col, outline=col)
        c.create_text(28, 38, text=APP_NAME, anchor="w", fill="#FFFFFF", font=(self.ui_font, 26, "bold"))
        c.create_text(28, 78, text=SUBTITLE, anchor="w", fill=self.P["h_sub"], font=(self.ui_font, 11))
        c.create_window(w - 22, 30, window=self.btn_about, anchor="e")

    # ------------------------------------------------------------------ layout
    def _build(self):
        self.status = tk.StringVar(value="প্রস্তুত")
        self.header = tk.Canvas(self, height=104, highlightthickness=0, bd=0)
        self.header.pack(fill="x"); self.header.bind("<Configure>", self._draw_header)
        self.btn_about = ttk.Button(self.header, text="ⓘ  পরিচিতি", command=self.show_about)
        bar = ttk.Frame(self); bar.pack(fill="x", padx=20, pady=(14, 0))
        ttk.Label(bar, text="দিক", style="Head.TLabel").pack(side="left", padx=(0, 10))
        ttk.Radiobutton(bar, text="বিজয় → ইউনিকোড", value="b2u", variable=self.direction, style="Seg.Toolbutton", command=self._dir_changed).pack(side="left")
        ttk.Radiobutton(bar, text="ইউনিকোড → বিজয়", value="u2b", variable=self.direction, style="Seg.Toolbutton", command=self._dir_changed).pack(side="left", padx=(6, 0))
        ttk.Button(bar, text="⇄  উল্টে দিন", command=self._swap).pack(side="left", padx=14)
        self.nb = ttk.Notebook(self); self.nb.pack(fill="both", expand=True, padx=20, pady=12)
        self._tab_text(); self._tab_file(); self._tab_folder(); self._tab_settings()
        sb = tk.Frame(self); sb.pack(fill="x", side="bottom"); self.raw.append((sb, "status"))
        tk.Label(sb, text=("নির্মাতা: " + self.about["name"]) if self.about.get("name") else "", font=(self.ui_font, 10)).pack(side="right", padx=16, pady=6)
        tk.Label(sb, textvariable=self.status, font=(self.ui_font, 10), anchor="w").pack(side="left", fill="x", expand=True, padx=16, pady=6)

    def _textbox(self, parent, r, c, kind="input", **grid):
        fr = ttk.Frame(parent, style="Card.TFrame"); fr.grid(row=r, column=c, sticky="nsew", **grid)
        fr.rowconfigure(0, weight=1); fr.columnconfigure(0, weight=1)
        t = tk.Text(fr, wrap="word", font=(self.ui_font, 13), relief="flat", bd=0, highlightthickness=1, padx=12, pady=10, undo=True)
        sc = ttk.Scrollbar(fr, command=t.yview); t.configure(yscrollcommand=sc.set)
        t.grid(row=0, column=0, sticky="nsew"); sc.grid(row=0, column=1, sticky="ns")
        self.raw.append((t, kind)); return t

    # ---- text tab
    def _tab_text(self):
        tab = ttk.Frame(self.nb, style="Card.TFrame"); self.nb.add(tab, text="  ✎  টেক্সট  ")
        tab.columnconfigure(0, weight=1); tab.columnconfigure(1, weight=1); tab.rowconfigure(1, weight=1)
        self.lbl_in = ttk.Label(tab, style="CardBold.TLabel"); self.lbl_in.grid(row=0, column=0, sticky="w", padx=18, pady=(16, 6))
        self.lbl_out = ttk.Label(tab, style="CardBold.TLabel"); self.lbl_out.grid(row=0, column=1, sticky="w", padx=18, pady=(16, 6))
        self.t_in = self._textbox(tab, 1, 0, padx=(18, 8), pady=2); self.t_out = self._textbox(tab, 1, 1, padx=(8, 18), pady=2)
        self.t_in.bind("<<Modified>>", self._on_modified)
        row = ttk.Frame(tab, style="Card.TFrame"); row.grid(row=2, column=0, columnspan=2, sticky="ew", padx=18, pady=(10, 4))
        ttk.Button(row, text="রূপান্তর করুন", style="Accent.TButton", command=self._convert_text).pack(side="left")
        ttk.Button(row, text="পেস্ট", command=self._paste).pack(side="left", padx=(10, 0))
        ttk.Button(row, text="ফলাফল কপি", command=self._copy_out).pack(side="left", padx=(10, 0))
        ttk.Button(row, text="মুছুন", command=self._clear_text).pack(side="left", padx=(10, 0))
        self.auto = tk.BooleanVar(value=True)
        ttk.Checkbutton(row, text="লেখার সাথে সাথে রূপান্তর", variable=self.auto).pack(side="left", padx=18)
        self.text_note = ttk.Label(tab, style="CardMuted.TLabel", wraplength=1000, justify="left"); self.text_note.grid(row=3, column=0, columnspan=2, sticky="w", padx=18, pady=(0, 14))
        self._dir_changed()

    def _dir_changed(self):
        b2u = self.direction.get() == "b2u"
        self.lbl_in.configure(text="বিজয় লেখা  (এখানে পেস্ট করুন)" if b2u else "ইউনিকোড লেখা  (এখানে লিখুন বা পেস্ট করুন)")
        self.lbl_out.configure(text="ইউনিকোড ফলাফল" if b2u else "বিজয় ফলাফল")
        bf = (self.bijoy_font, 13) if self.bijoy_font else ("Consolas", 12)
        uf = (self.ui_font, 13)
        self.t_in.configure(font=bf if b2u else uf); self.t_out.configure(font=uf if b2u else bf)
        note = ""
        if not self.bijoy_font:
            note = "ℹ  আপনার পিসিতে SutonnyMJ ফন্ট না থাকায় বিজয় অংশ ইংরেজি অক্ষরের মতো দেখাচ্ছে — এটাই স্বাভাবিক, রূপান্তরে সমস্যা নেই।"
        if not b2u: note += ("   " if note else "") + "ℹ  বিজয় ফলাফল Word-এ পেস্ট করে ফন্ট SutonnyMJ করে নিন।"
        self.text_note.configure(text=note); self._convert_text()

    def _swap(self):
        txt = self.t_out.get("1.0", "end-1c")
        self.direction.set("u2b" if self.direction.get() == "b2u" else "b2u")
        self.t_in.delete("1.0", "end"); self.t_in.insert("1.0", txt); self._dir_changed()

    def _on_modified(self, _e=None):
        if self.t_in.edit_modified():
            self.t_in.edit_modified(False)
            if self.auto.get():
                if self._after_id: self.after_cancel(self._after_id)
                self._after_id = self.after(250, self._convert_text)          # wait until typing pauses

    def _convert_text(self):
        self._after_id = None
        src = self.t_in.get("1.0", "end-1c"); notes = []
        try:
            out = bijoy_to_unicode(src, self.s["tidy_spaces"], self.s["protect_english"], notes) if self.direction.get() == "b2u" else unicode_to_bijoy(src, notes)
        except Exception as e:
            self.status.set("রূপান্তরে সমস্যা: %s" % e); return
        self.t_out.delete("1.0", "end"); self.t_out.insert("1.0", out)
        amb = sum(1 for n in notes if n[0] == "ambiguous-reph")
        msg = "%d অক্ষর → %d অক্ষর" % (len(src), len(out))
        if amb: msg += "   •   %d জায়গায় রেফ অস্পষ্ট ছিল (একটা বেছে নেওয়া হয়েছে) — শব্দ মিলিয়ে দেখুন" % amb
        self.status.set(msg)

    def _paste(self):
        try: txt = self.clipboard_get()
        except tk.TclError: return
        self.t_in.delete("1.0", "end"); self.t_in.insert("1.0", txt)
    def _copy_out(self):
        self.clipboard_clear(); self.clipboard_append(self.t_out.get("1.0", "end-1c")); self.status.set("ফলাফল কপি হয়েছে ✔")
    def _clear_text(self): self.t_in.delete("1.0", "end"); self.t_out.delete("1.0", "end")

    # ---- single file tab
    def _tab_file(self):
        tab = ttk.Frame(self.nb, style="Card.TFrame"); self.nb.add(tab, text="  📄  একটি ফাইল  ")
        tab.columnconfigure(1, weight=1); tab.rowconfigure(5, weight=1)
        ttk.Label(tab, text="ফাইল (.docx বা .txt)", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=18, pady=(20, 4))
        self.f_path = tk.StringVar(); self.f_out = tk.StringVar()
        ttk.Entry(tab, textvariable=self.f_path).grid(row=0, column=1, sticky="ew", pady=(20, 4))
        ttk.Button(tab, text="বাছাই…", command=self._pick_file).grid(row=0, column=2, padx=18, pady=(20, 4))
        ttk.Label(tab, text="ফলাফল সেভ হবে", style="Card.TLabel").grid(row=1, column=0, sticky="w", padx=18, pady=4)
        ttk.Entry(tab, textvariable=self.f_out).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Button(tab, text="বদলান…", command=self._pick_out).grid(row=1, column=2, padx=18, pady=4)
        ttk.Label(tab, text="মূল ফাইল কখনো বদলানো বা মুছে ফেলা হয় না। একই নামের ফাইল থাকলে নামের শেষে নম্বর যোগ হয়।", style="CardMuted.TLabel").grid(row=2, column=0, columnspan=3, sticky="w", padx=18, pady=(2, 10))
        self.btn_file = ttk.Button(tab, text="ফাইল রূপান্তর করুন", style="Accent.TButton", command=self._run_file)
        self.btn_file.grid(row=3, column=0, columnspan=2, sticky="w", padx=18, pady=6)
        self.pb_file = ttk.Progressbar(tab, mode="indeterminate"); self.pb_file.grid(row=4, column=0, columnspan=3, sticky="ew", padx=18, pady=8)
        self.log_file = self._logbox(tab, 5, 3)
        ttk.Button(tab, text="ফলাফলের ফোল্ডার খুলুন", command=lambda: self._open_folder(self.f_out.get())).grid(row=6, column=0, sticky="w", padx=18, pady=(2, 16))

    def _logbox(self, parent, row, span):
        fr = ttk.Frame(parent, style="Card.TFrame"); fr.grid(row=row, column=0, columnspan=span, sticky="nsew", padx=18, pady=6)
        fr.rowconfigure(0, weight=1); fr.columnconfigure(0, weight=1)
        t = tk.Text(fr, height=8, wrap="word", font=(self.ui_font, 10), relief="flat", bd=0, highlightthickness=1, padx=10, pady=8, state="disabled")
        sc = ttk.Scrollbar(fr, command=t.yview); t.configure(yscrollcommand=sc.set)
        t.grid(row=0, column=0, sticky="nsew"); sc.grid(row=0, column=1, sticky="ns"); self.raw.append((t, "input")); return t
    def _log(self, box, msg):
        box.configure(state="normal"); box.insert("end", msg + "\n"); box.see("end"); box.configure(state="disabled")

    def _pick_file(self):
        p = filedialog.askopenfilename(initialdir=self.s.get("last_dir") or None, filetypes=[("Word / Text", "*.docx *.txt"), ("সব ফাইল", "*.*")])
        if p:
            self.f_path.set(p); self.s["last_dir"] = os.path.dirname(p); self.f_out.set(jobs.out_path_for(p, self.direction.get()))
    def _pick_out(self):
        p = filedialog.asksaveasfilename(initialfile=os.path.basename(self.f_out.get()), initialdir=os.path.dirname(self.f_out.get()) or None, defaultextension=os.path.splitext(self.f_path.get())[1])
        if p: self.f_out.set(p)

    def _run_file(self):
        if self.busy: return
        p = self.f_path.get().strip()
        if not p or not os.path.isfile(p): messagebox.showwarning("ফাইল নেই", "আগে একটি ফাইল বাছাই করুন।"); return
        d = self.direction.get(); out = self.f_out.get().strip() or jobs.out_path_for(p, d)
        if os.path.exists(out): out = jobs.out_path_for(p, d, os.path.dirname(out))
        self.f_out.set(out); self._set_busy(True, self.pb_file); self._log(self.log_file, "শুরু: " + os.path.basename(p))
        def work():
            try:
                o, r, rep = jobs.convert_file(p, d, self.s, out, self.s.get("save_report", True))
                self.q.put(("file_done", o, r, rep.stats, len(rep.flags)))
            except Exception as e: self.q.put(("error", self.log_file, str(e)))
        threading.Thread(target=work, daemon=True).start()

    # ---- folder tab
    def _tab_folder(self):
        tab = ttk.Frame(self.nb, style="Card.TFrame"); self.nb.add(tab, text="  📁  ফোল্ডার  ")
        tab.columnconfigure(1, weight=1); tab.rowconfigure(3, weight=1)
        ttk.Label(tab, text="ফোল্ডার", style="Card.TLabel").grid(row=0, column=0, sticky="w", padx=18, pady=(20, 4))
        self.d_path = tk.StringVar()
        ttk.Entry(tab, textvariable=self.d_path).grid(row=0, column=1, sticky="ew", pady=(20, 4))
        ttk.Button(tab, text="বাছাই…", command=self._pick_dir).grid(row=0, column=2, padx=18, pady=(20, 4))
        opt = ttk.Frame(tab, style="Card.TFrame"); opt.grid(row=1, column=0, columnspan=3, sticky="w", padx=18, pady=4)
        self.inc_sub = tk.BooleanVar(value=self.s.get("include_sub", False)); self.fmode = tk.StringVar(value=self.s.get("folder_mode", "suffix"))
        ttk.Checkbutton(opt, text="সাব-ফোল্ডারসহ", variable=self.inc_sub, command=self._scan_dir).pack(side="left")
        ttk.Radiobutton(opt, text="একই ফোল্ডারে (নামের শেষে _unicode/_bijoy)", value="suffix", variable=self.fmode).pack(side="left", padx=18)
        ttk.Radiobutton(opt, text="আলাদা 'converted' ফোল্ডারে", value="sub", variable=self.fmode).pack(side="left")
        row = ttk.Frame(tab, style="Card.TFrame"); row.grid(row=2, column=0, columnspan=3, sticky="w", padx=18, pady=8)
        self.btn_dir = ttk.Button(row, text="সব ফাইল রূপান্তর করুন", style="Accent.TButton", command=self._run_dir); self.btn_dir.pack(side="left")
        ttk.Button(row, text="তালিকা নতুন করুন", command=self._scan_dir).pack(side="left", padx=10)
        self.tree = ttk.Treeview(tab, columns=("name", "status"), show="headings", height=9)
        self.tree.heading("name", text="ফাইল"); self.tree.heading("status", text="অবস্থা")
        self.tree.column("name", width=640); self.tree.column("status", width=240)
        self.tree.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=18, pady=6)
        self.pb_dir = ttk.Progressbar(tab, mode="determinate"); self.pb_dir.grid(row=4, column=0, columnspan=3, sticky="ew", padx=18, pady=6)
        self.log_dir = self._logbox(tab, 5, 3)
        ttk.Button(tab, text="ফলাফলের ফোল্ডার খুলুন", command=lambda: self._open_folder(self.d_path.get(), True)).grid(row=6, column=0, sticky="w", padx=18, pady=(2, 16))
        self.dir_files = []

    def _pick_dir(self):
        d = filedialog.askdirectory(initialdir=self.s.get("last_dir") or None)
        if d: self.d_path.set(d); self.s["last_dir"] = d; self._scan_dir()
    def _scan_dir(self):
        self.tree.delete(*self.tree.get_children()); self.dir_files = []
        d = self.d_path.get().strip()
        if not d or not os.path.isdir(d): return
        try: self.dir_files = jobs.list_files(d, self.inc_sub.get())
        except OSError as e: self.status.set("ফোল্ডার পড়া যায়নি: %s" % e); return
        for i, f in enumerate(self.dir_files):
            self.tree.insert("", "end", iid=f, values=(os.path.relpath(f, d), "অপেক্ষায়"), tags=("odd",) if i % 2 else ())
        self.status.set("%d টি ফাইল পাওয়া গেছে (.docx/.txt)" % len(self.dir_files))
    def _run_dir(self):
        if self.busy: return
        if not self.dir_files: self._scan_dir()
        if not self.dir_files: messagebox.showinfo("ফাইল নেই", "এই ফোল্ডারে রূপান্তরযোগ্য ফাইল পাওয়া যায়নি।"); return
        d = self.direction.get(); self._set_busy(True, None)
        self.pb_dir.configure(maximum=len(self.dir_files), value=0)
        files = list(self.dir_files); mode = self.fmode.get()
        def work():
            ok = bad = 0
            for i, f in enumerate(files, 1):
                try:
                    od = os.path.join(os.path.dirname(f), "converted") if mode == "sub" else None
                    o = jobs.out_path_for(f, d, od)
                    out, r, rep = jobs.convert_file(f, d, self.s, o, self.s.get("save_report", True))
                    ok += 1; self.q.put(("dir_item", f, "✔ " + os.path.basename(out), rep.stats["runs_converted"], len(rep.flags), i, True))
                except Exception as e:
                    bad += 1; self.q.put(("dir_item", f, "✖ " + str(e)[:70], 0, 0, i, False))
            self.q.put(("dir_done", ok, bad))
        threading.Thread(target=work, daemon=True).start()

    # ---- settings tab
    def _tab_settings(self):
        tab = ttk.Frame(self.nb, style="Card.TFrame"); self.nb.add(tab, text="  ⚙  সেটিংস  ")
        tab.columnconfigure(1, weight=1); r = 0
        self.v_theme = tk.StringVar(value=self.s.get("theme", "auto"))
        ttk.Label(tab, text="থিম", style="CardBold.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=(20, 4))
        fr0 = ttk.Frame(tab, style="Card.TFrame"); fr0.grid(row=r, column=1, sticky="w", pady=(20, 4))
        for t, v in (("☀ দিন", "light"), ("☾ রাত", "dark"), ("◐ স্বয়ংক্রিয়", "auto")):
            ttk.Radiobutton(fr0, text=t, value=v, variable=self.v_theme, style="Seg.Toolbutton", command=lambda: self.set_theme(self.v_theme.get())).pack(side="left", padx=(0, 6))
        r += 1
        self.v_font = tk.StringVar(value=self.s["unicode_font"]); self.v_bfont = tk.StringVar(value=self.s["bijoy_font"])
        ttk.Label(tab, text="ইউনিকোড ফন্ট (রূপান্তরিত লেখায়)", style="Card.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=4)
        ttk.Combobox(tab, textvariable=self.v_font, values=UNI_FONTS, width=28).grid(row=r, column=1, sticky="w", pady=4); r += 1
        ttk.Label(tab, text="বিজয় ফন্ট (ইউনিকোড → বিজয় করলে)", style="Card.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=4)
        ttk.Combobox(tab, textvariable=self.v_bfont, values=["SutonnyMJ", "SutonnyEMJ", "AdarshaLipi"], width=28).grid(row=r, column=1, sticky="w", pady=4); r += 1
        self.v_tidy = tk.BooleanVar(value=self.s["tidy_spaces"]); self.v_prot = tk.BooleanVar(value=self.s["protect_english"]); self.v_rep = tk.BooleanVar(value=self.s.get("save_report", True))
        for var, text in ((self.v_tidy, "ঃ ও ।-এর আগের বাড়তি স্পেস মুছুন (যেমন 'বিষয় ঃ' → 'বিষয়ঃ')"),
                          (self.v_prot, "বিজয় রানের ভেতরে থাকা পরিচিত ইংরেজি শব্দ (Navy blue, oppo …) ইংরেজিই রাখুন"),
                          (self.v_rep, "প্রতিটি ফাইলের পাশে রিপোর্ট ফাইল (_report.txt) সেভ করুন")):
            ttk.Checkbutton(tab, text=text, variable=var).grid(row=r, column=0, columnspan=2, sticky="w", padx=18, pady=4); r += 1
        self.v_nofont = tk.StringVar(value=self.s["nofont_mode"]); self.v_weak = tk.StringVar(value=self.s["weak_digits"])
        ttk.Label(tab, text="ফন্ট ঠিক করা নেই এমন লেখা:", style="CardBold.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=(14, 2)); r += 1
        fr = ttk.Frame(tab, style="Card.TFrame"); fr.grid(row=r, column=0, columnspan=2, sticky="w", padx=34); r += 1
        for t, v in (("স্বয়ংক্রিয় (প্রস্তাবিত)", "auto"), ("সবসময় বিজয় ধরুন", "always"), ("কখনো না", "never")):
            ttk.Radiobutton(fr, text=t, value=v, variable=self.v_nofont).pack(side="left", padx=(0, 18))
        ttk.Label(tab, text="বিজয় লেখার পাশের সংখ্যা (ফন্ট ছাড়া):", style="CardBold.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=(14, 2)); r += 1
        fr2 = ttk.Frame(tab, style="Card.TFrame"); fr2.grid(row=r, column=0, columnspan=2, sticky="w", padx=34); r += 1
        for t, v in (("বাংলা সংখ্যায় (প্রস্তাবিত)", "follow"), ("ইংরেজি সংখ্যাই থাকুক", "keep")):
            ttk.Radiobutton(fr2, text=t, value=v, variable=self.v_weak).pack(side="left", padx=(0, 18))
        ttk.Label(tab, text="বিজয় ফন্টের নামের তালিকা (কমা দিয়ে)", style="CardBold.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=(14, 2)); r += 1
        self.v_list = tk.StringVar(value=", ".join(self.s["bijoy_fonts"]))
        ttk.Entry(tab, textvariable=self.v_list).grid(row=r, column=0, columnspan=2, sticky="ew", padx=18, pady=2); r += 1
        ttk.Label(tab, text="নির্মাতার পরিচিতি", style="CardBold.TLabel").grid(row=r, column=0, sticky="w", padx=18, pady=(14, 2)); r += 1
        fr3 = ttk.Frame(tab, style="Card.TFrame"); fr3.grid(row=r, column=0, columnspan=2, sticky="w", padx=18); r += 1
        ttk.Button(fr3, text="পরিচিতির তথ্য বদলান (Notepad)", command=self._edit_about).pack(side="left")
        ttk.Label(fr3, text="সেভ করে ⓘ পরিচিতি আবার খুলুন", style="CardMuted.TLabel").pack(side="left", padx=12)
        ttk.Button(tab, text="সেটিংস সংরক্ষণ", style="Accent.TButton", command=self._save_settings).grid(row=r, column=0, sticky="w", padx=18, pady=18)

    def _save_settings(self):
        self.s.update(unicode_font=self.v_font.get().strip() or "Nikosh", bijoy_font=self.v_bfont.get().strip() or "SutonnyMJ",
                      tidy_spaces=self.v_tidy.get(), protect_english=self.v_prot.get(), save_report=self.v_rep.get(),
                      nofont_mode=self.v_nofont.get(), weak_digits=self.v_weak.get(),
                      bijoy_fonts=[x.strip() for x in self.v_list.get().split(",") if x.strip()],
                      include_sub=self.inc_sub.get(), folder_mode=self.fmode.get())
        settings_store.save(self.s); self.status.set("সেটিংস সংরক্ষিত ✔"); self._convert_text()

    # ---- compact About pop-up (opened from the small button in the header)
    def _edit_about(self):
        try:
            p = editable_about_path()
            if sys.platform.startswith("win"): subprocess.Popen(["notepad.exe", p])
            else: webbrowser.open("file://" + p)
            self.status.set("ফাইলটি খুলেছে: %s — তথ্য লিখে সেভ করুন।" % p)
        except Exception as e:
            self.status.set("ফাইল খোলা যায়নি: %s" % e)

    def show_about(self):
        P = self.P; a = load_about(); f = self.ui_font
        if getattr(self, "_about_win", None) and self._about_win.winfo_exists(): self._about_win.destroy()
        w = self._about_win = tk.Toplevel(self); w.title("পরিচিতি"); w.configure(bg=P["card"]); w.resizable(False, False); w.transient(self)
        box = tk.Frame(w, bg=P["card"], padx=22, pady=18); box.pack()
        def lab(text, size=11, bold=False, color=None, italic=False, pady=2):
            weight = "bold" if bold else "normal"; style = " italic" if italic else ""
            l = tk.Label(box, text=text, bg=P["card"], fg=color or P["ink"], font=(f, size, weight + style), wraplength=360, justify="left", anchor="w")
            l.pack(fill="x", pady=pady); return l
        lab(APP_NAME, 20, True, P["accent"]); lab("সংস্করণ %s  •  বিজয় ⇄ ইউনিকোড কনভার্টার" % VERSION, 10, color=P["muted"], pady=(0, 8))
        if a.get("name"): lab(a["name"], 12, True)
        line = " • ".join(x for x in (a.get("role"), a.get("organization")) if x)
        if line: lab(line)
        if a.get("bio"): lab(a["bio"], pady=4)
        for c in a.get("contacts", []):
            val = str(c["value"]); l = lab(("%s: %s" % (c.get("label"), val)) if c.get("label") else val)
            if val.startswith(("http://", "https://")): l.configure(fg=P["accent"], cursor="hand2"); l.bind("<Button-1>", lambda e, v=val: webbrowser.open(v))
        for ln in a.get("lines", []): lab(str(ln))
        if a.get("message"): lab(a["message"], 10, color=P["muted"], italic=True, pady=(10, 2))
        row = tk.Frame(box, bg=P["card"]); row.pack(fill="x", pady=(12, 0))
        ttk.Button(row, text="তথ্য বদলান", command=lambda: (w.destroy(), self._edit_about())).pack(side="left")
        ttk.Button(row, text="বন্ধ", style="Accent.TButton", command=w.destroy).pack(side="right")
        w.bind("<Escape>", lambda e: w.destroy())
        self.update_idletasks(); x = self.winfo_rootx() + self.winfo_width() - 420; y = self.winfo_rooty() + 70
        w.geometry("+%d+%d" % (max(x, 0), y)); w.focus_set()

    # ------------------------------------------------------------------ plumbing
    def _set_busy(self, b, pb):
        self.busy = b
        for w in (self.btn_file, self.btn_dir): w.configure(state="disabled" if b else "normal")
        if pb is not None:
            if b: pb.start(12)
            else: pb.stop()
    def _poll(self):
        try:
            while True:
                m = self.q.get_nowait(); k = m[0]
                if k == "file_done":
                    _, o, r, st, nf = m; self._set_busy(False, self.pb_file)
                    self._log(self.log_file, "✔ সম্পন্ন: %s\n   রূপান্তরিত অংশ: %d  •  মন্তব্য/সতর্কতা: %d%s" % (o, st["runs_converted"], nf, ("\n   রিপোর্ট: " + r) if r else ""))
                    self.status.set("ফাইল রূপান্তর সম্পন্ন ✔")
                elif k == "error":
                    self._set_busy(False, self.pb_file); self._log(m[1], "✖ ত্রুটি: " + m[2]); self.status.set("ত্রুটি হয়েছে — বিস্তারিত লগে দেখুন")
                elif k == "dir_item":
                    _, f, stt, conv, nf, i, good = m
                    if self.tree.exists(f):
                        self.tree.set(f, "status", stt)
                        self.tree.item(f, tags=tuple(t for t in self.tree.item(f, "tags") if t in ("odd",)) + (("ok",) if good else ("bad",)))
                    self.pb_dir.configure(value=i); self._log(self.log_dir, "%s  —  অংশ: %d, মন্তব্য: %d" % (stt, conv, nf))
                elif k == "dir_done":
                    self._set_busy(False, None); self.status.set("ফোল্ডার রূপান্তর শেষ: %d সফল, %d ব্যর্থ" % (m[1], m[2]))
        except queue.Empty: pass
        self._poll_id = self.after(120, self._poll)
    def _open_folder(self, path, is_dir=False):
        d = path if (is_dir and os.path.isdir(path)) else os.path.dirname(path or "")
        if not d or not os.path.isdir(d): return
        try:
            if sys.platform.startswith("win"): os.startfile(d)
            elif sys.platform == "darwin": subprocess.Popen(["open", d])
            else: subprocess.Popen(["xdg-open", d])
        except Exception: pass
    def _close(self):
        try: self._save_settings()
        except Exception: pass
        for aid in (getattr(self, "_poll_id", None), self._after_id):
            if aid:
                try: self.after_cancel(aid)
                except Exception: pass
        self.destroy()

def main():
    try:                                    # crisp text on high-DPI Windows screens (not available on Windows 7: ignored)
        import ctypes; ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception: pass
    App().mainloop()

if __name__ == "__main__":
    main()
