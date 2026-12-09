![Shortsy Subtitle Validation Dataset v1.1.0](banner.png)

# Subtitle Validation Dataset (`v1.1.0`)

**License:** MIT â€” Published by [Shortsy](https://shortsyflow.com) (`ShortsyFlow`) for video editors, captioning engineers, and open-source subtitle parser maintainers.

Reproducible `.SRT`, `.VTT` (WebVTT), and `.SBV` (YouTube Studio) edge-case fixtures covering CPL/CPS readability thresholds, overlapping cues, UTF-8 BOM + CRLF normalization, inline HTML markup, RTL/CJK/Devanagari Unicode grapheme preservation, and malformed timestamp recovery.

---

## Quickstart

Clone the repository and run both zero-dependency validators (Python 3.8+ and Node 20+):

```bash
git clone https://github.com/shortsyflow/subtitle-validation-dataset.git
cd subtitle-validation-dataset

python scripts/validate_dataset.py
node scripts/validate_dataset.mjs
```

---

## Included Fixtures (`10` Files + `manifest.json`)

| File | Format | Expected Status | What It Tests |
| --- | --- | --- | --- |
| [`01_over_cpl_cps.srt`](./01_over_cpl_cps.srt) | `.srt` | `flagged` | Triggers `>42 CPL`, `>20 CPS`, and `>2` stacked lines readability violations |
| [`01_over_cpl_cps_fixed.srt`](./01_over_cpl_cps_fixed.srt) | `.srt` | `clean` | Corrected golden reference passing `<=42 CPL`, `<=20 CPS`, and max `2` lines |
| [`02_overlapping_cues.srt`](./02_overlapping_cues.srt) | `.srt` | `warning_overlap` | Cue 2 starts at `00:00:02,500` while Cue 1 ends at `00:00:03,200` (`700ms` overlap) |
| [`02_overlapping_cues_fixed.srt`](./02_overlapping_cues_fixed.srt) | `.srt` | `clean` | Corrected monotonic non-overlapping cue sequence (`>=50ms` gap) |
| [`03_unicode_devanagari_emoji.vtt`](./03_unicode_devanagari_emoji.vtt) | `.vtt` | `clean` | WebVTT `NOTE`/`STYLE` blocks, Devanagari + Latin Hinglish text, emoji, and `align:center line:78%` settings |
| [`04_malformed_bom_html_amp.srt`](./04_malformed_bom_html_amp.srt) | `.srt` | `bom_and_html` | Leading UTF-8 BOM (`\uFEFF`), Windows `CRLF` line endings, inline `<i>`/`<b>` tags, and `&` / `&amp;` markup |
| [`04_malformed_bom_html_amp_fixed.vtt`](./04_malformed_bom_html_amp_fixed.vtt) | `.vtt` | `clean` | Normalized UTF-8 WebVTT target (BOM stripped, `LF` line endings, dot milliseconds, valid `WEBVTT` header) |
| [`05_youtube_sbv_sample.sbv`](./05_youtube_sbv_sample.sbv) | `.sbv` | `legacy_format` | Legacy YouTube Studio `.SBV` comma-delimited timing (`0:00:00.000,0:00:03.200`) |
| [`06_rtl_arabic_cjk_graphemes.vtt`](./06_rtl_arabic_cjk_graphemes.vtt) | `.vtt` | `clean` | RTL Arabic, Japanese CJK, Korean Hangul, and emoji WebVTT cues verifying multi-script preservation |
| [`07_malformed_timestamps_negative_duration.srt`](./07_malformed_timestamps_negative_duration.srt) | `.srt` | `flagged_timing` | Negative-duration cue (`00:00:05 -> 00:00:02`) + invalid `99`-second field + valid recovery cue |

---

## Programmatic Usage

### Python (`manifest.json`)

```python
import json
from pathlib import Path

manifest = json.loads(Path("manifest.json").read_text(encoding="utf-8"))
for entry in manifest["fixtures"]:
    raw_bytes = Path(entry["file"]).read_bytes()
    print(entry["file"], entry["format"], entry["expected_status"], len(raw_bytes))
```

### Node.js (UAX #29 Grapheme-Aware CPL/CPS Check)

Always strip visible formatting tags (`<i>`, `<b>`, `<u>`, `{\an8}`) and count extended grapheme clusters with `Intl.Segmenter` instead of UTF-16 `.length` or naive codepoint splitting (`[...str].length`) so Devanagari combining matras and ZWJ emojis do not inflate line lengths:

```js
const segmenter = new Intl.Segmenter(undefined, { granularity: "grapheme" });
const stripTags = (text) => text.replace(/<[^>]+>|\{\\[^}]+\}/g, "");
const graphemeCount = (line) => [...segmenter.segment(stripTags(line))].length;
```

---

## Live Browser-Local Testing (Zero Server Upload)

Test or inspect any fixture 100% locally in your browser via Shortsy's free zero-signup tools:
- **SRT / VTT / SBV Converter:** https://shortsyflow.com/tools/srt-to-vtt-converter
- **Subtitle Readability Checker (`42 / 37 / 32 CPL` & `17 / 20 CPS`):** https://shortsyflow.com/tools/subtitle-readability-checker
- **SRT Subtitle Editor & Time Shifter:** https://shortsyflow.com/tools/srt-subtitle-generator

---

## Schema, Contributing & Versioning
- Schema & fixture invariants: [`SCHEMA.md`](./SCHEMA.md)
- Contributing guide: [`CONTRIBUTING.md`](./CONTRIBUTING.md)
- Release history: [`CHANGELOG.md`](./CHANGELOG.md)
- GitHub metadata & topics: [`repo-metadata.json`](./repo-metadata.json)

## License
MIT License â€” Copyright (c) 2026 Shortsy. Free for commercial, open-source, educational, and parser test-suite use. Attribution to [Shortsy](https://shortsyflow.com) is appreciated but not required.
