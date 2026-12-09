#!/usr/bin/env python3
"""Zero-dependency Python stdlib validator for Shortsy Subtitle Validation Dataset v1.1.0."""
from __future__ import annotations
import json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG_RE = re.compile(r"<[^>]+>|\{\\[^}]+\}")
ARROW_TIME_RE = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})(?:\s+.*)?$")
SBV_TIME_RE = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})\.(\d{3}),(\d{1,2}):(\d{2}):(\d{2})\.(\d{3})$")

def _to_ms(h: str, m: str, s: str, ms: str) -> int | None:
    hh, mm, ss, msec = int(h), int(m), int(s), int(ms)
    if mm > 59 or ss > 59: return None
    return ((hh * 3600) + (mm * 60) + ss) * 1000 + msec

def _visible_len(text: str) -> int:
    clean = TAG_RE.sub("", text)
    count = 0; in_zwj = False
    for ch in clean:
        if ch == "\u200d": in_zwj = True; continue
        if unicodedata.category(ch) in {"Mn", "Mc", "Me"}: continue
        if in_zwj: in_zwj = False; continue
        count += 1
    return count

def _parse_cues(text: str, fmt: str):
    normalized = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    cues, malformed = [], []
    if fmt == "vtt":
        assert normalized.startswith("WEBVTT")
        normalized = re.sub(r"^WEBVTT[^\n]*\n*", "", normalized, count=1)
    for block in (re.split(r"\n{2,}", normalized) if normalized else []):
        lines = [ln for ln in block.split("\n") if ln.strip() != ""]
        if not lines: continue
        if fmt == "vtt" and (lines[0].startswith("NOTE") or lines[0].startswith("STYLE") or lines[0].startswith("REGION")): continue
        if fmt == "sbv":
            m = SBV_TIME_RE.match(lines[0].strip())
            if not m: malformed.append(lines[0]); continue
            start_ms, end_ms, payload = _to_ms(*m.groups()[:4]), _to_ms(*m.groups()[4:]), lines[1:]
        else:
            ti = 1 if ("-->" not in lines[0] and len(lines) > 1 and "-->" in lines[1]) else 0
            m = ARROW_TIME_RE.match(lines[ti].strip())
            if not m: malformed.append(lines[ti]); continue
            start_ms, end_ms, payload = _to_ms(*m.groups()[:4]), _to_ms(*m.groups()[4:]), lines[ti + 1 :]
        if start_ms is None or end_ms is None or end_ms <= start_ms:
            malformed.append(lines[0]); continue
        dur = (end_ms - start_ms) / 1000.0
        lens = [_visible_len(ln) for ln in payload]
        cues.append({"start_ms": start_ms, "end_ms": end_ms, "lines": len(payload), "max_cpl": max(lens) if lens else 0, "cps": sum(lens) / dur if dur > 0 else 999.0})
    return cues, malformed

def main() -> int:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    fixtures = manifest.get("fixtures") or []
    assert len(fixtures) == 10
    for item in fixtures:
        raw = (ROOT / item["file"]).read_bytes(); text = raw.decode("utf-8")
        cues, malformed = _parse_cues(text, item["format"])
        overlaps = sum(1 for i in range(1, len(cues)) if cues[i]["start_ms"] < cues[i - 1]["end_ms"])
        max_cpl = max((c["max_cpl"] for c in cues), default=0)
        max_cps = max((c["cps"] for c in cues), default=0.0)
        max_lines = max((c["lines"] for c in cues), default=0)
        st, name = item["expected_status"], item["file"]
        if st == "flagged": assert max_cpl > 42 or max_cps > 20 or max_lines > 2
        elif st == "warning_overlap": assert overlaps >= 1
        elif st == "bom_and_html": assert raw.startswith(b"\xef\xbb\xbf") and b"\r\n" in raw and "<i>" in text
        elif st == "legacy_format": assert "-->" not in text and len(cues) == 2 and not malformed
        elif st == "flagged_timing": assert len(malformed) == 2 and len(cues) == 1
        elif st == "clean":
            assert not raw.startswith(b"\xef\xbb\xbf") and b"\r\n" not in raw and not malformed and overlaps == 0
            if name == "01_over_cpl_cps_fixed.srt": assert max_cpl <= 42 and max_cps <= 20 and max_lines <= 2
        else: raise AssertionError(st)
    print(f"PASS: Python validator verified {len(fixtures)} fixtures in {manifest['name']} v{manifest['version']}.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
