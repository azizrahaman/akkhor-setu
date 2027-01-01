# Changelog

All notable changes to AkkhorSetu are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.1.0] - 2027-01-01

### Added
- Demo before/after image in both READMEs.
- CONTRIBUTING.md and bilingual issue templates (fictional-data rule front and centre).
- Fictional mixed-document test fixture (Bijoy + Unicode + English + table + header) with checks that untouched runs stay untouched.
- Repository description and topics for discoverability.

### Changed
- App version is 1.1.0 (branding and installer); this release publishes the current main as v1.1.0.

## [1.0.1] - 2026-12-31

### Fixed
- CI encoding for Bengali test output (UTF-8), so the Windows release
  build's self-tests report correctly.

## [1.0.0] - 2026-12-31

### Added
- Initial release: offline Bijoy ⇄ Unicode conversion for typed text,
  single `.docx` / `.txt` files, and whole folders.
- Run-by-run Word conversion: only Bijoy-font text changes; existing
  Unicode/English, tables, bold/underline, and margins stay untouched.
- Correct conjunct re-ordering (pre-base vowels, reph, ya/ra-phala,
  candrabindu, split vowels), including syllables split across Word runs.
- English words, IDs, and numbers recognised and left alone.
- `_report.txt` verification report beside every converted file.
- Portable Windows exe (7/10/11), no installation, no internet.
