"""Writing-pattern detection with strength tiers, context awareness and field profiles.

Rules live in rules.json (shared with the website). Each hit has a category and a tier:

  strong  counted on a single occurrence
  weak    counted only when a different pattern is in the same or a neighbouring sentence,
          when the same weak pattern repeats three times in a paragraph, or when the
          paragraph has three or more different patterns; otherwise "minor" (left alone)
  check   technical or field words: reported for a look, never counted, and not reported
          at all when the context shows the technical sense (e.g. 'significant' next to a
          p-value, 'landscape' in an ecology paper)

Overlapping hits are counted once. Tiers were tuned on 1,430 human-written ACL abstracts
(2020-2021); see docs/BENCHMARK.md.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from .protect import mask_protected
from .text import paragraphs, section_at, sections, sentences

RULES_PATH = Path(__file__).with_name("rules.json")
PUNCT = {"em-dash", "en-dash-as-em", "odd-unicode", "mixed-quotes"}


@dataclass
class Hit:
    cat: str
    tier: str          # strong | weak | check
    line: int
    start: int         # absolute character offset
    end: int
    match: str
    fix: str
    paragraph: int = -1
    sentence: int = -1
    section: str = "body"
    status: str = ""   # counted | minor | check

    def as_dict(self) -> dict:
        d = asdict(self)
        d["type"] = d.pop("cat")  # backwards-compatible key name
        return d


@lru_cache(maxsize=1)
def rules() -> dict:
    data = json.loads(RULES_PATH.read_text(encoding="utf8"))
    compiled = []
    for r in data["phrases"]:
        flags = re.M if r.get("case") else re.M | re.I
        compiled.append({**r, "rx": re.compile(r["re"], flags)})
    data["_compiled"] = compiled
    ctx = {}
    for w, rule in data.get("context_rules", {}).items():
        if w.startswith("_"):
            continue
        ctx[w] = {k: re.compile(v, re.I) for k, v in rule.items()}
    data["_context"] = ctx
    return data


def _index(offsets: list[int]):
    def at(off: int) -> int:
        lo, hi = 0, len(offsets) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if offsets[mid] <= off:
                lo = mid
            else:
                hi = mid - 1
        return lo
    return at


def _context_ok(word: str, start: int, end: int, masked: str, ctx: dict) -> bool:
    """True if the surrounding text shows the legitimate (technical / field) sense."""
    rule = ctx.get(word.lower())
    if not rule:
        return False
    if "near" in rule and rule["near"].search(masked[max(0, start - 150): end + 150]):
        return True
    if "doc" in rule and rule["doc"].search(masked):
        return True
    return False


def find_hits(text: str, kind: str = "text", cfg: dict | None = None) -> tuple[list[Hit], list[str], str]:
    """Return (hits, skipped_regions, masked_text). Hits carry status, sentence and section."""
    R = rules()
    cfg = cfg or {}
    allow = set(cfg.get("allow") or [])
    disable = set(cfg.get("disable") or [])
    profile = R["profiles"].get(cfg.get("field") or "academic", R["profiles"]["academic"])
    if cfg.get("genre") in ("general", "fiction"):
        profile = {**profile, "em_dash": "weak"}

    masked, skipped = mask_protected(text, kind)
    line_starts = [0] + [m.end() for m in re.finditer(r"\n", masked)]
    line_of = _index(line_starts)
    raw: list[Hit] = []

    for r in R["_compiled"]:
        if r.get("skip_in_markdown") and kind == "markdown":
            continue
        tier = r["tier"]
        if r["cat"] == "em-dash":
            tier = profile.get("em_dash", tier)
        for m in r["rx"].finditer(masked):
            if not m.group(0).strip():
                continue
            raw.append(Hit(r["cat"], tier, line_of(m.start()) + 1, m.start(), m.end(), m.group(0).strip()[:80], r["fix"]))

    tell, ctxw, tech, ctx = R["tell_words"], R["context_words"], set(R["technical_words"]), R["_context"]
    for m in re.finditer(r"[A-Za-z][A-Za-z-]+", masked):
        w = m.group(0).lower()
        if w in allow:
            continue
        if w in tell:
            raw.append(Hit("tell-word", "weak", line_of(m.start()) + 1, m.start(), m.end(), m.group(0), tell[w]))
        elif (w in ctxw and not w.startswith("_")) or w in tech:
            if _context_ok(w, m.start(), m.end(), masked, ctx):
                continue
            cat = "context-word" if w in ctxw else "check-word"
            fix = ctxw[w] if w in ctxw else "keep only if used in its technical sense"
            raw.append(Hit(cat, "check", line_of(m.start()) + 1, m.start(), m.end(), m.group(0), fix))

    off = 0
    for i, line in enumerate(masked.split("\n"), 1):
        if ('“' in line or '”' in line) and '"' in line:
            raw.append(Hit("mixed-quotes", "weak", i, off, off + len(line), line.strip()[:40], "make quotes consistent"))
        off += len(line) + 1

    raw = [h for h in raw if h.cat not in disable and h.match.lower() not in allow]
    hits = _dedupe(raw)
    _locate(hits, masked, R)
    _apply_tiers(hits)
    hits.sort(key=lambda h: (h.start, h.end))
    return hits, skipped, masked


def _dedupe(raw: list[Hit]) -> list[Hit]:
    """Count overlapping hits once: keep the longest span. Punctuation hits always stay."""
    keep: list[Hit] = []
    others = sorted((h for h in raw if h.cat not in PUNCT and h.tier != "check"), key=lambda h: (-(h.end - h.start), h.start))
    taken: list[tuple[int, int]] = []
    for h in others:
        if any(h.start < e and s < h.end for s, e in taken):
            continue
        taken.append((h.start, h.end))
        keep.append(h)
    for h in raw:
        if h.cat in PUNCT:
            keep.append(h)
        elif h.tier == "check" and not any(h.start < e and s < h.end for s, e in taken):
            keep.append(h)
    return keep


def _locate(hits: list[Hit], masked: str, R: dict) -> None:
    paras = paragraphs(masked)
    p_at = _index([s for s, _ in paras] or [0])
    sents = sentences(masked)
    s_at = _index([s.start for s in sents] or [0])
    secs = sections(masked, R["section_names"])
    for h in hits:
        h.paragraph = p_at(h.start) if paras else 0
        h.sentence = s_at(h.start) if sents else 0
        h.section = section_at(h.start, secs)


def _key(h: Hit) -> str:
    # different tell words are different patterns; repeats of one word are not
    return f"tell-word:{h.match.lower()}" if h.cat == "tell-word" else h.cat


def _apply_tiers(hits: list[Hit]) -> None:
    active = [h for h in hits if h.tier != "check"]
    by_para: dict[int, set[str]] = {}
    by_sent: dict[tuple[int, int], dict[str, int]] = {}
    same: dict[tuple[int, str], int] = {}
    for h in active:
        by_para.setdefault(h.paragraph, set()).add(_key(h))
        ks = by_sent.setdefault((h.paragraph, h.sentence), {})
        ks[_key(h)] = ks.get(_key(h), 0) + 1
        same[(h.paragraph, h.cat)] = same.get((h.paragraph, h.cat), 0) + 1
    for h in hits:
        if h.tier == "check":
            h.status = "check"
        elif h.tier == "strong":
            h.status = "counted"
        else:
            k = _key(h)
            near = any(other != k
                       for s in (h.sentence - 1, h.sentence, h.sentence + 1)
                       for other in by_sent.get((h.paragraph, s), {}))
            repeated = same.get((h.paragraph, h.cat), 0) >= 3
            dense = len(by_para.get(h.paragraph, set())) >= 3
            h.status = "counted" if (near or repeated or dense) else "minor"
