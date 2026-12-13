"""Human Touch writing-analysis engine (standard library only, Python 3.8+).

Modules
-------
reader      read .txt / .md / .tex / .docx (body, tables, footnotes, endnotes)
protect     blank out content the skill never edits (code, maths, citations, references)
text        abbreviation-safe sentence and paragraph splitting
patterns    writing-pattern detection with strength tiers (rules in rules.json)
metrics     writing characteristics: rhythm, repetition, openers, paragraphs, readability
semantic    compare original vs revised text for meaning risks
citations   citation <-> reference checks, DOI format, unsupported claims

Nothing here estimates whether a text was written by AI. The metrics describe writing
characteristics only.
"""
__version__ = "2.3.1"


def utf8_output() -> None:
    """Print UTF-8 (✓, →, quotes) even where the console uses another code page, e.g.
    cp1252 on Windows. Characters the console can't show are replaced, never fatal."""
    import sys
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):  # not a text stream, or already detached
            pass
