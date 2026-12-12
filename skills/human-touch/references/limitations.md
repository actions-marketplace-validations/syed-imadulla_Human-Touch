# Limitations: what Human Touch can't and won't do

## It cannot guarantee any detector result, and it doesn't try to
- In a test of 14 detection tools, including Turnitin, none reached 80% accuracy (Weber-Wulff et al., 2023).
- Seven detectors flagged an average of 61% of non-native English TOEFL essays as AI-written (Liang et al., 2023).
- The University of Waterloo turned off Turnitin's AI detection from September 2025, citing unreliability and bias. Vanderbilt disabled it in 2023.
- A clean detector score proves nothing, and a high one proves nothing either.

## Stylistic cues aren't proof
There is no single reliable marker of AI text. Cues depend on context, and revision changes them (Georgiou, 2026). Editing for quality changes surface features as a side effect, but that is not the goal, and it should never be marketed as one.

## Editing doesn't change how a piece is built
A study of about 10,000 short stories found that AI stories differ from human ones in structure (stated morals, one tidy plot line, fewer time jumps), not only in wording, and that editing out surface "AI style" left those differences almost untouched: edited AI stories were still identified at about 94% macro-F1 (Russell et al., 2026). Changing structure means writing new content, which is the author's job. Human Touch edits wording and asks questions; it never restructures a story or argument to make it "read human".

## It won't help disguise authorship
No deliberate errors, fake anecdotes, invented citations or data, and no rewriting AI-generated work so it can be submitted as unassisted where that's prohibited.

## Responsibility stays with the author
The author is accountable for every claim, number and citation, whoever or whatever helped with the wording.

## If you're wrongly accused of AI use
- Keep drafts, Google Docs or Word version history, notes, data files and lab notebooks. These provenance records are far stronger than any detector score.
- Ask which tool produced the flag, and what score.
- Point to the published evidence on false positives (above).
- Ask for a conversation, not a verdict. Offer to walk through your reasoning and sources.

## What the scanner's numbers mean

`scan.py` reports writing characteristics: pattern counts, sentence-length variation, repeated openers and words, paragraph shape, readability, generic phrasing and connector density. Careful human writers often score "uniform" or "repetitive" on some of these. None of them is an AI probability, and none shows who wrote a text. Treat them as prompts for revision.

## What the meaning check can and can't do

`compare.py` catches common ways an edit changes a claim: dropped hedges, added certainty, changed numbers, citations, negations, equations, technical terms, and association turned into causation. It cannot understand meaning the way a reader does, so a clean report is not proof that nothing changed. Read the revision.
