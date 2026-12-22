"""pdfpipeline — dependency-free PDF → text / table rows → CSV CLI.

Built for PROG-DE-001..014 (Learning-OS board) and as portfolio project #1.
Uses poppler's `pdftotext -layout` for text extraction (no Python deps);
table parsing is heuristic and documented as such.
"""
__version__ = "0.1.0"
