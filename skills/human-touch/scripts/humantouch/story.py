"""Story checks: craft questions for an author's own fiction (genre "fiction").

Based on Russell et al. (2026), StoryScope (COLM 2026), which compared ~10,000 human short
stories with versions written by five AI models for the same prompts. Two of its largest
differences can be read from the text itself:

  stated meaning     the narrator states the lesson or theme ("She finally understood that…").
                     AI stories did this in 77% of cases, human stories in 52%.
  bodily emotion     emotion shown only through body sensations ("her throat tightened") and
                     almost never named ("she was afraid"). 81% of AI stories vs 38% of human
                     stories relied mainly on bodily cues; 29% of human stories mainly named
                     the feeling, vs 8% of AI stories.

These are averages over thousands of stories, not rules: plenty of good human stories state
their theme or use bodily detail. The checks raise QUESTIONS for the author. They never add
plot, subplots, flashbacks or references, and they are not an AI signal.
"""
from __future__ import annotations

import re

from .text import sentences

_P = r"(?:he|she|they|i|we|you|[A-Z][a-z]+)"
_POSS = r"(?:his|her|their|my|our|your)"

MEANING = re.compile(
    r"\b(?:(?:finally|now|at last|suddenly|slowly)\s+)?"
    r"(?:realized|realised|understood|understands|learned|learnt|came to (?:see|understand|realize|realise)|"
    r"began to understand|knew now|knew at last)\s+(?:now\s+)?(?:that|what|how|why)\b"
    r"|\bthe (?:real |true )?(?:lesson|truth|meaning|point)\s+(?:was|is|had been)\b"
    r"|\bit (?:was|had) never (?:really )?been about\b|\bit was never (?:really )?about\b"
    r"|\b(?:maybe|perhaps) that was (?:the point|enough|what mattered)\b"
    r"|\b(?:sometimes|perhaps|maybe) the (?:bravest|hardest|greatest|truest|kindest|only) thing\b"
    r"|\b(?:love|grief|forgiveness|courage|home|family|hope|loss) (?:was|is) not (?:about|something)\b",
    re.I,
)

BODY = re.compile(
    r"\b" + _POSS + r" (?:throat|chest) (?:tightened|tighten(?:ing|s)?|constricted|ached|burned)\b"
    r"|\b" + _POSS + r" breath (?:caught|hitched|stilled|stopped)\b"
    r"|\b" + _POSS + r" heart (?:pounded|hammered|raced|thudded|lurched|clenched|skipped|sank|twisted|stuttered)\b"
    r"|\b" + _POSS + r" (?:stomach|gut) (?:dropped|churned|knotted|twisted|lurched|turned|clenched)\b"
    r"|\b" + _POSS + r" pulse (?:quickened|raced|jumped|thrummed|hammered)\b"
    r"|\b" + _POSS + r" jaw (?:clenched|tightened|set)\b"
    r"|\b" + _POSS + r" (?:hands|fingers) (?:trembled|shook|were shaking|were trembling)\b"
    r"|\b(?:a )?(?:knot|pit) in " + _POSS + r" (?:stomach|gut)\b"
    r"|\b(?:a )?lump in " + _POSS + r" throat\b"
    r"|\b(?:a )?cold sweat\b|\b(?:a )?(?:shiver|chill) (?:ran|crawled|crept|went) (?:down|up)\b"
    r"|\b" + _POSS + r" blood ran cold\b|\bheat (?:rose|crept|flooded) (?:to|into|up) " + _POSS + r" (?:face|cheeks|neck)\b",
    re.I,
)

_FEEL = (r"(?:afraid|scared|frightened|terrified|angry|furious|sad|ashamed|embarrassed|happy|glad|"
         r"jealous|guilty|lonely|relieved|nervous|anxious|hurt|grateful|proud|bored|confused|disappointed|"
         r"heartbroken|excited|envious|resentful|miserable)")
LABEL = re.compile(
    r"\b" + _P + r" (?:felt|feels|was|were|is|am|grew|got|became)(?: (?:so|very|suddenly|deeply|a little|a bit|still))? " + _FEEL + r"\b",
    re.I,
)


def _line_at(text: str, off: int) -> int:
    return text.count("\n", 0, off) + 1


def story_checks(masked: str) -> dict:
    """Return counts, matches and author questions. Empty questions when nothing stands out."""
    n = max(len(masked), 1)
    sents = sentences(masked)
    body_end = masked.rstrip()
    last_para = body_end.rfind("\n\n")
    ending_from = min(0.85 * n, last_para if last_para > 0 else n)

    meaning = []
    for m in MEANING.finditer(masked):
        s = next((x for x in sents if x.start <= m.start() < x.start + len(x.text)), None)
        meaning.append({
            "line": _line_at(masked, m.start()),
            "match": (s.text if s else m.group(0)).strip()[:160],
            "in_ending": m.start() >= ending_from,
        })
    body = [{"line": _line_at(masked, m.start()), "match": m.group(0)} for m in BODY.finditer(masked)]
    labels = [{"line": _line_at(masked, m.start()), "match": m.group(0)} for m in LABEL.finditer(masked)]

    questions = []
    ending = [x for x in meaning if x["in_ending"]]
    if ending:
        questions.append(
            "The ending states what the story means (line " + ", ".join(str(x["line"]) for x in ending[:3])
            + "). Is that what you want, or would you rather leave it for the reader to work out?")
    elif len(meaning) >= 2:
        questions.append(
            f"The narrator states a realisation or lesson {len(meaning)} times. Do all of them need to be said outright?")
    if len(body) >= 5 and len(body) >= 3 * max(len(labels), 1):
        questions.append(
            f"Emotion is shown through the body {len(body)} times ({', '.join(sorted({b['match'].lower() for b in body})[:4])}…) "
            f"and named directly {len(labels)} times. Is that a deliberate choice, or would naming a feeling "
            "sometimes be clearer and more your voice?")
    return {
        "stated_meaning": meaning,
        "body_emotion": body,
        "named_emotion": labels,
        "questions": questions,
        "note": "Craft questions for the author, based on averages from StoryScope (Russell et al., 2026). "
                "Not an AI signal and not rules; the author decides and writes any change.",
    }
