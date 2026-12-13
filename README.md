<div align="center">

<img src="docs/assets/logo.svg" alt="Human Touch" width="88">

# Human Touch

### Cut the filler. Keep the facts. Sound like you.

An Agent Skill that turns flat, padded, AI-sounding drafts into **clear, specific writing in your own voice**.<br>
Works in **Claude, ChatGPT, Antigravity and Codex** with one command: `/human-touch`.

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-1f3a5f)](skills/human-touch/SKILL.md)
[![Claude](https://img.shields.io/badge/Claude-app%20%2B%20Code-D97757?logo=anthropic&logoColor=white)](#-install)
[![Antigravity](https://img.shields.io/badge/Antigravity-skill-4285F4?logo=google&logoColor=white)](#-install)
[![ChatGPT](https://img.shields.io/badge/ChatGPT-skill-10A37F?logo=openai&logoColor=white)](#-install)
<br>
[![Release](https://img.shields.io/github/v/release/syed-imadulla/Human-Touch?color=1f3a5f&label=release)](https://github.com/syed-imadulla/Human-Touch/releases/latest)
[![Checks](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml/badge.svg)](https://github.com/syed-imadulla/Human-Touch/actions/workflows/check.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Website](https://syed-imadulla.github.io/Human-Touch/) · [Download](https://github.com/syed-imadulla/Human-Touch/releases/latest) · [Live scanner](https://syed-imadulla.github.io/Human-Touch/#scan) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

</div>

---

## 🆕 What's new

**v2.3.0: web copy, CI and a second opinion**

- **Sharper scanner.** Catches *"isn't just X, it's Y"* with curly apostrophes, word forms such as *delving* and *tapestries*, and phrases hidden behind non-breaking hyphens or spaces. Re-measured on 300 human-written abstracts: 10.7% get any flag (10.3% before).
- **Web pages, READMEs and posts.** `--genre general` adds marketing patterns (*"whether you're X or Y"*, *"that's where X comes in"*, *"ready to get started"*) and reads `.html` as visible text only. Academic checks are unchanged.
- **Proof you can back up.** "10,000+ happy customers" with no source comes back as a question for you. It is never counted as a pattern and never filled in.
- **Check every commit.** A [GitHub Action](#-check-every-commit-github-action) fails the build when your docs or thesis go over the threshold you choose (`scan.py --fail-on heavy` locally).
- **Second opinion.** A model from a [different family](#-second-opinion-from-another-model) reviews the edit for changed meaning, added facts and lost hedges. It lists problems and a verdict; it never rewrites.

**v2.2.5: feedback on your own stories.** Craft questions (a stated moral, feelings shown only through the body) based on the [StoryScope](https://arxiv.org/pdf/2604.03136) study. Your plot is never changed. [More below](#get-feedback-on-your-own-story).

Full history: [CHANGELOG.md](CHANGELOG.md).

---

## 🎯 What you get

| You get | Instead of |
|---|---|
| ✅ Writing that says **what you found, with numbers** | "This study underscores the pivotal role of…" |
| ✅ **No chatbot habits**: stock phrases, *delve*, *tapestry*, dash overuse | The usual chatbot fingerprints |
| ✅ Your **claims kept at the same strength**: every *may*, *suggests* and limitation survives | "may improve" quietly becoming "significantly improves" |
| ✅ An **automated meaning check** on every edit: numbers, citations, hedges, negations, equations | Hoping nothing changed |
| ✅ **Every change shown**: original, revised, and why | A rewritten paper you have to re-read line by line |
| ✅ Edits in **your own style** when you share a sample of your writing | One generic "clean" voice for everyone |
| ✅ Technical terms **kept exactly** | "Friendlier" synonyms that change the meaning |
| ✅ A **scan** before and after, plus writing characteristics (rhythm, repetition, readability) | Guessing whether you caught everything |
| ✅ **Citation checks**: missing references, uncited entries, malformed DOIs | Finding the gaps after a reviewer does |
| ✅ A **ready-to-paste AI-use disclosure** | Not knowing what your journal requires |
| ✅ **Web pages, READMEs and posts too** (`--genre general`): marketing patterns, visible HTML text, and a question for every unsourced "10,000+ customers" | Copy that promises proof it doesn't have |
| ✅ A **second opinion from a different model family** that reviews the edit for meaning changes, never rewrites it | One model grading its own work |
| ✅ A **GitHub Action** that checks your docs or thesis on every commit | Stock phrases creeping back in |
| ✅ **Craft questions for your own stories** (`--genre fiction`): a spelled-out moral, emotion shown only through the body, based on the [StoryScope](https://arxiv.org/pdf/2604.03136) study | A tool that rewrites your plot or fakes a "human" structure |

> 🛡️ Human Touch **never invents** facts, numbers or citations. Missing details come back as questions for you, never as guesses inside your text.

| ✅ What it is | ❌ What it isn't |
|---|---|
| An editor for writing **you** wrote (or drafted with AI and own) | A ghostwriter: it won't write papers, reviews or references from scratch |
| Careful with claims, hedges, numbers, citations and LaTeX | A paraphraser that rewrites everything |
| Built for researchers, thesis writers and non-native English authors | An AI-detector bypass: pattern flags are not evidence of AI use, and it never aims for detector scores |

---

## 👀 Before and after

<table>
<tr>
<th width="50%">Before · 6 tells</th>
<th width="50%">After · 0 tells</th>
</tr>
<tr>
<td valign="top">

In today's fast-paced world, artificial intelligence plays a pivotal role in healthcare — transforming diagnosis, treatment, and research. This study delves into the use of a robust deep-learning model to flag diabetic retinopathy in 4,200 fundus images from two district hospitals. Notably, the model matched specialist grading in 91% of cases (κ = 0.82), highlighting its potential to support, not replace, specialist review.

</td>
<td valign="top">

We tested whether a deep-learning model could flag diabetic retinopathy in 4,200 fundus images from two district hospitals. It matched specialist grading in 91% of cases (κ = 0.82), so it could support, not replace, specialist review.

</td>
</tr>
</table>

Same facts on both sides: every number, the hedge (*potential* → *could*) and the limitation survive; only the filler goes. Counts from `scan.py`.

The numbers come from the author's own draft. Human Touch rewrites; it never adds facts.

> [!NOTE]
> Human Touch is for human readers: reviewers, examiners, editors. It does not try to beat AI detectors, and no tool can promise a detector score.

### The five strongest tells

1. **Em dashes everywhere.** "AI is changing healthcare — fast." → a comma, colon or full stop.
2. **Inflated words.** *delve, underscore, pivotal, tapestry, realm* → *examine, show, important*, or the actual detail.
3. **Stock phrases.** "In today's fast-paced world…", "plays a pivotal role", "paving the way" → start with the real subject.
4. **Significance riders.** "…, highlighting the importance of X" → cut it, or make it a sentence with evidence.
5. **Claims with no source.** "Experts agree…", "Studies show…" → name the source and cite it, or cut.

Human Touch checks 40+ patterns in all. Full list: [`patterns.md`](skills/human-touch/references/patterns.md).

---

## ⚡ Install

```bash
npx skills add syed-imadulla/Human-Touch
```

One command for Claude Code, Antigravity and Codex on macOS, Linux and Windows (needs [Node.js](https://nodejs.org) 22+). It asks which apps to install to; add `-g -a claude-code`, `-g -a antigravity` or `-g -a codex` to skip the questions.

| Where | Install | Then |
|---|---|---|
| **Claude Code** | **Recommended, updates itself:** `/plugin marketplace add syed-imadulla/Human-Touch`, then `/plugin install human-touch@human-touch-marketplace`, then turn on auto-update for the marketplace in `/plugin`. Or `npx skills add syed-imadulla/Human-Touch -g -a claude-code` | type `/human-touch` |
| **Antigravity** (app, IDE, CLI) | `npx skills add syed-imadulla/Human-Touch -g -a antigravity` | type `/human-touch` (IDE: mention *Human Touch*) |
| **Codex** | **As a plugin (shows your developer name, updates from GitHub):** `codex plugin marketplace add syed-imadulla/Human-Touch`, then `codex plugin add human-touch@human-touch-marketplace` (or pick it in `/plugins`). Or `npx skills add syed-imadulla/Human-Touch -g -a codex` | type `$human-touch` |
| **Claude app** (web, desktop) | Turn on code execution in **Settings → Capabilities**, then **Customize → Skills → + → Create skill → Upload a skill** → [`human-touch.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch.zip) and switch it on | ask *"use Human Touch on this"*, or type `/human-touch` |
| **ChatGPT** | **Plugins → Add → New Plugin** → [`human-touch-plugin.zip`](https://github.com/syed-imadulla/Human-Touch/releases/latest/download/human-touch-plugin.zip). Business/Enterprise/Edu can instead use **Plugins → Skills → Create → Upload from your computer** → `human-touch.zip` | type `@human-touch` |
| **Any other AI** | No install: copy the prompt from the [website](https://syed-imadulla.github.io/Human-Touch/#install) ("Any chat AI" tab) | paste your text |

No Node.js? [`docs/INSTALL.md`](docs/INSTALL.md) has one-line `curl` and PowerShell commands, plus step-by-step help and troubleshooting for every app.

### 🔄 Updating

Human Touch improves often. How you get new versions depends on how you installed it:

| Installed with | How it updates |
|---|---|
| Claude Code plugin | Automatically, if auto-update is on for the marketplace in `/plugin`; otherwise `/plugin marketplace update human-touch-marketplace`, then update it in `/plugin` |
| `npx skills add` | `npx skills check` shows available updates; `npx skills update human-touch` installs them |
| Codex plugin | `codex plugin marketplace upgrade`, then `codex plugin add human-touch@human-touch-marketplace` if `codex plugin list` still shows the old version |
| Zip upload (Claude app, ChatGPT) | **Doesn't update by itself.** Download the [latest zip](https://github.com/syed-imadulla/Human-Touch/releases/latest), remove the old skill or plugin, and upload the new one |

Not sure which version you have? Run `python3 <skill folder>/scripts/doctor.py --check-update`. To hear about new releases, **Watch → Custom → Releases** on this repository.

**Organisations:** ChatGPT workspace admins can import this repository as a plugin marketplace (Workspace settings → Plugins → Add → Import marketplace). It syncs from GitHub daily, so everyone in the workspace stays up to date.

> When you upload a zip yourself, the app may list *you* as its owner, because it treats uploads as your own skills. Installing through the plugin marketplace or `npx` keeps the link to this repository.

---

## 💬 Usage

Paste your text after the command:

```text
/human-touch Tighten this abstract for an Elsevier journal: <paste your text>
```

Or just ask in plain words, and it picks the right job:

| You type | You get |
|---|---|
| `/human-touch` + your text | Draft, second look, final text, what changed, flags |
| `/human-touch Review my post, don't rewrite it` | Scores and suggestions only |
| `/human-touch Check my references (IEEE)` | Citation problems flagged |
| `/human-touch Clean up my draft translated from Hindi` | A full edit with translation fixes |
| `/human-touch Write my AI-use disclosure for Springer` | A disclosure statement and where it goes |
| `/human-touch Just the text, for a form: <paste>` | Only the final text |
| `/human-touch Give me feedback on my short story: <paste>` | Craft questions about your story; your plot is never changed |
| `/human-touch Tighten our landing page copy: index.html` | A web-copy edit; unsourced numbers come back as questions |
| `/human-touch Get a second opinion on that edit` | A different model family reviews the edit for meaning changes |

### Match your voice

Give it a paragraph or more that you wrote yourself, then the text to edit:

```text
/human-touch Match my style. Sample: <your own writing>  Text to edit: <draft>
```

The edit follows your sentence length, word choice and punctuation. If you use semicolons or "thus" in your own writing, they stay.

### Get feedback on your own story

```text
/human-touch Give me feedback on my short story: <your story>
```

You get a light proofread if you ask, plus a few questions about choices that stand out, for example an ending that spells out the lesson, or feelings shown only through the body (tight throat, pounding heart) and never named. The questions come from the [StoryScope study](https://arxiv.org/pdf/2604.03136) of about 61,000 human and AI stories. They are averages, not rules: Human Touch asks, you decide, and it never writes new plot, flashbacks or endings for you. With the scripts, run `python3 scan.py story.md --genre fiction`.

### Edit a file

```text
/human-touch Edit chapter2.tex
```

It edits only the prose and saves `chapter2.edited.tex` next to the original. Code, equations, citation keys, links and the reference list are never touched.

---

## 🗺️ How it works

Language models pick the most likely next word, so drafts drift toward the same safe phrases ("plays a pivotal role"), the same rhythm, and claims that are confident but unspecific. Human Touch reverses that: it finds those habits, puts your real evidence back in, and checks the result twice.

```mermaid
flowchart LR
    A["📄 Your draft"] --> B["🔎 Scan"]
    B --> C["⚖️ Protect claims"]
    C --> D{"Detail<br/>missing?"}
    D -->|yes| E["❓ Ask the author"]
    D -->|no| F["✂️ Cut tells"]
    E --> F
    F --> G{"Tells<br/>left?"}
    G -->|yes| F
    G -->|no| H["✅ Revised text<br/>+ disclosure"]
```

| Step | What happens |
|---|---|
| **Scan** | Counts writing patterns and measures rhythm, repetition and readability |
| **Protect claims** | Keeps each claim's certainty, numbers and citations; flags any claim that looks stronger than its evidence |
| **Specify** | Uses your own numbers where you gave them; otherwise asks you, outside the text |
| **Cut** | Removes tells and filler, keeps technical terms |
| **Second look** | Re-reads the draft for tells that survived, then fixes them |
| **Meaning check** | Compares original and revision: numbers, citations, hedges, negations, equations, terms |
| **Re-scan** | Checks nothing is left: `Tells: 14 → 0` |
| **Finish** | Shows every change with a reason, lists anything to double-check, writes the disclosure |

It won't over-edit: strong tells are fixed on sight, weak ones (a lone "moreover") only when they cluster, and casual writing is mostly left alone.

---

## 🔎 What it checks

| Category | Examples |
|---|---|
| Punctuation | Em dashes, mixed quotes, chat symbols |
| Words | *delve, underscore, pivotal, meticulous, realm, tapestry* and 50+ more |
| Phrases | "in today's fast-paced world", "plays a pivotal role", "paving the way" |
| Patterns | "not only… but also", "…, highlighting the importance of", uncited "studies show" |
| Chatbot leftovers | "Certainly!", "I hope this helps", `[insert citation]` |
| Consistency | Values in the abstract that the results never state, sample sizes that differ between sections, abbreviations defined twice, mixed British/American spelling |
| Kept as-is | *significant, robust, power, bias* when technical; code, equations, citations, links, the reference list |

---

## 📏 Evidence

What has been measured so far, and what hasn't:

| Claim | Evidence | Status |
|---|---|---|
| The scanner rarely flags real human writing | 10.7% of 300 (10.8% of 1,430 on v2.1) pre-ChatGPT ACL/NAACL abstracts get any flag ([BENCHMARK.md](docs/BENCHMARK.md)). For comparison, a 2023 study found AI detectors flagged 61% of non-native English (TOEFL) essays as AI-written ([Liang et al.](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10557945/)) | ✅ measured |
| The meaning checker catches common meaning changes | Every incorrect edit in [`examples.md`](skills/human-touch/references/examples.md) is flagged (tested in CI) | ✅ measured |
| Installs work | `npx skills add` and the ChatGPT plugin upload confirmed by a real user | ✅ confirmed |
| Human Touch beats the same AI without it | Blind judge from the other model family preferred Human Touch in 10/15 (Claude) and 12/15 (ChatGPT) cases; with it, 100% of numbers kept and 0 hype words added ([results](docs/BENCHMARK.md#skill-vs-plain-ai)) | ✅ measured (v2.2.0, 15 cases); 2.2.1 fixes not yet re-measured |
| It handles a full paper end to end | Case study in Claude and ChatGPT: [`docs/case-study/`](docs/case-study/README.md) | ⏳ pending |

---

## 🧰 The tools

Small scripts ship inside the skill. The assistant runs them for you; you can also run them yourself. Standard library only, Python 3.8+, offline, and they read `.txt`, `.md`, `.tex`, `.html` (visible text only) and `.docx`.

| Command | What it tells you |
|---|---|
| `scan.py paper.docx --field medicine` | Writing patterns with line numbers and section, plus writing characteristics: rhythm, openers, repetition, readability, stance (hedges, boosters, self-mention against the field's typical range), passive voice, vocabulary variety, undefined acronyms, tense per section, hardest sentences |
| `scan.py index.html --genre general` | Web pages, READMEs, posts and emails: adds marketing patterns ("whether you're X or Y", "that's where X comes in") and asks where unsourced numbers ("10,000+ happy customers") come from |
| `scan.py story.md --genre fiction` | Craft questions for your own story (see *Get feedback on your own story*) |
| `scan.py README.md --fail-on heavy` | Exit code 1 above the threshold, for CI (see *Check every commit*) |
| `compare.py original.docx revised.docx` | A change table (original → revised) with meaning checks on every changed sentence |
| `evaluate.py original.docx revised.docx` | A PASS/FAIL scorecard for the edit: meaning flags, references, citations, patterns, readability, hedging |
| `cite.py paper.docx` | Missing and uncited references with "did you mean" hints, numbering order, duplicates, malformed DOIs, missing BibTeX fields, Zotero/Mendeley fields, claims with no citation. `--verify` looks DOIs up on Crossref (opt-in; sends DOIs only) |
| `track.py paper.docx revised.txt` | `paper.edited.docx` with every edit as a Word tracked change you accept or reject |
| `report.py paper.docx -o report.html` | One self-contained HTML report you can open offline or share |
| `second_opinion.py original.txt revised.txt --writer claude` | A review-only prompt for a model from a **different** family, with the meaning-check flags. `--run` sends it to an installed `codex`, `claude` or `gemini` CLI from another family (opt-in; sends both texts to that provider) and returns problems plus a verdict |
| `doctor.py` | Checks that the skill is installed correctly |

Put a `.humantouch.json` next to your paper to set your field and silence words you use on purpose: `{"field": "medicine", "allow": ["robust"]}`.

```bash
python3 skills/human-touch/scripts/compare.py original.txt revised.txt
```

```text
| # | Original                                    | Revised                                   | Checks                                               |
| 1 | Results suggest that the proposed method    | The proposed method significantly         | ⚠ hedges: uncertainty removed: may, suggest          |
|   | may improve accuracy.                       | improves accuracy.                        | ⚠ boosters: certainty added: significantly           |
| 3 | We did not test the method on paediatric    | We tested the method on paediatric data.  | ⚠ negations: negation changed                        |
|   | data.                                       |                                           |                                                      |
```

None of these tools estimates whether a text was written by AI. The scanner describes writing characteristics; the meaning check catches common ways an edit changes a claim, but a clean report is not proof that nothing changed. How often the scanner flags real human writing is measured in [`docs/BENCHMARK.md`](docs/BENCHMARK.md). Full list of patterns: [`patterns.md`](skills/human-touch/references/patterns.md) · Browser version: [live scanner](https://syed-imadulla.github.io/Human-Touch/#scan)

### 🚦 Check every commit (GitHub Action)

Keep stock phrases out of your docs, website or thesis repository. Add this workflow, set the files, and the check fails when a file goes over the threshold:

```yaml
# .github/workflows/writing.yml
name: Writing check
on: [push, pull_request]
jobs:
  human-touch:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: syed-imadulla/Human-Touch@v2.3.0
        with:
          files: "README.md docs/**/*.md"   # files or globs, spaces or new lines
          genre: general                    # academic, general or fiction
          fail-on: heavy                    # any, light or heavy
```

`fail-on: heavy` is a sensible start; tighten to `light` once the copy is clean. Empty files and globs that match nothing fail too, so a broken path can't pass silently. Locally: `python3 scan.py README.md --genre general --fail-on light`. Like every scan, a pass means "few known patterns", not "good writing" and not "human-written".

### 🔁 Second opinion from another model

A model is bad at spotting its own habits. After an edit, ask a different family (Claude ↔ GPT ↔ Gemini) to **review** it. The reviewer doesn't rewrite: it lists each place where the meaning changed, something was added or lost, or stock phrasing remains, and ends with `VERDICT: OK` or `VERDICT: CHANGES NEEDED`.

```bash
python3 second_opinion.py original.txt revised.txt --writer claude          # prints a prompt to paste into ChatGPT or Gemini
python3 second_opinion.py original.txt revised.txt --writer claude --run    # runs an installed codex or gemini CLI instead
```

Findings are suggestions: check each against your original, then run `compare.py` again. Without `--run`, nothing leaves your machine.

---

## ❓ FAQ

<details>
<summary><b>Will it make my text "0% AI" on Turnitin or GPTZero?</b></summary>
<br>
No tool can promise that, and Human Touch doesn't try. Detectors are unreliable in both directions and often flag non-native English writers. Human Touch makes the writing genuinely better; your drafts and an honest disclosure protect you more than any score.
</details>

<details>
<summary><b>Do I need to disclose that I used it?</b></summary>
<br>
Often, yes. Most journals and many universities ask you to disclose AI help beyond basic grammar. Human Touch writes the statement and tells you where it goes.
</details>

<details>
<summary><b>Will it change my meaning or invent references?</b></summary>
<br>
It's built not to: it keeps every hedge, number, citation and limitation, runs an automated meaning check on each edit, and never adds references. Automated checks can't catch everything, so you get a table of every change to accept or reject. Always read the result.
</details>

<details>
<summary><b>Can it make an AI-written story read as human?</b></summary>
<br>
No. The StoryScope study found that AI and human stories differ in how they are built (stated morals, one tidy plot line, fewer time jumps), not only in wording, and that editing the wording left those differences almost untouched: edited AI stories were still identified about 94% of the time. Changing structure means writing new story, which is the author's job. Human Touch helps you edit and question your own story; it doesn't disguise one.
</details>

---

## 📚 Sources

Human Touch's rules and checks come from published research. Each source is summarised, with its limits, in [`sources.md`](skills/human-touch/references/sources.md).

**How AI writing differs from human writing**
- Kobak et al. (2025), [*Delving into LLM-assisted writing in biomedical publications through excess vocabulary*](https://doi.org/10.1126/sciadv.adt3813), Science Advances. The "excess vocabulary" behind the tell-word list.
- Jiang & Hyland (2025–26), studies of stance, engagement, metadiscourse and lexical bundles in ChatGPT vs student essays (Applied Linguistics Review, English for Specific Purposes, Written Communication, Applied Linguistics, JEAP). The basis for keeping hedges and the author's stance.
- Tudino & Qin (2024), *A corpus-driven comparative analysis of AI in academic discourse*, Lingua 312. Overused "academic" vocabulary and uniform structure.
- Georgiou (2026), [*What distinguishes AI-generated from human writing? A rapid review*](https://doi.org/10.3390/bdcc10020055), Big Data and Cognitive Computing. No single reliable marker; why scan results are not an AI score.

**Stories and fiction**
- Russell, Rajendhran, Pham, Iyyer & Wieting (2026), [*StoryScope: Investigating idiosyncrasies in AI fiction*](https://arxiv.org/pdf/2604.03136), COLM 2026. About 10,000 human short stories, each paired with versions by five AI models. AI stories stated their theme more often (77% vs 52%) and showed emotion through the body more (81% vs 38%); surface editing barely changed how a story is built. The basis for story mode's questions.
- O'Sullivan (2025), [*Stylometric comparisons of human versus AI-generated creative writing*](https://doi.org/10.1057/s41599-025-05986-3), Humanities and Social Sciences Communications.

**Why detector scores prove nothing**
- Liang et al. (2023), [*GPT detectors are biased against non-native English writers*](https://www.cell.com/patterns/fulltext/S2666-3899(23)00130-7), Patterns. 61% average false-positive rate on TOEFL essays.
- Weber-Wulff et al. (2023), *Testing of detection tools for AI-generated text*, International Journal for Educational Integrity 19, 26. 14 tools, none above 80% accuracy.

**Emails**
- Wilson & Rose (2025), [*A genre, scoring, and authorship analysis of AI-generated and human-written refusal emails*](https://doi.org/10.1177/23294906251322890), Business and Professional Communication Quarterly.

**Disclosure policies**
- [COPE](https://publicationethics.org/guidance/cope-position/authorship-and-ai-tools), [Elsevier](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals), [Springer Nature](https://group.springernature.com/gp/group/ai/ai-guidance-for-our-researchers-and-communities), [Taylor & Francis](https://taylorandfrancis.com/our-policies/ai-policy/), [Science](https://www.science.org/content/blog-post/change-policy-use-generative-ai-and-large-language-models), [ICMJE](https://www.icmje.org)

**Further reading (practitioner guides, not evidence)**
- Wikipedia, [*Signs of AI writing*](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)

## 🔒 Security

Plain Markdown instructions plus one Python script. No network, no telemetry, no hooks: Human Touch itself never sends your text anywhere. To report a problem, see [SECURITY.md](SECURITY.md).

## 📄 License

Open source under the **[MIT License](LICENSE)**. Use, copy, modify and share it, including in your own projects, as long as you keep the copyright notice.

<sub>© 2026 Syed Imadulla · Made for writers who want to sound like themselves.</sub>
