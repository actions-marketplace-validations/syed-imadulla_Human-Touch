#!/usr/bin/env python3
"""
human-touch second opinion: ask a model from a DIFFERENT family to review an edit.

The reviewer does not rewrite. It compares the original with the revision and lists every
place where the meaning changed, something was added or lost, or stock phrasing remains,
then gives a verdict. Its findings are suggestions: check each one, restore the author's
wording where it is right, and run compare.py again.

Usage:
    python3 second_opinion.py original.txt revised.txt                 # print the prompt to paste
    python3 second_opinion.py original.txt revised.txt --writer claude --run
    python3 second_opinion.py original.txt revised.txt --run codex --timeout 300

--writer is the family that made the edit (claude, gpt, gemini); --run picks a CLI from a
different family that is installed (codex, claude or gemini). --run sends both texts to that
provider, so use it only when the author agrees. Without --run nothing leaves the machine.

Exit codes: 0 reviewer verdict OK (or prompt printed), 1 changes needed or no verdict,
2 usage or input error, 124 timeout, 127 no CLI from another family installed.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from humantouch import __version__  # noqa: E402
from humantouch.reader import InputTooLarge, read_text  # noqa: E402

FAMILY_OF = {"claude": "claude", "codex": "gpt", "gemini": "gemini"}
ORDER = ["codex", "claude", "gemini"]

INSTRUCTIONS = """You are reviewing an edit for meaning, not rewriting it. ORIGINAL is the author's text. REVISED is an \
edited version made by another AI model. The author is responsible for every claim, so the edit must not change what \
the text claims.

Compare them sentence by sentence and report every place where the REVISED text:
1. changes the strength of a claim: a hedge removed or added (may, might, suggests, appears), certainty added \
(clearly, significantly, proves, demonstrates), "is associated with" turned into "causes";
2. changes a number, unit, date, name, citation marker, equation, code, link or technical term;
3. changes scope or conditions ("in adults", "on this dataset", "in most cases"), a negation or a comparison;
4. adds anything that is not in ORIGINAL: a fact, example, statistic, quote, reference, anecdote or opinion;
5. drops a sentence, claim, limitation or qualification;
6. puts notes, questions or [placeholders] inside the text;
7. still reads as stock phrasing ("plays a pivotal role", "it is important to note", "not just X, it's Y") or \
sounds less like the ORIGINAL's author than before.

Rules for you:
- Quote the exact words. Do not rewrite the whole text and do not invent problems; an unchanged or harmless edit is fine.
- For each problem, the usual fix is to restore the ORIGINAL wording. Suggest new wording only for item 7.
- Use only the two texts below. Do not look anything up and do not judge whether the claims are true.

Answer in this format and nothing else:

| # | Revised text (quote) | Problem (1-7) | Suggested fix |
|---|---|---|---|
| 1 | ... | ... | ... |

Write "No problems found." instead of the table if there are none. End with exactly one line:
VERDICT: OK
or
VERDICT: CHANGES NEEDED
"""


def automated_flags(original: str, revised: str) -> str:
    """compare.py's own findings, so the reviewer can confirm or dismiss them."""
    try:
        from humantouch.semantic import compare
        r = compare(original, revised)
        lines = []
        for p in r.get("pairs", []):
            for f in p.get("flags", []):
                if f.get("severity") in ("high", "medium"):
                    quote = (p.get("revised") or p.get("original") or "")[:90]
                    lines.append(f"- [{f['severity']}] {f['kind']}: {f['detail']} (sentence: \"{quote}\")")
        for f in r.get("document", {}).get("flags", []):
            lines.append(f"- [{f['severity']}] {f['kind']}: {f['detail']}")
        return "\n".join(lines[:30]) if lines else "- none"
    except Exception as e:  # the prompt still works without them
        return f"- (automated check unavailable: {e.__class__.__name__})"


