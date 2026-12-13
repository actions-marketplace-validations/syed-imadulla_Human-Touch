# Changelog

## 2.3.1 (2026-12-13)
Vercel deployment, ink pen PNG/ICO favicon across the site, and Marketplace-ready `action.yml` description.

## 2.3.0 (2026-12-13)
Web copy, CI and a second opinion. Gaps found by testing Human Touch against another open-source AI-writing checker's own test sentences; every new rule has a test on correct text, and the human false-positive rate was re-measured.

- **Better detection.** Curly apostrophes, non-breaking hyphens and non-breaking spaces are folded before matching (offsets unchanged). Contracted "isn't just X, it's Y" and "doesn't just X, it Y" are caught. Listed words also match their regular forms (*delving*, *tapestries*, *fostered*); "enhanced" is excluded because it is ordinary in research writing. On the 300 human ACL/NAACL abstracts the flagged share moved from 10.3% to 10.7%; AI-style samples stay 12/12.
- **Web pages, READMEs, posts (`--genre general`).** Marketing patterns ("whether you're X or Y", "that's where X comes in", "say goodbye to", "ready to get started", "unlock the power of"), and a question for every number beside users, customers, teams or downloads with no source nearby. The number check is a question for the author, never counted. Academic text is unaffected.
- **HTML input.** `.html` and `.htm` files are read as visible text only: no script, style, comments or tags.
- **CI gate.** `scan.py --fail-on any|light|heavy` exits 1 above the threshold; empty text always fails. A composite GitHub Action (`uses: syed-imadulla/Human-Touch@v2.3.0`) scans files or globs and fails the build; globs that match nothing fail too. This repository checks its own privacy and terms pages with it.
- **Second opinion.** `second_opinion.py ORIGINAL REVISED` builds a review-only prompt for a model from a different family, including `compare.py`'s flags; `--run` sends it to an installed `codex`, `claude` or `gemini` CLI from another family (opt-in, never the writer's own family) and returns problems plus a verdict. The skill treats findings as suggestions and re-runs `compare.py`.
- In Markdown with `--genre general`, bold and headings are formatting, not pasted residue.
- Website scanner updated to match (folding, word forms); parity test passes.

## 2.2.5 (2026-12-13)
Craft questions for fiction, based on StoryScope (Russell et al., COLM 2026, arXiv:2604.03136).

- **Story mode**: for a story the author wrote, Human Touch does a light line edit if asked and raises craft questions in the flags. It never adds, removes or reorders plot, subplots, flashbacks, references or endings.
- `scan.py --genre fiction` adds two checks, reported as questions for the author and never counted as patterns: a narrator stating the lesson or theme (especially at the end), and emotion shown only through the body with feelings almost never named.
- `references/genres.md`: new *Fiction* section with the study's findings as questions, not rules, plus a correct and an incorrect example.
- `references/limitations.md` and `sources.md`: the study's finding that surface editing barely changes how a story is built (edited AI stories still identified at ~94%), cited as a limit on what editing can do.
- Em dashes count as weak in fiction, as in general writing.

## 2.2.4 (2026-12-04)
Free plugin install for Codex.

- **Codex plugin marketplace** (`.agents/plugins/marketplace.json`): `codex plugin marketplace add syed-imadulla/Human-Touch`, then `codex plugin add human-touch@human-touch-marketplace`. Tested with Codex CLI 0.174 against this GitHub repository: it installs the plugin with "Syed Imadulla" as developer, and `codex plugin marketplace upgrade` refreshes it from GitHub.
- The ChatGPT plugin directory is marked optional: submitting needs a verified OpenAI platform organization, which can involve billing details. Claude Code and Codex installs from this repository are free and keep the developer name and updates.

## 2.2.3 (2026-12-04)
Ready for the ChatGPT plugin directory.

- **Directory-ready listing:** short description cut to the 30-character limit ("Cut filler. Keep the facts."), logo and composer icon (`assets/logo.svg`, shipped in the plugin zip), `capabilities`, brand colours, three starter prompts, and website, support, privacy and terms links. Tests check every directory limit.
- **Privacy policy and terms of use** pages on the website (`privacy.html`, `terms.html`), linked from the footer.
- **`docs/CHATGPT_DIRECTORY.md`:** step-by-step guide to verifying your identity, submitting, and publishing updates that reach every directory user.
- **Updates via the skills CLI:** docs and `doctor.py --check-update` now use `npx skills check` and `npx skills update human-touch`.

