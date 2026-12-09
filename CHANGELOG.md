# Changelog — Subtitle Validation Dataset

All notable changes to the MIT-licensed Shortsy Open Subtitle Validation Dataset are documented in this file.

## [1.1.0] — 2026-12-09
### Added
- **Standalone MIT repository packaging:** Added `LICENSE` (MIT), `SCHEMA.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `repo-metadata.json`, and GitHub Actions CI workflow (`.github/workflows/validate.yml`).
- **Dual zero-dependency validators:**
  - `scripts/validate_dataset.py` (Python 3 stdlib) verifying `manifest.json` completeness, BOM/CRLF byte rules, cue parsing across `.srt`/`.vtt`/`.sbv`, Devanagari/Arabic/CJK/emoji codepoints, CPL/CPS bounds, overlaps, and malformed timestamp recovery.
  - `scripts/validate_dataset.mjs` (Node.js ESM) using native `Intl.Segmenter` (`granularity: "grapheme"`) to validate UAX #29 grapheme cluster line-length and reading-speed rules.
- **New edge-case fixtures (from V4 dataset sync):**
  - `06_rtl_arabic_cjk_graphemes.vtt` (RTL Arabic, Japanese CJK, Korean Hangul, and emoji cues)
  - `07_malformed_timestamps_negative_duration.srt` (negative-duration cue + invalid `99`-second cue + valid recovery cue)

## [1.0.0] — 2026-12-08
### Added
- Initial MIT-licensed subtitle validation fixtures (`01_over_cpl_cps.srt`, `01_over_cpl_cps_fixed.srt`, `02_overlapping_cues.srt`, `02_overlapping_cues_fixed.srt`, `03_unicode_devanagari_emoji.vtt`, `04_malformed_bom_html_amp.srt`, `04_malformed_bom_html_amp_fixed.vtt`, `05_youtube_sbv_sample.sbv`) and `manifest.json`.
