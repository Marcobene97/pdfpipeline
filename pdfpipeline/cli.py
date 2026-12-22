"""CLI entrypoint: python3 -m pdfpipeline <command> ..."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .pdftext import ExtractionError, pdf_info, pdf_to_text
from .tables import dedupe_headers, extract_rows, write_csv


def cmd_text(args) -> int:
    txt = pdf_to_text(args.pdf, layout=not args.raw,
                      first_page=args.first, last_page=args.last)
    if args.out:
        Path(args.out).write_text(txt, encoding="utf-8")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        sys.stdout.write(txt)
    return 0


def cmd_tables(args) -> int:
    txt = pdf_to_text(args.pdf, layout=True,
                      first_page=args.first, last_page=args.last)
    rows = dedupe_headers(extract_rows(txt, keep_singles=args.keep_singles))
    if args.out:
        write_csv(rows, args.out)
        print(f"wrote {args.out} ({len(rows)} rows)", file=sys.stderr)
    else:
        for r in rows:
            print(" | ".join(r))
    return 0


def cmd_run(args) -> int:
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    txt = pdf_to_text(args.pdf, layout=True)
    (outdir / "text.txt").write_text(txt, encoding="utf-8")
    rows = dedupe_headers(extract_rows(txt, keep_singles=args.keep_singles))
    write_csv(rows, outdir / "tables.csv")
    meta = {"input": str(args.pdf), "version": __version__,
            "info": pdf_info(args.pdf), "chars": len(txt), "rows": len(rows)}
    (outdir / "summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta))
    return 0


def cmd_info(args) -> int:
    print(json.dumps({"file": str(args.pdf), "version": __version__, **pdf_info(args.pdf)}, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="pdfpipeline",
                                description="PDF → text / table rows → CSV (poppler, no deps)")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("text", help="extract plain text")
    t.add_argument("pdf")
    t.add_argument("--first", type=int)
    t.add_argument("--last", type=int)
    t.add_argument("--raw", action="store_true", help="no -layout")
    t.add_argument("--out")
    t.set_defaults(func=cmd_text)

    tb = sub.add_parser("tables", help="heuristic table rows from layout text")
    tb.add_argument("pdf")
    tb.add_argument("--first", type=int)
    tb.add_argument("--last", type=int)
    tb.add_argument("--keep-singles", action="store_true")
    tb.add_argument("--out")
    tb.set_defaults(func=cmd_tables)

    r = sub.add_parser("run", help="full pipeline: text.txt + tables.csv + summary.json")
    r.add_argument("pdf")
    r.add_argument("--outdir", default="out")
    r.add_argument("--keep-singles", action="store_true")
    r.set_defaults(func=cmd_run)

    i = sub.add_parser("info", help="page count / title")
    i.add_argument("pdf")
    i.set_defaults(func=cmd_info)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ExtractionError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
