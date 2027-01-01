<div align="center">

# 🌉 অক্ষরসেতু
### AkkhorSetu — Bijoy ⇄ Unicode Converter

**বিজয় থেকে ইউনিকোড, ইউনিকোড থেকে বিজয় — সম্পূর্ণ অফলাইনে।**
*A free, fully offline Windows tool that converts Bangla text between Bijoy (ANSI / SutonnyMJ) and Unicode.*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Release](https://img.shields.io/github/v/release/azizrahaman/akkhor-setu)](https://github.com/azizrahaman/akkhor-setu/releases)
[![Offline](https://img.shields.io/badge/100%25-offline-blue)](#-privacy)
[![Windows](https://img.shields.io/badge/Windows-7%20%7C%2010%20%7C%2011-0078D6)](#-download)

### ⬇️ [Download AkkhorSetu.exe](https://github.com/azizrahaman/akkhor-setu/releases/latest) — no installation needed.

**সাধারণ ব্যবহারকারী: [Releases](https://github.com/azizrahaman/akkhor-setu/releases) থেকে AkkhorSetu.exe ডাউনলোড করে চালান, ইনস্টল লাগবে না।**

</div>

![AkkhorSetu demo: Bijoy text converted to Unicode](docs/demo-before-after.png)

---

## 🎯 Why it exists

Bangladesh's courts, police stations and government offices still hold decades of documents typed in Bijoy ANSI fonts, while modern systems require Unicode. AkkhorSetu — "অক্ষরসেতু", *letter bridge* — connects the two **without damaging the parts of a document that are already correct**.

> No internet · No account · No cloud · Documents never leave your PC

## ✨ What it does

| | |
|---|---|
| 🔤 **Run-by-run conversion** | In Word files only Bijoy-font text is converted; existing Unicode/English, tabs, tables, bold/underline and margins stay untouched |
| 🧩 **Correct conjuncts** | Re-orders pre-base vowels, reph, ya/ra-phala, candrabindu and split vowels — even when Word split one syllable over several runs |
| 🔢 **English stays English** | Words, IDs and numbers typed without a Bangla font are recognised and left alone |
| 📋 **Verification report** | A `_report.txt` beside every converted file (ambiguous reph, suspicious spellings, kept English words) so a human can verify |
| 📁 **Batch folders** | Typed text, single `.docx` / `.txt` files, or whole folders at once |
| 🪟 **Own app window** | Edge/Chrome engine, local only, so Bangla conjuncts always render correctly |
| 💻 **Old PCs welcome** | Portable `.exe` for Windows 7/10/11 (Python 3.8 — the last Python that runs on Windows 7) |

## ⬇️ Download

**সাধারণ ব্যবহারকারী:** [Releases](https://github.com/azizrahaman/akkhor-setu/releases/latest) থেকে **AkkhorSetu.exe** ডাউনলোড করে ডাবল-ক্লিক করুন। ইনস্টল লাগবে না, ইন্টারনেটও না।

## 👨‍💻 For developers

```bash
pip install -r requirements.txt
python main.py            # app window (browser engine, local only)
python main.py --desktop  # classic Tk window
python main.py --web      # same interface in a normal browser tab
python run_tests.py       # built-in self-check (72 checks)
python run_tests.py my_file.docx   # also check a real document (never modified)
```

Windows portable `.exe` + installer: double-click `make_release.bat` (needs Python 3.8 64-bit; see `BUILD_WINDOWS_bn.md`). A GitHub Actions workflow (`.github/workflows/build-windows.yml`) builds the Windows release automatically on every `v*` tag.

## 🇧🇩 বাংলা সংক্ষেপ

অক্ষরসেতু একটি ফ্রি, সম্পূর্ণ অফলাইন টুল — বিজয় (ANSI/SutonnyMJ) লেখা ইউনিকোডে এবং ইউনিকোড লেখা বিজয়ে রূপান্তর করে। Word ফাইলে শুধু বিজয় ফন্টের অংশটুকু বদলায়; আগে থেকে থাকা ইউনিকোড/ইংরেজি লেখা, টেবিল, বোল্ড/আন্ডারলাইন অপরিবর্তিত থাকে। প্রতিটি ফাইলের পাশে একটি রিপোর্ট তৈরি হয়, যাতে সন্দেহজনক বানান মানুষ যাচাই করতে পারে। ইন্টারনেট লাগে না, নথি আপনার পিসি ছেড়ে কোথাও যায় না।

বিস্তারিত: [README_বাংলা.md](README_%E0%A6%AC%E0%A6%BE%E0%A6%82%E0%A6%B2%E0%A6%BE.md)

## 🔒 Privacy

Everything runs on your own PC. No uploads, no telemetry, no network calls.

## 📝 Notes

* Typos in the source text are converted faithfully and listed in the report — the tool never silently "fixes" a document.
* Glyph table: derived from verified Bijoy documents plus a public reference table for rarely used codes.
* Add your own dictionary words in `user_words.txt` (one Unicode word per line) to resolve ambiguous reph spellings.

## 📜 License

MIT — see [LICENSE](LICENSE).

<div align="center">

*Built in Dhaka, for offices still full of Bijoy documents.*

</div>
