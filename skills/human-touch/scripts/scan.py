#!/usr/bin/env python3
"""
human-touch scan: writing-pattern and writing-characteristics report.

Usage:
    python3 scan.py paper.docx              # .txt, .md, .tex or .docx
    python3 scan.py paper.docx --json       # machine-readable output
    python3 scan.py paper.tex --brief       # patterns only, no characteristics
    python3 scan.py paper.md --genre general  # em dashes count as weak outside academic writing
    python3 scan.py story.md --genre fiction  # adds story craft questions for the author
    python3 scan.py paper.docx --field medicine  # field profile: stance ranges, em-dash policy
    python3 scan.py paper.docx --html report.html  # self-contained HTML report
    python3 scan.py page.html --genre general      # web pages: visible text only
    python3 scan.py README.md --fail-on heavy      # exit 1 if the rating is heavy (for CI)

Settings can also live in a .humantouch.json next to the document (field, genre, allow, disable).
    cat draft.txt | python3 scan.py -       # read from stdin

Standard library only. Skips code, equations, citation keys, URLs, DOIs and the reference
list. Reports writing patterns with line numbers plus writing characteristics (rhythm,
openers, repetition, paragraphs, readability, generic phrasing, transitions).

It counts style patterns. It does NOT estimate whether a text was written by AI and does
not predict any AI-detector result.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch import __version__, config, consistency  # noqa: E402
from humantouch.metrics import analyse  # noqa: E402
from humantouch.patterns import find_hits  # noqa: E402
from humantouch.reader import InputTooLarge, kind_of, read_text  # noqa: E402
from humantouch.story import story_checks  # noqa: E402
from humantouch.text import words  # noqa: E402

NOTE = "Counts writing patterns only. It does not estimate whether a text was written by AI or predict any detector score."


def _rate(n_counted: int, n_words: int) -> tuple[str, float]:
    per_1000 = round(n_counted * 1000 / max(n_words, 1), 1)
    if n_words < 150:  # short texts: rate by count, density is unstable
        rating = "clean" if n_counted == 0 else "light" if n_counted <= 2 else "heavy"
    else:
        rating = "clean" if per_1000 < 3 else "light" if per_1000 < 8 else "heavy"
    return rating, per_1000


def _settings(cfg: dict) -> dict:
    out = {k: cfg.get(k) for k in ("field", "genre", "allow", "disable")}
    if cfg.get("_path"):
        out["file"] = cfg["_path"]
    if cfg.get("_error"):
        out["error"] = cfg["_error"]
    return out


def scan(text: str, markdown_file: bool = False, kind: str | None = None, genre: str | None = None,
         with_metrics: bool = True, cfg: dict | None = None, field: str | None = None) -> dict:
    """Scan text. Returns a dict (stable keys: words, tells, tells_per_1000_words, rating,
    counts, hits, minor, checks, skipped, metrics, rhythm, note, settings)."""
    kind = kind or ("markdown" if markdown_file else "text")
    cfg = dict(cfg) if cfg else config.load(None)
    if genre:
        cfg["genre"] = genre
    if field:
        cfg["field"] = field
    hits, skipped, masked = find_hits(text, kind, cfg)
    counted = [h for h in hits if h.status == "counted"]
    minor = [h for h in hits if h.status == "minor"]
    checks = [h for h in hits if h.status == "check"]
    n_words = len(words(masked))
    rating, per_1000 = _rate(len(counted), n_words)
    counts = Counter(h.cat for h in counted)
    counts.update(h.cat for h in checks if h.cat == "check-word")
    by_section = Counter(h.section for h in counted)
    result = {
        "version": __version__,
        "words": n_words,
        "tells": len(counted),
        "tells_per_1000_words": per_1000,
        "rating": rating,
        "counts": dict(counts),
        "by_section": dict(by_section) if set(by_section) - {"body"} else {},
        "hits": [h.as_dict() for h in counted],
        "minor": [h.as_dict() for h in minor],
        "checks": [h.as_dict() for h in checks],
        "skipped": skipped,
        "consistency": consistency.check(text, kind),
        "settings": _settings(cfg),
        "note": NOTE,
    }
    if cfg.get("genre") == "fiction":
        result["story"] = story_checks(masked)
    if with_metrics:
        m = analyse(masked, cfg["field"])
        result["metrics"] = m
        result["rhythm"] = m["rhythm"]  # backwards-compatible key
    return result


def print_report(r: dict) -> None:
    print(f"\nhuman-touch scan v{r['version']}: {r['words']} words, {r['tells']} patterns to fix "
          f"({r['tells_per_1000_words']}/1000 words) → {r['rating'].upper()}")
    if r["counts"]:
        print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(r["counts"].items(), key=lambda x: -x[1])))
    if r["minor"]:
        print(f"  left alone (weak, not clustered): {len(r['minor'])}")
    if r.get("consistency"):
        print("\n  Consistency across the document (check each; subgroups and quotes can be fine)")
        for c in r["consistency"]:
            print(f"  - {c['detail']}")
        print()
    if r["skipped"]:
        print("  skipped (never edited): " + ", ".join(r["skipped"]))
    if r.get("by_section"):
        print("  by section: " + ", ".join(f"{k} {v}" for k, v in r["by_section"].items()))
    st = r.get("settings", {})
    if st.get("file") or st.get("field") != "academic":
        print(f"  settings: field={st.get('field')} genre={st.get('genre')}"
              + (f" (from {st['file']})" if st.get("file") else ""))
    if st.get("error"):
        print(f"  settings file ignored: {st['error']}")
    if r["hits"]:
        print("\n  Patterns to fix")
        for h in r["hits"]:
            print(f"  L{h['line']:<5} {h['type']:<18} “{h['match']}”  → {h['fix']}")
    if r["checks"]:
        print("\n  Check (often fine in technical or field-specific writing)")
        for h in r["checks"]:
            print(f"  L{h['line']:<5} {h['type']:<18} “{h['match']}”  → {h['fix']}")
    sc = r.get("story")
    if sc:
        print("\n  Story questions for the author (craft choices, not AI signals)")
        print(f"  stated meaning {len(sc['stated_meaning'])}, emotion through the body {len(sc['body_emotion'])}, "
              f"emotion named {len(sc['named_emotion'])}")
        for q in sc["questions"]:
            print(f"  - {q}")
        if not sc["questions"]:
            print("  - nothing stands out")
    m = r.get("metrics")
    if m:
        print("\n  Writing characteristics")
        rh = m["rhythm"]
        if "mean_words" in rh:
            print(f"  rhythm        {rh['sentences']} sentences, mean {rh['mean_words']} words, "
                  f"variation {rh['variation']} ({rh['verdict']}), {rh['long_sentences']} over 35 words")
        op = m["openers"]
        if op.get("repeated"):
            print("  openers       repeated: " + ", ".join(f"'{w}' ×{c}" for w, c in op["repeated"].items()))
        if op.get("runs_of_three"):
            print("  openers       3 in a row: " + ", ".join(op["runs_of_three"]))
        tr = m["transitions"]
        print(f"  connectors    {tr['sentences_starting_with_connector']} sentences start with one "
              f"({int(tr['share'] * 100)}%, {tr['verdict']})")
        rp = m["repetition"]
        if rp["frequent_words"]:
            print("  frequent      " + ", ".join(f"{w} ×{c}" for w, c in rp["frequent_words"][:8]))
        if rp["repeated_phrases"]:
            print("  phrases       " + ", ".join(f"'{g}' ×{c}" for g, c in rp["repeated_phrases"][:6]))
        pa = m["paragraphs"]
        if pa:
            print(f"  paragraphs    {pa['paragraphs']}, mean {pa['mean_words']} words, {pa['very_long']} over 250 words, "
                  f"{pa['one_sentence']} one-sentence" + (", lengths very similar" if pa["similar_length"] else ""))
        gp = m["generic_phrasing"]
        if gp["openings"] or gp["closings"]:
            items = [f"L{x['line']} '{x['match']}'" for x in gp["openings"] + gp["closings"]]
            print("  generic       " + ", ".join(items[:6]))
        rd = m["readability"]
        print(f"  readability   Flesch {rd['flesch_reading_ease']}, grade {rd['flesch_kincaid_grade']} "
              "(academic text is usually 10-30)")
        st = m["stance"]
        print(f"  stance        ({m['field']}) " + ", ".join(
            f"{k.replace('_', '-')} {v['per_1000']}/1000 {v['verdict']} [{v['range'][0]}-{v['range'][1]}]"
            for k, v in st.items() if isinstance(v, dict)))
        vo = m["voice"]
        print(f"  voice         {int(vo['passive_share'] * 100)}% passive sentences, "
              f"{vo['nominalisation_frames']} nominalisation frames ('the X of Y')")
        ld = m["lexical_diversity"]["mtld"]
        if ld:
            print(f"  vocabulary    MTLD {ld} (published academic prose is usually 60-110)")
        ac = m["acronyms"]
        if ac["undefined"] or ac["used_before_definition"]:
            msg = []
            if ac["undefined"]:
                msg.append("never defined: " + ", ".join(ac["undefined"][:10]))
            if ac["used_before_definition"]:
                msg.append("used before definition: " + ", ".join(ac["used_before_definition"][:10]))
            print("  acronyms      " + "; ".join(msg))
        if m["sections"]:
            print("\n  By section")
            for s in m["sections"]:
                extra = f"  ← {s['note']}" if s.get("note") else ""
                print(f"  {s['section']:<13} {s['words']:>5} words, mean sentence {s['mean_sentence']}, "
                      f"{int(s['passive_share'] * 100)}% passive, {s['tense']} tense, "
                      f"hedges {s['hedges_per_1000']}/1000{extra}")
        if m["hardest_sentences"]:
            print("\n  Hardest sentences to read")
            for h in m["hardest_sentences"][:3]:
                print(f"  L{h['line']:<5} ({h['words']} words) {h['sentence'][:120]}")
    print(f"\n  {r['note']}\n")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="scan.py", description="human-touch writing-pattern scan")
    ap.add_argument("file", nargs="?", help=".txt .md .tex .docx, or - for stdin")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--brief", action="store_true", help="patterns only")
    ap.add_argument("--genre", choices=["academic", "general", "fiction"])
    ap.add_argument("--field", choices=list(config.FIELDS))
    ap.add_argument("--html", metavar="OUT", help="also write a self-contained HTML report")
    ap.add_argument("--fail-on", choices=["any", "light", "heavy"],
                    help="exit 1 when patterns are found (any), the rating is light or worse, or heavy (for CI)")
    a = ap.parse_args(argv)
    if not a.file:
        print(__doc__)
        return 1
    try:
        text = read_text(a.file)
    except InputTooLarge as e:
        print(f"human-touch scan: {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"human-touch scan: cannot read {a.file}: {e}", file=sys.stderr)
        return 1
    kind = kind_of(a.file) if a.file != "-" else "text"
    cfg = config.load(a.file, {"genre": a.genre, "field": a.field})
    result = scan(text, kind=kind, cfg=cfg, with_metrics=not a.brief)
    if a.html:
        from report import write_html  # noqa: E402
        write_html(a.html, scan_result=result, title=Path(a.file).name)
    if a.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_report(result)
        if a.html:
            print(f"  HTML report: {a.html}\n")
    return 1 if failed(result, a.fail_on) else 0


def failed(result: dict, fail_on: str | None) -> bool:
    """CI gate: does this result fail the chosen threshold? Empty text always fails."""
    if not fail_on:
        return False
    if result["words"] == 0:
        return True
    if fail_on == "any":
        return result["tells"] > 0
    order = {"clean": 0, "light": 1, "heavy": 2}
    return order[result["rating"]] >= order[fail_on]


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