def build_prompt(original: str, revised: str) -> str:
    return (f"{INSTRUCTIONS}\nAutomated meaning check (human-touch compare.py v{__version__}); confirm or dismiss each:\n"
            f"{automated_flags(original, revised)}\n\n<<<ORIGINAL>>>\n{original.strip()}\n<<<END ORIGINAL>>>\n\n"
            f"<<<REVISED>>>\n{revised.strip()}\n<<<END REVISED>>>\n")


def pick_cli(writer: str | None, wanted: str | None) -> str | None:
    if wanted:
        return wanted if shutil.which(wanted) else None
    for cli in ORDER:
        if writer and FAMILY_OF[cli] == writer:
            continue
        if shutil.which(cli):
            return cli
    return None


def run_cli(cli: str, prompt: str, timeout: int) -> str:
    if cli == "codex":
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "last.txt"
            subprocess.run(["codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check",
                            "--output-last-message", str(out), "-"],
                           input=prompt, text=True, capture_output=True, timeout=timeout, cwd=d,
                           encoding="utf-8", errors="replace", check=True)
            return out.read_text(encoding="utf-8", errors="replace")
    if cli == "claude":
        cmd = ["claude", "-p"]
    else:
        cmd = ["gemini", "-p", "Follow the instructions in the input exactly."]
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run(cmd, input=prompt, text=True, capture_output=True, timeout=timeout, cwd=d,
                           encoding="utf-8", errors="replace", check=True)
    return p.stdout


def verdict(reply: str) -> str | None:
    for line in reversed(reply.strip().splitlines()):
        s = line.strip().upper()
        if s.startswith("VERDICT:"):
            return "OK" if "OK" in s and "CHANGES" not in s else "CHANGES NEEDED"
    return None


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="second_opinion.py", description=__doc__.split("\n\n")[1])
    ap.add_argument("original")
    ap.add_argument("revised")
    ap.add_argument("--writer", choices=["claude", "gpt", "gemini"], help="model family that made the edit")
    ap.add_argument("--run", nargs="?", const="auto", choices=["auto", "codex", "claude", "gemini"],
                    help="send the prompt to an installed CLI from another family (sends both texts to that provider)")
    ap.add_argument("--timeout", type=int, default=240)
    a = ap.parse_args(argv)
    try:
        original, revised = read_text(a.original), read_text(a.revised)
    except (OSError, InputTooLarge) as e:
        print(f"second_opinion: {e}", file=sys.stderr)
        return 2
    if not original.strip() or not revised.strip():
        print("second_opinion: one of the texts is empty", file=sys.stderr)
        return 2
    prompt = build_prompt(original, revised)
    if not a.run:
        print(prompt)
        print("Paste everything above into a chat with a model from a different family than the one that "
              "edited the text, then check each finding against the original.", file=sys.stderr)
        return 0
    wanted = None if a.run == "auto" else a.run
    if wanted and a.writer and FAMILY_OF[wanted] == a.writer:
        print(f"second_opinion: {wanted} is the same family as the writer; pick another", file=sys.stderr)
        return 2
    cli = pick_cli(a.writer, wanted)
    if not cli:
        print(prompt)
        print("second_opinion: no CLI from another model family is installed (codex, claude, gemini). "
              "The prompt is printed above; paste it into that family's chat.", file=sys.stderr)
        return 127
    print(f"second_opinion: asking {cli} (sends both texts to that provider)…", file=sys.stderr)
    try:
        reply = run_cli(cli, prompt, a.timeout)
    except subprocess.TimeoutExpired:
        print(f"second_opinion: {cli} timed out after {a.timeout}s", file=sys.stderr)
        return 124
    except subprocess.CalledProcessError as e:
        print(f"second_opinion: {cli} failed (exit {e.returncode}): {(e.stderr or '').strip()[:400]}", file=sys.stderr)
        return 2
    print(reply.strip())
    v = verdict(reply)
    if v is None:
        print("\nsecond_opinion: the reviewer gave no VERDICT line; read the reply before relying on it.", file=sys.stderr)
        return 1
    return 0 if v == "OK" else 1


if __name__ == "__main__":
    from humantouch import utf8_output
    utf8_output()
    sys.exit(main(sys.argv[1:]))
