# AkkhorSetu — অক্ষরসেতু (Bijoy ⇄ Unicode Converter)

**সাধারণ ব্যবহারকারী: [Releases](https://github.com/azizrahaman/akkhor-setu/releases) থেকে AkkhorSetu.exe ডাউনলোড করে চালান, ইনস্টল লাগবে না।**

A free, fully **offline** desktop tool for Windows that converts Bangla text between **Bijoy (ANSI / SutonnyMJ)** and **Unicode** — typed text, single `.docx` / `.txt` files, or whole folders. No internet, no account, no cloud: documents never leave your PC.

Bangladesh's courts, police stations and government offices still hold decades of documents typed in Bijoy ANSI fonts, while modern systems require Unicode. AkkhorSetu bridges the two ("অক্ষরসেতু" = "letter bridge") without damaging the parts of a document that are already correct.

## What it does

* Works **run by run** in Word files: only Bijoy-font text is converted; existing Unicode / English text, tabs, tables, bold/underline and margins stay untouched.
* Re-orders pre-base vowels, reph, ya/ra-phala, candrabindu and split vowels — also when Word split one syllable over several runs.
* English words, IDs and numbers typed without a Bangla font are recognised and left alone.
* Writes a `_report.txt` next to every converted file (ambiguous reph, suspicious spellings, kept English words), so a human can verify before relying on the output.
* Opens in its **own app window** (Edge / Chrome engine, local only, so Bangla conjuncts always render correctly). Classic Tk window: `python main.py --desktop`.
* Portable `.exe` + installer build for Windows 7/10/11 (Python 3.8, the last Python that runs on Windows 7 — many office PCs still need it).

## Quick start

```
pip install -r requirements.txt
python main.py            # app window (browser engine, local only)
python main.py --desktop  # classic Tk window
python main.py --web      # same interface in a normal browser tab
python run_tests.py       # built-in self-check (72 checks)
python run_tests.py my_file.docx   # also check a real document (never modified)
```

Windows portable `.exe` + installer: double-click `make_release.bat` (needs Python 3.8 64-bit; see `BUILD_WINDOWS_bn.md`). A GitHub Actions workflow (`.github/workflows/build-windows.yml`) also builds the Windows release.

Full Bangla guide: [README_বাংলা.md](README_%E0%A6%AC%E0%A6%BE%E0%A6%82%E0%A6%B2%E0%A6%BE.md)

## বাংলা সংক্ষেপ

অক্ষরসেতু একটি ফ্রি, সম্পূর্ণ অফলাইন টুল — বিজয় (ANSI/SutonnyMJ) লেখা ইউনিকোডে এবং ইউনিকোড লেখা বিজয়ে রূপান্তর করে। Word ফাইলে শুধু বিজয় ফন্টের অংশটুকু বদলায়; আগে থেকে থাকা ইউনিকোড/ইংরেজি লেখা, টেবিল, বোল্ড/আন্ডারলাইন অপরিবর্তিত থাকে। প্রতিটি ফাইলের পাশে একটি রিপোর্ট তৈরি হয়, যাতে সন্দেহজনক বানান মানুষ যাচাই করতে পারে। ইন্টারনেট লাগে না, নথি আপনার পিসি ছেড়ে কোথাও যায় না। বিস্তারিত: [README_বাংলা.md](README_%E0%A6%AC%E0%A6%BE%E0%A6%82%E0%A6%B2%E0%A6%BE.md)

## Notes

* Typos in the source text are converted faithfully and listed in the report — the tool never silently "fixes" a document.
* Glyph table: derived from verified Bijoy documents plus a public reference table for rarely used codes.
* Add your own dictionary words in `user_words.txt` (one Unicode word per line) to resolve ambiguous reph spellings.

## License

MIT — see [LICENSE](LICENSE).
