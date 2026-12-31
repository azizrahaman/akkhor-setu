# -*- coding: utf-8 -*-
"""Name, tagline and the editable 'About' information of the app."""
import json, os, sys

APP_NAME = "অক্ষরসেতু"
APP_NAME_EN = "AkkhorSetu"
VERSION = "1.1.0"
SUBTITLE = "বিজয়ের পুরোনো অক্ষর, ইউনিকোডের নতুন আলো — নির্ভুল, নিরাপদ, আপনার নিজের পিসিতেই।"
WINDOW_TITLE = "অক্ষরসেতু  •  বিজয় ⇄ ইউনিকোড"

DEFAULT_ABOUT = {
    "name": "",             # your name
    "role": "",             # e.g. a short description of yourself
    "organization": "",     # optional
    "bio": "",              # optional short paragraph about you / why you built this
    "contacts": [],         # optional: [{"label": "ইমেইল", "value": "you@example.com"}, ...]
    "lines": [],            # optional extra plain lines
    "message": "বাংলা ভাষার জন্য, যত্ন করে বানানো একটি ছোট সহায়ক।",
    "photo": "",            # optional file name (png/jpg/gif) placed next to about.json
}

def _exe_dir():
    return os.path.dirname(os.path.abspath(sys.argv[0])) if sys.argv and sys.argv[0] else os.path.dirname(os.path.abspath(__file__))

def appdata_dir():
    base = os.environ.get("APPDATA")
    return os.path.join(base, "AkkhorSetu") if base else os.path.join(os.path.expanduser("~"), ".akkhorsetu")

def _candidates():
    here = os.path.dirname(os.path.abspath(__file__))
    return [os.path.join(appdata_dir(), "about.json"), os.path.join(_exe_dir(), "about.json"),
            os.path.join(here, "about.json"), os.path.join(os.getcwd(), "about.json")]

def about_file():
    for p in _candidates():
        if os.path.isfile(p): return p
    return None

def load_about():
    data = json.loads(json.dumps(DEFAULT_ABOUT))
    p = about_file()
    if p:
        try:
            with open(p, encoding="utf-8-sig") as f: loaded = json.load(f)
            for k in DEFAULT_ABOUT:
                if k in loaded: data[k] = loaded[k]
            data["_dir"] = os.path.dirname(p)
        except Exception:
            pass
    for k in ("name", "role", "organization", "bio", "message", "photo"):
        if not isinstance(data.get(k), str): data[k] = str(data.get(k) or "")
    if not isinstance(data.get("lines"), list): data["lines"] = [str(data["lines"])]
    if not isinstance(data.get("contacts"), list): data["contacts"] = []
    data["contacts"] = [c for c in data["contacts"] if isinstance(c, dict) and str(c.get("value", "")).strip()]
    return data

def editable_about_path():
    """A copy of about.json the user may edit (created on first use) - works even when the app is installed under Program Files."""
    target = os.path.join(appdata_dir(), "about.json")
    if not os.path.isfile(target):
        os.makedirs(os.path.dirname(target), exist_ok=True)
        template = json.loads(json.dumps(DEFAULT_ABOUT))
        src = about_file()
        if src:
            try:
                with open(src, encoding="utf-8-sig") as f:
                    template.update({k: v for k, v in json.load(f).items() if k in DEFAULT_ABOUT})
            except Exception: pass
        if not template["contacts"]:
            template["contacts"] = [{"label": "ইমেইল", "value": ""}, {"label": "ফেসবুক / ওয়েবসাইট", "value": ""}]
        with open(target, "w", encoding="utf-8") as f: json.dump(template, f, ensure_ascii=False, indent=2)
    return target
