"""Text extraction adapter around poppler pdftotext."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class ExtractionError(RuntimeError):
    pass


def have_pdftotext() -> bool:
    return shutil.which("pdftotext") is not None


def pdf_to_text(path: str | Path, *, layout: bool = True,
                first_page: int | None = None,
                last_page: int | None = None) -> str:
    """Return text from a PDF via `pdftotext` (raises ExtractionError)."""
    if not have_pdftotext():
        raise ExtractionError("pdftotext not found — install poppler-utils")
    cmd = ["pdftotext", "-enc", "UTF-8"]
    if layout:
        cmd.append("-layout")
    if first_page:
        cmd += ["-f", str(first_page)]
    if last_page:
        cmd += ["-l", str(last_page)]
    cmd += [str(path), "-"]
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=120)
    if p.returncode != 0:
        raise ExtractionError(p.stderr.strip() or "pdftotext failed")
    return p.stdout


def pdf_info(path: str | Path) -> dict:
    """Best-effort metadata via pdfinfo (optional)."""
    exe = shutil.which("pdfinfo")
    if not exe:
        return {"pages": None, "source": "none"}
    p = subprocess.run([exe, str(path)], capture_output=True, text=True, timeout=30)
    out: dict[str, object] = {"pages": None, "title": None}
    for line in p.stdout.splitlines():
        if line.lower().startswith("pages:"):
            try:
                out["pages"] = int(line.split(":", 1)[1].strip())
            except ValueError:
                pass
        if line.lower().startswith("title:"):
            out["title"] = line.split(":", 1)[1].strip() or None
    return out
