# -*- coding: utf-8 -*-
import json, os
from .docx_io import DEFAULT_SETTINGS

def _path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, "AkkhorSetu") if os.environ.get("APPDATA") else base
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "settings.json" if os.environ.get("APPDATA") else ".akkhorsetu.json")

def load():
    s = dict(DEFAULT_SETTINGS); s.update({"save_report": True, "last_dir": "", "include_sub": False, "folder_mode": "suffix", "theme": "auto"})
    try:
        with open(_path(), encoding="utf-8") as f: s.update(json.load(f))
    except Exception: pass
    return s

def save(s):
    try:
        with open(_path(), "w", encoding="utf-8") as f: json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception: pass