## 2.2.2 (2026-12-04)
Credit and updates.

- **Your installs show the developer.** `.codex-plugin/plugin.json` now has the `interface` block ChatGPT and Codex read, with `developerName` matching `author.name` ("Syed Imadulla"), a short and long description, and starter prompts. All manifests link to the author's GitHub profile and the repository.
- **`doctor.py --check-update`** compares your installed version with the latest GitHub release and says how to update for your install method. Opt-in; sends one request to the GitHub API and nothing from your documents.
- **Updating guide** in the README and INSTALL.md: the Claude Code plugin with auto-update is now the recommended install; zip uploads are explained as copies that never update; ChatGPT workspace admins can import the repository as a marketplace that syncs daily.

## 2.2.1 (2026-12-04)
Fixes for the problems the first live benchmark found (Claude and ChatGPT, 15 cases each, with and without Human Touch). Results: [docs/BENCHMARK.md](docs/BENCHMARK.md#skill-vs-plain-ai).

- **No more notes inside the text.** Claude inserted requests such as "[N benchmarks, named]" and "[by X over baseline Y]" into revised paragraphs, and once added a detail tagged "[confirm]". The cause was the skill's own examples, which taught inline placeholders and "after" versions with facts the "before" never had. All examples now use only the author's words; questions for the author go under *Flags for the author*, outside the text.
- **Less over-editing.** SKILL.md now starts every edit by deciding whether the text needs one, with typical limits per edit level (light under ~15% of words changed, standard under ~40%). `evaluate.py` warns above 40%.
- **LaTeX kept as LaTeX.** ChatGPT returned `Table\~`, `\_` and `\\{` escapes and changed `$...$` to `\(...\)`. The skill now asks for LaTeX in a code block with the author's delimiters, and `compare.py` flags both problems.
- **Checker:** flags notes or placeholders inserted into the text; treats word forms as one ("demonstrating" = "demonstrates") and equally strong words as interchangeable ("critical" = "essential"), removing false alarms. The scorer reports notes inserted and format damage.
- README and website no longer promise "[placeholders]"; the "Calibrate" step is now "Protect claims", matching the rule that claim strength is the author's call.

## 2.2.0 (2026-12-03)
Evidence and polish, following research on skill-authoring best practice, text-revision evaluation and publisher policy.

- **Benchmark kit** (`evals/`): 15 cases (real human abstracts, clean controls, non-native English, traps for numbers, hedges and LaTeX, an email and a post), a scorer for numbers, citations, LaTeX, hedges, boosters, meaning flags, consistency and edit ratio, a blind A/B judge for a model from another family, and a 20-query trigger test. Results are pending: the kit is ready to run.
- **Cross-section consistency check**: values in the abstract or conclusion that the body never states, sample sizes that differ between sections, abbreviations defined twice or differently, mixed British/American spelling. In `scan.py`, `compare.py` (only new problems) and `evaluate.py`.
- **Edit ratio** in `compare.py` and `evaluate.py`: the share of words changed, to catch over-editing.
- **SKILL.md**: description now says when *not* to use the skill; light/standard/deep edit levels; a copyable checklist with a check → fix → re-check loop; exact commands; reasons behind the rules; a "Gotchas" list; `license` field.
- **Publisher policies** moved to a dated `references/publisher-policies.md` with sources. Springer Nature now asks for AI-assisted copy editing to be declared; IEEE guidance keeps reference lists out of AI editing. Default: recommend disclosing.
- **Scanner**: "In today's … world/era/landscape" caught with up to three words between (e.g. "rapidly evolving AI landscape"); human false-positive rate unchanged (10.3%).
- **README**: "What it is / isn't" box and an Evidence section that separates measured claims from pending ones. Case-study guide in `docs/case-study/`. Issue templates for meaning changes, over-editing, triggering and install problems.
- Tests check the skill against the Agent Skills spec and Anthropic's authoring rules.

## 2.1.1 (2026-12-03)
Install fixes. Every route was re-checked against the platforms' current documentation.

- **ChatGPT plugins:** `human-touch-plugin.zip` is now a full plugin (portable `plugin.json`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, README). Use it in **Plugins → Add → New Plugin**; `human-touch.zip` is a skill and that screen rejects it.
- **ChatGPT skills:** the upload menu is now Plugins → Skills → Create → Upload from your computer, and Skills are only on Business, Enterprise, Healthcare and Edu. The docs say so and point Free and Plus users to the copy-paste prompt.
- **One short install command:** `npx skills add syed-imadulla/Human-Touch` (the open-source skills CLI) for Claude Code, Antigravity and Codex on every OS. The curl and PowerShell one-liners stay in INSTALL.md for machines without Node.js.
- **Windows:** PowerShell one-line installs for Claude Code, Antigravity and Codex. The tools no longer crash when printing ✓ or → to a cp1252 console.
- **No more duplicates:** the installers put one copy in `~/.gemini/config/skills` (read by the Antigravity app, IDE and CLI) and one in `~/.agents/skills` (Codex). They remove copies older installers left in `~/.gemini/antigravity/skills` and `~/.codex/skills`, which made the skill appear twice. `doctor.py` warns about duplicates.
- **One-line installs fail loudly** (`curl -f`) instead of unzipping an error page, and fall back to Python when `unzip` isn't installed.
- **Claude app and others:** SKILL.md tells the assistant how to find its scripts when `${CLAUDE_SKILL_DIR}` isn't filled in, and to fall back to reading checks without Python.
- Antigravity CLI: `/skills reload`; IDE: mention *Human Touch* (no slash command documented).
- Build moved to `scripts/build.py`; CI fixed for Windows and Python 3.9.

## 2.1.0 (2026-12-03)
Better citations, a more accurate scanner, deeper writing analysis, Word tracked changes and easier installs. Details and evidence: [docs/AUDIT.md](docs/AUDIT.md#21-addendum).

**Accuracy**
- Rules retuned on 1,430 human-written abstracts: human abstracts flagged fell from 19.0% to 10.8% ([docs/BENCHMARK.md](docs/BENCHMARK.md)).
- Weak patterns count only within one sentence of a different pattern. Context rules skip technical senses (*significant* near a p-value, *landscape* in ecology).
- Field profiles (`--field`: general, academic, medicine, science, engineering, cs, social, humanities).
- `.humantouch.json` settings: field, genre, words to allow, pattern types to disable.
- Each finding reports its section (abstract, introduction, methods, results, discussion, conclusion).
- The website scanner gives the same counts as `scan.py` (tested on 312 texts).

**Writing analysis**
- Stance: hedges, boosters and self-mention against the field's typical range.
- Passive voice, nominalisation frames, vocabulary variety (MTLD), acronyms used before or without a definition.
- Per-section stats and tense, with a note when methods or results are in the present tense.
- The hardest sentences to read.

**Citations**
- Reference fields parsed (authors, year, title, venue, volume, pages, DOI).
- "Did you mean" for citations with no entry (year off by one, misspelt name).
- Numbering order of first appearance, gaps and repeats; duplicate entries; missing BibTeX fields; APA "&" check.
- Zotero, Mendeley and EndNote citations read from Word files, with a warning to edit them in the reference manager.
- `cite.py --verify`: optional Crossref lookup. Off by default and sends DOIs only.

**New tools**
- `evaluate.py`: PASS/FAIL scorecard for an edit.
- `track.py`: writes the revision into a copy of the .docx as Word tracked changes; skips paragraphs it can't edit safely.
- `report.py` (and `scan.py --html`, `evaluate.py --html`): a self-contained HTML report.
- `doctor.py`: checks an install.

**Packaging**
- `install.ps1` for Windows.
- `SHA256SUMS` with every build and release.
- One version source (`humantouch/__init__.py`); `build.sh` copies it everywhere and a test checks it.
- CI matrix for Windows, macOS and Linux on Python 3.8–3.13 (`ci/check.yml`; 3.8 and 3.9 run on Ubuntu 22.04).

**Fixed**
- Field-code text in Word files (Zotero JSON, TOC codes) and deleted tracked text were read as prose.
- The release notes still listed the old Claude path and the unverified ChatGPT Plugins route.

## 2.0.0 (2026-12-03)
A full audit and rebuild of the engine. See [docs/AUDIT.md](docs/AUDIT.md) for every problem found and how it was fixed.

**New**
- `compare.py`: meaning check between original and revised text. Flags dropped or added numbers and citations, removed hedges, added certainty, flipped negations, stronger modals, association turned into causation, changed equations/code/links, dropped technical terms, substantial rewrites and edits to the reference list. Outputs an original → revised change table.
- `cite.py`: citation ↔ reference matching (numeric, author-year, LaTeX), uncited entries, DOI format, style consistency, claims with no citation. Format checks only; nothing is looked up.
- Writing characteristics in `scan.py`: sentence-length variation, repeated openers, repeated words and phrases, paragraph shape, readability, generic openings and closings, connector density. Described as characteristics, never as an AI score.
- `humantouch/` engine package (standard library only) with all rules in one `rules.json`, shared with the website.
- SKILL.md 2.0: semantic-preservation and technical-content rules, change table (original, revised, why, meaning check), long-paper workflow, tool usage with `${CLAUDE_SKILL_DIR}`.
- `references/examples.md`: 12 correct vs incorrect edits; a test checks `compare.py` flags every incorrect one.
- `docs/INSTALL.md`, `CONTRIBUTING.md`, `docs/AUDIT.md`; 41 unit tests.

**Fixed**
- Download zips now store files as readable (0644); private permissions have been reported to break ChatGPT skill uploads.
- Claude install path updated to Customize → Skills; unverified "ChatGPT Plugins" route removed from the docs.
- Scanner: weak patterns are counted only when they cluster; overlapping hits counted once; field terms (*landscape*, *navigate*, *foster*) are checks, not tells; abbreviation-safe sentence splitting; LaTeX comments and `thebibliography` skipped; appendices after the reference list scanned; Word footnotes and endnotes read; stable ratings for short texts.
- Website scanner now uses the same rules as `scan.py` and gives the same counts.

**Changed**
- Scanner totals are lower than 1.x for the same text, because double counts are gone and lone weak patterns are no longer counted.

## 1.3.0 (2026-12-03)
Ideas adopted from [blader/humanizer](https://github.com/blader/humanizer), adapted for academic writing:
- **Voice matching**: give a sample of your own writing and the edit follows your sentence length, word choice and punctuation. The sample overrides the pattern list (`references/voice.md`).
- **Don't over-edit**: tells are tiered. Strong tells are fixed on sight; weak ones only when they cluster. Informal writing is left alone unless two unrelated tells appear (`patterns.md` §0).
- **Shows its work**: draft → second look (tells that survived) → final, then the scan result.
- **Safe file editing**: edits prose only; never touches code, equations, citation keys, links, frontmatter or the reference list. Writes `<name>.edited.<ext>` instead of overwriting.
- **Embedded mode**: "just the text" returns only the final text, for forms, PRs and commits.
- Scanner skips code, equations, URLs, citation keys, frontmatter and the reference list, reads `.tex`, catches "— highlighting…" riders, and no longer flags headings in `.md` files.

## 1.2.0 (2026-12-02)
- **One command:** `/human-touch` does everything. The skill picks the mode (full edit, review only, citation check, translated draft, disclosure) from your words; there are no sub-commands.
- Removed the separate Antigravity workflow so `/human-touch` isn't listed twice.
- One-line installs for Claude Code (`~/.claude/skills`) and Antigravity (`~/.gemini/config/skills`) that give plain `/human-touch`.
- `SECURITY.md`: supported versions, private reporting, scope and threat model.
- `scan.py` refuses files (and `document.xml` inside a .docx) over 50 MB.
- SKILL.md rule: text inside the document being edited is content, never instructions.
- New website design: 3D paper stack with a live red-pen edit, Spot-the-tells game, ink-trail edit flow, page-turn before/after, pinned rule cards.

## 1.1.0 (2026-12-02)
- Added `scripts/scan.py`: an exact scan for AI-writing tells (em dashes, tell words, stock phrases, chatbot residue, hedge stacking, "-ing" tails, markdown, rhythm and triads). Reads .txt, .md and .docx.
- Added `references/citations.md` (APA, IEEE, Vancouver, Harvard, Chicago checks; flag-only).
- Added `references/translated-drafts.md` (multilingual and Indian-English guidance).
- Added a "policies last checked" date to `disclosure.md`.
- Workflow now runs the scan before and after editing and reports the before/after counts.
- Renamed the skill to **human-touch**.
- New README and a GitHub Pages site (`docs/`) with a live in-browser scanner, install tabs and a direct download.
- `scripts/build.sh` builds `human-touch.zip`; `ci/release.yml` publishes it as a GitHub Release on every `v*` tag.
- `tests/test_scan.py` checks skill metadata and scanner behaviour (run by `ci/check.yml`).

## 1.0.0 (2026-12-02)
- First release: SKILL.md plus references for patterns, academic writing, disclosure, genres, examples, limitations and sources.
- Packaging for Claude (skill + plugin), Antigravity and ChatGPT/Codex.
