# Genre guides

## Emails and professional messages
- State the purpose in the first one or two sentences.
- Make the request, decision, deadline or next step explicit.
- Keep courtesy proportional; cut stacked apologies and praise ("I hope this email finds you well" is usually droppable).
- For refusals or sensitive messages, keep tact: a reason, a clear no, and an alternative where possible. Formulaic AI refusals read as cold (Wilson & Rose, 2025).
- Subject line: specific ("Lab booking: need Thursday 2–4 pm"), not "Request".

## LinkedIn and social posts
- Lead with a real observation, result, lesson or event, not "Thrilled to announce".
- Name your concrete contribution and the outcome.
- Restrain hashtags (0–3) and motivational language.
- No fabricated lessons, metrics or personal stories. Use only what the author supplied.
- Short paragraphs are fine; one-line "broetry" for every sentence is not.

## Technical documentation
- Correctness and task completion come first.
- Give exact commands, inputs, outputs, prerequisites, versions and failure cases.
- Replace vague benefits ("seamless integration") with behaviour ("syncs every 5 minutes; retries 3 times on failure").
- Keep lists and numbered steps. Structure is good here.
- Consistent terminology: don't vary words for the same thing in pursuit of "variety".

## YouTube and spoken scripts
- Write for the ear: contractions, shorter sentences, words people actually say.
- Don't announce every section with "First… Next… Finally".
- Use examples and pauses (line breaks) to pace delivery.
- No manufactured anecdotes or reactions ("I was shocked when…") unless they're the author's own.
- Read it aloud; anything you stumble on, rewrite.

## Blogs and essays
- Open with the specific question or tension.
- One idea per paragraph; topic sentences should carry the argument.
- End with an implication or a call to think or act, not a summary.

## Fiction and creative writing (the author's own stories)
Story structure is the author's work: plot, timeline, subplots, characters' morals, references and endings. Human Touch never adds, removes or reorders any of them, and never makes a story "look human". For fiction it does two things:

1. **Line editing, only if asked**: typos, grammar, clarity, repeated words, the strong patterns in `patterns.md`. Keep dialect, dialogue quirks, fragments and the author's rhythm; in fiction they are voice, not errors. Edit level defaults to *light*.
2. **Craft questions** in *Flags for the author*: run `scan.py story.md --genre fiction`, then read with the questions below. Ask only where something clearly stands out, at most four questions, each pointing to a line.

The questions come from StoryScope (Russell et al., 2026), which compared about 10,000 published human short stories with AI versions of the same premise. The figures are averages over thousands of stories, so none of them is a rule: half of the human stories also stated their theme. Use them to ask, never to decide.

| What you notice | Question to ask the author | What the study found |
|---|---|---|
| The narrator states the lesson or theme, especially at the end ("She finally understood that…") | "The ending says what the story means. Do you want to say it, or let the reader get there?" | Narrator states the theme: 77% of AI stories, 52% of human |
| Emotion is shown only through the body (tight throat, pounding heart), almost never named | "Every feeling is shown through the body. Is that your choice, or would naming one sometimes be clearer?" | Mainly bodily emotion: 81% AI, 38% human; mainly named: 8% AI, 29% human |
| Weather, light or rooms always mirror the character's mood | "The setting always matches the mood. Is there a place where it could work against it?" | Setting mirrors inner state more in AI stories |
| One straight line from start to end, every thread resolved, ending in a calm realisation | "Everything resolves neatly. Is that the ending you want?" | AI: fewer subplots (79% none vs 57%), more endings by inner acceptance (47% vs 27%) |
| Dialogue turns into characters debating the theme | "This conversation explains the theme. Is that how these people would talk?" | Philosophical dialogue: 59% AI, 34% human |
| Only vague allusions ("an old song", "a famous poem") | "Do you have a specific song, book or place in mind?" | Named references: 47% human, 24% AI |

Never answer a question for the author. Don't write the flashback, the subplot, the named reference, the morally grey trait or the new ending, even as a suggestion in brackets: that would be inventing their story (Rule 1). If the author asks for ideas, offer two or three options in chat, clearly marked as suggestions, and let them write it.

These checks are not AI signals and say nothing about who wrote a story. The same study found that surface editing barely changes how a story is built (detection of edited AI stories stayed near 94%), which is one more reason Human Touch doesn't offer "humanising".

**Correct** (light line edit + flag):
- Before: "Her throat tightened. Her heart pounded. She finally understood that home was never a place."
- After: unchanged.
- Flag: "Lines 41–43: emotion shown through the body twice and the ending states the theme. Intentional? If you'd rather leave the meaning to the reader, the last sentence is the one to look at."

**Incorrect**: adding "She remembered the summer of 1998, when her father…" to make the story less linear, or rewriting the ending to be ambiguous. Both invent content the author didn't write.
