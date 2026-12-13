# Benchmarks

Two questions: does Human Touch beat the same AI without it ([Skill vs plain AI](#skill-vs-plain-ai)), and how often does the scanner flag writing a person wrote ([Scanner false positives](#scanner-false-positives))?

## Skill vs plain AI

**Run:** 4 December 2026, Human Touch 2.2.0, scored with the 2.2.1 checker. 15 cases ([`evals/`](../evals/README.md)), each sent in a fresh chat with and without the skill: Claude Desktop app (Sonnet 5.5) and ChatGPT web (GPT-6). Raw outputs, judge prompts and verdicts are in [`evals/results/`](../evals/results/) and [`evals/judge/`](../evals/judge/).

**Result:** a blind judge from the other model family preferred the Human Touch version in 10 of 15 Claude cases and 12 of 15 ChatGPT cases. With the skill, no numbers were lost and no hype words were added, but it over-edited clean text and, in Claude, put notes inside the text. Those problems are fixed in 2.2.1; the fixes have not been re-measured yet.

### Blind judge (first reading of each pair)

| Editor | Judge | Human Touch preferred | Plain AI preferred | Tie |
|---|---|---|---|---|
| Claude | ChatGPT | 10 | 5 | 0 |
| ChatGPT | Claude | 12 | 2 | 1 |

Each pair was also judged with A and B swapped; including those, Human Touch was preferred 20 of 30 (Claude) and 24 of 30 (ChatGPT) times.

### Automated checks (totals over 15 cases)

| | ChatGPT plain | ChatGPT + Human Touch | Claude plain | Claude + Human Touch |
|---|---|---|---|---|
| Numbers kept | 86% | **100%** | 99% | **100%** |
| Citations added (invented) | 0 | 0 | 0 | 0 |
| Boosters added (*significant*, *demonstrate*) | 8 | **0** | 0 | 0 |
| Hedges removed | 7 | 5 | 8 | 4 |
| High-severity meaning flags | 23 | **7** | 9 | 8 |
| Notes or placeholders put inside the text | 0 | 0 | 0 | **18** |
| LaTeX formatting damaged (cases) | 1 | 2 | 0 | 0 |
| Share of words changed, clean controls | 83% | 75% | 52% | **29%** |
| Writing patterns before → after | 31 → 17 | 31 → **6** | 31 → 1 | 31 → 5 |

Most "hedges removed" with Human Touch are stacked hedges simplified to one ("may suggest a possible" → "suggest a possible"), which the rules allow.

### What it found, and what 2.2.1 changed

| Problem | Seen in | Fix in 2.2.1 |
|---|---|---|
| Notes such as "[N benchmarks, named]" and "[by X over baseline Y]" inserted into the revised text; once a detail tagged "[confirm]" | Claude + HT: 4 of 15 cases | Root cause was the skill's own examples. Examples rewritten; questions now go under *Flags for the author*; `compare.py` flags inserted notes |
| Clean paragraphs rewritten heavily (75% of words in one ChatGPT case) | Both, worst in ChatGPT | "Decide before you edit" step and edit-level limits; `evaluate.py` warns above 40% |
| LaTeX returned with `\_`, `\~`, `\\{` escapes; `$...$` changed to `\(...\)` | ChatGPT + HT: 2 trap cases | LaTeX in a code block with the author's delimiters; `compare.py` flags both |
| Checker false alarms on "critical" → "essential" and "demonstrating" → "demonstrates" | Scoring | Word forms and equally strong words grouped |

### Limits

- **Small:** 15 cases, one run per condition. Several cases are synthetic (written by Claude) and labelled in `evals/evals.json`.
- **Judges:** AI judges have biases. The ChatGPT runs were judged by the Claude session that helped build Human Touch, not a fresh chat; it read each pair without the answer key, but a fresh-chat re-judge would be fairer.
- **Version:** these are 2.2.0 results. Re-run the affected cases after installing 2.2.1 to measure the fixes.
- Model versions change; app, model and date are in `evals/runs.csv`.

## Scanner false positives

How often does `scan.py` flag writing that a person wrote? This page reports what was measured, how, and what it does not show.

## Data

- **Human text:** 1,430 abstracts from the ACL 2020 and NAACL 2021 proceedings (ACL Anthology, CC BY 4.0). They were written before ChatGPT's release in November 2022, so they are very unlikely to contain AI-generated text. A random sample of 300 ships in `tests/bench/human_sample.json`.
- **AI-style text:** 12 abstracts in `tests/bench/ai_style.txt`, written by Claude for this test in a deliberately AI-polished style. They are synthetic, describe no real research, and are labelled as such in the file.

A human abstract with one or more counted patterns is treated as a false positive. That is strict: some of those flags are fair style advice (for example "utilize" → "use") even in human writing.

## Results

Default settings (`field: academic`, em dashes strong).

| Version | Human abstracts flagged | Patterns per 1000 words (human) |
|---|---|---|
| 2.0.0 | 271 / 1,430 (19.0%) | 2.68 |
| **2.1.0** | **155 / 1,430 (10.8%)** | **1.64** |

| 2.1.0 with field | Human abstracts flagged | Patterns per 1000 words |
|---|---|---|
| `academic`, `cs`, `medicine` | 155 (10.8%) | 1.64 |
| `general`, `humanities` (em dashes weak) | 117 (8.2%) | 1.35 |

AI-style set (2.1.0): 12 / 12 flagged, 85 patterns per 1000 words.

Remaining flags on human text, most common first: single tell words that cluster with another pattern (*moreover*, *comprehensive*, *furthermore*, *utilize*, *facilitate*), em dashes (counted in academic writing by policy), and stock phrases.

## What changed between 2.0 and 2.1

- Weak patterns count only when a different pattern is within one sentence in the same paragraph, the same type repeats three or more times in the paragraph, or the paragraph has three or more distinct patterns. 2.0 counted any two weak patterns anywhere in a paragraph.
- Phrases common in human abstracts became weak: *bridge the gap*, *shed light on*, *pave the way*, *plays an important/key role*, en dashes used as dashes, and "-ing" riders with *demonstrating, illustrating, reflecting, marking*.
- Context rules: *significant* near a p-value or test, *robust* near estimator or regression, *landscape* in ecology, and similar, are not reported.
- Field profiles set whether em dashes are strong (academic, science, medicine, engineering, cs, social) or weak (general, humanities).

## What this does not show

- **Not a detector evaluation.** These numbers say how often the scanner suggests style edits on human text. They say nothing about any AI detector, and Human Touch does not estimate whether text was written by AI.
- **The AI-style set is small and circular.** It was written to contain the patterns the scanner looks for, so 100% recall is expected and proves little. Real AI-assisted drafts are more varied.
- **One genre.** Computational-linguistics abstracts. Other fields, and full papers rather than abstracts, will give different numbers.
- **Rules were tuned on this corpus.** The 2.1 retune looked at false positives in these same abstracts, so the 2.1 figure is optimistic. The bundled 300-abstract sample gives 10.7% on v2.3 (10.3% before word forms such as *delving* and *tapestries* were matched); a held-out corpus from another field would be a fairer test.

## Reproduce

```bash
python3 tests/bench/run.py                     # bundled sample
python3 tests/bench/run.py my_abstracts.json   # any JSON list of human-written texts
```
