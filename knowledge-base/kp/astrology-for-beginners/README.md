# KP source PDF extraction

## Source

`knowledge-base/kp/Astrology-for-Beginners-Vol- (1-6).pdf` (17,311,481 bytes; 1,127 PDF pages). The file metadata identifies a 2020 creation/modification date. The printed cover describes a six-volume set, but the extracted PDF contains clear volume divider/title pages only for Volumes I–IV. No Volumes V or VI divider was found; therefore this extraction does not invent them.

## Output

- `volume-1.md` — PDF pages 5–121
- `volume-2.md` — PDF pages 123–243
- `volume-3.md` — PDF pages 245–405
- `volume-4.md` — PDF pages 407–1127

PDF page numbers are preserved as headings. Text is wrapped in fenced `text` blocks to preserve line layout and table-like material without pretending OCR tables are normalized data. Front matter (PDF pages 1–4), volume divider pages (122, 244, 406), and blank pages are not duplicated in the volume files.

## Extraction quality and limitations

- Extraction used `pdftotext -layout`. The PDF reports invalid embedded-font warnings; some glyphs, punctuation, names, Sanskrit transliterations, tables, and mathematical symbols may be inaccurate.
- This is a searchable transcription, not a facsimile. Compare uncertain passages with the original PDF.
- No OCR correction, editorial rewriting, rule interpretation, or normalization has been performed.
- The Markdown is source material only. Do not load it directly as production rules. Each proposed processing rule must be separately normalized, cited to source page, reviewed, tested, and approved.

## Provenance

SHA-256 of source PDF: `059dd17e7fd3025f29709420437d571508b883c44b8fa574b8c93bcbafcb29ed`
