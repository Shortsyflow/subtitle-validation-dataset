# Dataset Schema & Validation Contract (`v1.1.0`)

## 1. `manifest.json` Schema

Top-level JSON object:
- `name`: `"shortsy-open-subtitle-validation-dataset"`
- `version`: SemVer string (`"1.1.0"`)
- `license`: `"MIT"`
- `published_by`: `"Shortsy (https://shortsyflow.com)"`
- `tools`: Array of canonical zero-upload browser tool URLs on `shortsyflow.com`
- `fixtures`: Ordered array of fixture objects:
  - `file` (`string`): Relative fixture path in repository root
  - `format` (`"srt" | "vtt" | "sbv"`): Container format
  - `expected_status` (`"clean" | "flagged" | "warning_overlap" | "bom_and_html" | "legacy_format" | "flagged_timing"`): Expected diagnostic outcome
  - `description` (`string`): Human-readable description of the edge case tested

---

## 2. Diagnostic Rules Tested

### Readability (`01_over_cpl_cps*.srt`)
- **Visible Character Count:** Formatting tags (`<i>`, `</i>`, `<b>`, `</b>`, `<u>`, `{\an8}`) are excluded before counting CPL/CPS.
- **Unicode Grapheme Counting:** Count UAX #29 extended grapheme clusters (`Intl.Segmenter` in JS, `unicodedata` combining-mark handling or `regex \X` in Python) rather than UTF-16 `.length` or raw codepoints.
- **Thresholds (`Standard` preset):** Max `42` CPL, max `2` lines per cue, max `20` CPS. (`Vertical Strict` in Shortsy tightens line width to `32` CPL for 9:16 video.)

### Timing & Overlaps (`02_overlapping_cues*.srt`, `07_malformed_timestamps_negative_duration.srt`)
- **Valid timestamp bounds:** `minutes` in `00..59`, `seconds` in `00..59`, milliseconds `000..999`, and `end_ms > start_ms`.
- **Overlap warning:** Raised when `cue[i].start_ms < cue[i - 1].end_ms`.
- **Recovery expectation (`07_*`):** Parsers must flag cues 1 (negative duration `00:00:05 -> 00:00:02`) and 2 (`99` seconds) without crashing before parsing valid cue 3 (`00:01:03 -> 00:01:06,200`).

### Encoding & HTML5 WebVTT Escaping (`04_malformed_bom_html_amp*`)
- `04_malformed_bom_html_amp.srt` intentionally begins with UTF-8 BOM bytes (`EF BB BF`) and uses `CRLF` (`\r\n`).
- `04_malformed_bom_html_amp_fixed.vtt` verifies BOM removal (`no EF BB BF`), `LF` normalization (`no \r\n`), valid `WEBVTT` header, and dot millisecond separators (`.`).
- **Note on bare `&` in cue text:** `04_malformed_bom_html_amp_fixed.vtt` preserves the raw line `<b>Cut filler</b> & keep Q&A tight.` from the `v1.1.0` downloadable dataset snapshot for byte-level parity with `shortsyflow.com`. Production HTML5 `<track>` sanitizers (including Shortsy's live converter `escapeWebVttText`) additionally escape stray `&` to `&amp;` and non-tag `<` to `&lt;` while leaving `<i>`, `<b>`, `<u>`, `<c>`, `<v>`, `<lang>`, `<ruby>`, and `<rt>` intact.

### Legacy Formats & Multi-Script Preservation (`03_*`, `05_*`, `06_*`)
- `.SBV` uses comma-separated timestamps (`H:MM:SS.mmm,H:MM:SS.mmm`) without `-->`.
- WebVTT `NOTE` and `STYLE` blocks must not be emitted as spoken cues.
- Devanagari (`\u0900-\u097F`), Arabic (`\u0600-\u06FF`), Japanese/CJK (`\u3040-\u30FF`, `\u4E00-\u9FFF`), Korean Hangul (`\uAC00-\uD7AF`), and emoji codepoints must decode cleanly as UTF-8 without mojibake.
