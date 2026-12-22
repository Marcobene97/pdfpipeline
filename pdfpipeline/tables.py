"""Heuristic fixed-width table parser for `pdftotext -layout` output.

It is deliberately simple and honest: a row is a line whose trimmed text
contains 2+ spaces between fields; lines with one field are dropped unless
`keep_singles` is set. Multi-page headers are de-duplicated by the caller.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

SPLIT = re.compile(r"\s{2,}")
RULE = re.compile(r"^[\s\-_=+]+$")


def clean_lines(text: str) -> list[str]:
    return [ln.rstrip() for ln in text.splitlines()]


def is_rule(line: str) -> bool:
    return bool(line.strip()) and bool(RULE.match(line))


def split_row(line: str) -> list[str]:
    return [c.strip() for c in SPLIT.split(line.strip()) if c.strip() != ""]


def extract_rows(text: str, *, keep_singles: bool = False) -> list[list[str]]:
    """Convert layout text into rows of cells. Drops rules and blank lines."""
    rows: list[list[str]] = []
    for ln in clean_lines(text):
        if not ln.strip() or is_rule(ln):
            continue
        cells = split_row(ln)
        if len(cells) >= 2 or (keep_singles and cells):
            rows.append(cells)
        elif keep_singles:
            rows.append([ln.strip()])
    return rows


def dedupe_headers(rows: list[list[str]]) -> list[list[str]]:
    """Drop consecutive duplicate rows that look like repeated page headers."""
    out: list[list[str]] = []
    for r in rows:
        if out and r == out[-1]:
            continue
        out.append(r)
    return out


def write_csv(rows: list[list[str]], path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerows(rows)
    return p
