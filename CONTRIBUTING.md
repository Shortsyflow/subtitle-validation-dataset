# Contributing to Subtitle Validation Dataset (`subtitle-validation-dataset`)

Thank you for contributing real-world subtitle parsing and readability edge cases!

## Contribution Rules

1. **Synthetic or Public-Domain Content Only:** Do not submit copyrighted film/TV transcripts, private client subtitle files, personal emails, or API keys. Keep fixture dialogue original and minimal (2–5 cues per fixture).
2. **One Edge Case Per Fixture:** Pair failure fixtures (`NN_case.srt`) with a golden corrected reference (`NN_case_fixed.srt` or `.vtt`) where applicable, and register every file in `manifest.json`.
3. **Preserve Intentional Byte Conditions:** If a fixture specifically tests UTF-8 BOM (`\uFEFF`) or `CRLF` (`\r\n`), note that clearly in `manifest.json` and `SCHEMA.md` so contributors' editors do not strip those bytes accidentally.
4. **Run Both Validators Locally Before Opening a PR:**

```bash
python scripts/validate_dataset.py
node scripts/validate_dataset.mjs
```

## License

By contributing, you agree that your contributions are released under the repository's [MIT License](./LICENSE).
