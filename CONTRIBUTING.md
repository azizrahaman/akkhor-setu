# Contributing to AkkhorSetu / অক্ষরসেতুতে অবদান

Thanks for helping! AkkhorSetu is a free, fully offline Bijoy ⇄ Unicode
converter for Windows, built for offices in Bangladesh that still hold
decades of Bijoy-typed documents.

## Ground rules

- **Fictional data only.** Never attach, commit, or paste real office/court/
  police documents, real names, NID/phone numbers, or case details — in
  issues, tests, screenshots, or PRs. Invent sample text instead.
- **Offline forever.** No network calls, telemetry, accounts, or cloud
  features. Documents must never leave the user's PC.
- **Never silently "fix" a document.** Source typos are converted faithfully
  and listed in the verification report for a human to check.
- **Windows 7 matters.** The portable exe targets Python 3.8 so it runs on
  old office PCs. Avoid syntax/library features newer than Python 3.8.

## Run it

```bash
pip install -r requirements.txt
python main.py            # app window (browser engine, local only)
python main.py --desktop  # classic Tk window
python main.py --web      # same interface in a normal browser tab
```

## Test it

```bash
python run_tests.py                 # built-in self-check
python run_tests.py my_file.docx    # also check a document (never modified)
```

All checks must pass before a PR is merged. If you fix a conversion bug,
add a check to `run_tests.py` with a minimal fictional sample that failed
before your fix.

## Pull requests

- One fix per PR, with a clear title.
- Explain the problem, show a minimal fictional before/after example, and
  note how you verified it.
- If you used AI assistance, saying so is welcome — what matters is that
  you understand and stand behind the change.

## বাংলা সংক্ষেপ

অবদান রাখতে চাইলে: আসল নথি কখনো নয়, শুধু কাল্পনিক নমুনা ব্যবহার করুন।
টুলটা সম্পূর্ণ অফলাইন থাকবে। পরিবর্তনের আগে `python run_tests.py` চালিয়ে
সব test pass হচ্ছে কিনা দেখুন, আর bug fix হলে তার জন্য নতুন check যোগ করুন।
