"""Read documents into plain text, one paragraph per line.

Supported: .txt, .md, .tex (read as text), .html/.htm (visible text only) and .docx (body, tables,
footnotes, endnotes).
Refuses files larger than MAX_BYTES, including oversized XML parts inside a .docx.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

MAX_BYTES = 50_000_000  # 50 MB

_ENTITIES = (("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&apos;", "'"), ("&amp;", "&"))


class InputTooLarge(ValueError):
    pass


_INSTR = re.compile(r"<w:instrText\b[^>]*>.*?</w:instrText>", re.S)
_DELTEXT = re.compile(r"<w:delText\b[^>]*>.*?</w:delText>", re.S)


def _xml_to_text(xml: str) -> str:
    # field instructions (Zotero/Mendeley/EndNote JSON, TOC codes) and deleted tracked text are not prose
    xml = _INSTR.sub("", xml)
    xml = _DELTEXT.sub("", xml)
    xml = re.sub(r"<w:tab/>", "\t", xml)
    xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
    xml = re.sub(r"</w:p>", "\n", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    for a, b in _ENTITIES:
        text = text.replace(a, b)
    return text


def _read_part(z: zipfile.ZipFile, name: str) -> str:
    try:
        info = z.getinfo(name)
    except KeyError:
        return ""
    if info.file_size > MAX_BYTES:
        raise InputTooLarge(f"{name} is {info.file_size // 1_000_000} MB uncompressed; limit is {MAX_BYTES // 1_000_000} MB")
    return z.read(info).decode("utf8", errors="replace")


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        body = _xml_to_text(_read_part(z, "word/document.xml"))
        extra = []
        for part, label in (("word/footnotes.xml", "Footnotes"), ("word/endnotes.xml", "Endnotes")):
            xml = _read_part(z, part)
            if not xml:
                continue
            # skip Word's built-in separator notes (ids -1 and 0), keep real notes
            notes = re.findall(r"<w:(?:footnote|endnote)\b(?![^>]*w:type=)[^>]*>(.*?)</w:(?:footnote|endnote)>", xml, flags=re.S)
            text = "".join(_xml_to_text(n) for n in notes).strip()
            if text:
                extra.append(f"\n{label}\n{text}\n")
    return body + "".join(extra)


def _unescape(s: str) -> str:
    for a, b in _ENTITIES:
        s = s.replace(a, b)
    return s


def read_docx_fields(path) -> list[str]:
    """Field-code instructions in the body (e.g. 'ADDIN ZOTERO_ITEM CSL_CITATION {...}'),
    one string per field, joined across runs."""
    with zipfile.ZipFile(path) as z:
        xml = _read_part(z, "word/document.xml")
    fields, cur, depth = [], [], 0
    for m in re.finditer(r'<w:fldChar\b[^>]*w:fldCharType="(begin|separate|end)"|<w:instrText\b[^>]*>(.*?)</w:instrText>', xml, re.S):
        kind, instr = m.group(1), m.group(2)
        if kind == "begin":
            depth += 1
            if depth == 1:
                cur = []
        elif kind in ("separate", "end"):
            if depth == 1 and cur:
                fields.append(_unescape("".join(cur)).strip())
                cur = []
            if kind == "end":
                depth = max(depth - 1, 0)
        elif instr is not None and depth == 1:
            cur.append(instr)
    # simple fields: <w:fldSimple w:instr="...">
    fields += [_unescape(s).strip() for s in re.findall(r'<w:fldSimple\b[^>]*w:instr="([^"]*)"', xml)]
    return [f for f in fields if f]


_HTML_DROP = re.compile(r"<(script|style|noscript|template|svg)\b.*?</\1\s*>|<!--.*?-->", re.S | re.I)
_HTML_BLOCK = re.compile(r"<\s*(?:br|/?p|/?div|/?li|/?h[1-6]|/?tr|/?section|/?article|/?header|/?footer|/?blockquote|/?ul|/?ol|/?table)\b[^>]*>", re.I)


def html_to_text(html: str) -> str:
    """What a reader sees: drops script, style, comments and tags; block tags become line breaks."""
    import html as _html
    t = _HTML_DROP.sub(" ", html)
    t = _HTML_BLOCK.sub("\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = _html.unescape(t)
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    t = re.sub(r" *\n[ \n]*", "\n\n", t)
    return t.strip() + "\n"


def read_text(path: str) -> str:
    """Return the document as text. '-' reads stdin."""
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    if p.suffix.lower() == ".docx":
        return read_docx(p)
    if p.stat().st_size > MAX_BYTES:
        raise InputTooLarge(f"{p.name} is larger than {MAX_BYTES // 1_000_000} MB")
    raw = p.read_text(encoding="utf8", errors="replace")
    if p.suffix.lower() in (".html", ".htm", ".xhtml"):
        return html_to_text(raw)
    return raw


def kind_of(path: str) -> str:
    """'markdown', 'latex', 'docx' or 'text'."""
    s = path.lower()
    if s.endswith((".md", ".markdown")):
        return "markdown"
    if s.endswith(".tex"):
        return "latex"
    if s.endswith(".docx"):
        return "docx"
    return "text"
