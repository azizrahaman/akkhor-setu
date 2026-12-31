# -*- coding: utf-8 -*-
"""AkkhorSetu.  Default: browser interface in its own app window.  --desktop: classic Tk window.  --web: normal browser tab."""
import sys

def _arg(name, default=""):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv and sys.argv.index(name) + 1 < len(sys.argv) else default

if __name__ == "__main__":
    if "--pick" in sys.argv:                                   # helper mode: native file / folder dialog
        from bijoy_tool.web_ui import pick_dialog
        pick_dialog(_arg("--pick", "file"), _arg("--out"), _arg("--init"))
    elif "--desktop" in sys.argv:
        from bijoy_tool.app import main
        main()
    elif "--web" in sys.argv:
        from bijoy_tool.web_ui import run
        run(app_window=False, autoexit=False)
    else:
        from bijoy_tool.web_ui import run
        run()
