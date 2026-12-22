# pdfpipeline

Dependency-free PDF → text / table rows → CSV CLI. Built as portfolio project #1
(Learning-OS `PROG-DE-001..014`).

## What it does
- `text`   — extract text with poppler `pdftotext -layout` (or raw)
- `tables` — heuristic fixed-width table parser → CSV
- `run`    — full pipeline: `text.txt`, `tables.csv`, `summary.json`
- `info`   — page count / title via `pdfinfo`

## Install
No Python dependencies. Requires `poppler-utils` (`pdftotext`, `pdfinfo`).

```bash
cd pdfpipeline
python3 -m pdfpipeline --help
python3 -m pdfpipeline run input.pdf --outdir out
python3 -m unittest discover -s tests -v
```

## Limits (honest)
- Table detection is a layout heuristic (`2+ spaces` between fields). It is not a
  real table reconstructor; scanned PDFs need OCR (`ocrmypdf`) first.
- `pdftotext` output order follows the PDF text layer, not visual order.
- No encryption/decryption support.

## Layout
- `pdfpipeline/pdftext.py` — poppler adapter
- `pdfpipeline/tables.py`  — layout-text → rows → CSV
- `pdfpipeline/cli.py`     — argparse CLI
- `tests/`                 — parser + end-to-end tests with a generated fixture
- `tools/make_sample_pdf.py` — tiny PDF fixture builder (no deps)
