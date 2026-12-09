#!/usr/bin/env node
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const segmenter = new Intl.Segmenter(undefined, { granularity: "grapheme" });
const TAG_RE = /<[^>]+>|\{\\[^}]+\}/g;
const ARROW_RE = /^(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[,.](\d{3})(?:\s+.*)?$/;
const SBV_RE = /^(\d{1,2}):(\d{2}):(\d{2})\.(\d{3}),(\d{1,2}):(\d{2}):(\d{2})\.(\d{3})$/;

function toMs(h, m, s, ms) {
  const hh = Number(h), mm = Number(m), ss = Number(s), msec = Number(ms);
  return mm > 59 || ss > 59 ? null : (hh * 3600 + mm * 60 + ss) * 1000 + msec;
}
function graphemeLen(line) {
  let count = 0;
  for (const _ of segmenter.segment(line.replace(TAG_RE, ""))) count += 1;
  return count;
}
function parseFixture(text, fmt) {
  let body = text.replace(/^\uFEFF/, "").replace(/\r\n/g, "\n").replace(/\r/g, "\n").trim();
  if (fmt === "vtt") { assert(body.startsWith("WEBVTT")); body = body.replace(/^WEBVTT[^\n]*\n*/, ""); }
  const cues = [], malformed = [];
  for (const block of (body ? body.split(/\n{2,}/) : [])) {
    const lines = block.split("\n").filter((l) => l.trim() !== "");
    if (!lines.length || (fmt === "vtt" && /^(NOTE|STYLE|REGION)\b/.test(lines[0]))) continue;
    let m = null, payload = [];
    if (fmt === "sbv") {
      m = lines[0].trim().match(SBV_RE); if (!m) { malformed.push(lines[0]); continue; } payload = lines.slice(1);
    } else {
      const ti = !lines[0].includes("-->") && lines[1]?.includes("-->") ? 1 : 0;
      m = lines[ti].trim().match(ARROW_RE); if (!m) { malformed.push(lines[ti]); continue; } payload = lines.slice(ti + 1);
    }
    const startMs = toMs(m[1], m[2], m[3], m[4]), endMs = toMs(m[5], m[6], m[7], m[8]);
    if (startMs === null || endMs === null || endMs <= startMs) { malformed.push(lines[0]); continue; }
    const durSec = (endMs - startMs) / 1000, lengths = payload.map(graphemeLen);
    cues.push({ startMs, endMs, lines: payload.length, maxCpl: lengths.length ? Math.max(...lengths) : 0, cps: durSec > 0 ? lengths.reduce((a, b) => a + b, 0) / durSec : 999 });
  }
  return { cues, malformed };
}

const manifest = JSON.parse(fs.readFileSync(path.join(ROOT, "manifest.json"), "utf8"));
assert.equal(manifest.fixtures.length, 10);
for (const item of manifest.fixtures) {
  const buf = fs.readFileSync(path.join(ROOT, item.file));
  const { cues, malformed } = parseFixture(buf.toString("utf8"), item.format);
  const overlaps = cues.filter((c, i) => i > 0 && c.startMs < cues[i - 1].endMs).length;
  const maxCpl = cues.length ? Math.max(...cues.map((c) => c.maxCpl)) : 0;
  const maxCps = cues.length ? Math.max(...cues.map((c) => c.cps)) : 0;
  const maxLines = cues.length ? Math.max(...cues.map((c) => c.lines)) : 0;
  if (item.expected_status === "flagged") assert(maxCpl > 42 || maxCps > 20 || maxLines > 2);
  else if (item.expected_status === "warning_overlap") assert(overlaps >= 1);
  else if (item.expected_status === "bom_and_html") assert(buf[0] === 0xef && buf[1] === 0xbb && buf[2] === 0xbf && buf.includes("\r\n"));
  else if (item.expected_status === "legacy_format") assert(cues.length === 2 && malformed.length === 0);
  else if (item.expected_status === "flagged_timing") assert(malformed.length === 2 && cues.length === 1);
  else if (item.expected_status === "clean") {
    assert(!(buf[0] === 0xef && buf[1] === 0xbb && buf[2] === 0xbf) && !buf.includes("\r\n") && malformed.length === 0 && overlaps === 0);
    if (item.file === "01_over_cpl_cps_fixed.srt") assert(maxCpl <= 42 && maxCps <= 20 && maxLines <= 2);
  }
}
console.log(`PASS: Node UAX #29 grapheme validator verified ${manifest.fixtures.length} fixtures in ${manifest.name} v${manifest.version}.`);
