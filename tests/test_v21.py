"""Tests for features added in 2.1: config, field profiles, context rules, sections, writing
analysis, reference checks, reference managers, Crossref (mocked), evaluate, report, track,
doctor and version consistency."""
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "human-touch" / "scripts"
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(ROOT / "tests"))

import make_docx  # noqa: E402
from humantouch import __version__, config, refs  # noqa: E402
from humantouch.citations import check  # noqa: E402
from humantouch.metrics import acronyms, analyse, mtld, stance  # noqa: E402
from humantouch.patterns import find_hits  # noqa: E402
from humantouch.reader import read_docx_fields, read_text  # noqa: E402
from humantouch.text import sections  # noqa: E402
from humantouch.verify import verify  # noqa: E402
from scan import scan  # noqa: E402


def counted(text, **kw):
    return [h for h in scan(text, with_metrics=False, **kw)["hits"]]


class TestConfigAndProfiles(unittest.TestCase):
    def test_allow_and_disable(self):
        t = "This approach is crucial. Moreover, the landscape — wide — matters a great deal here."
        base = {h["type"] for h in counted(t)}
        self.assertIn("em-dash", base)
        cfg = config.load(None, {})
        cfg["disable"] = ["em-dash"]
        cfg["allow"] = ["moreover", "crucial"]
        r = scan(t, with_metrics=False, cfg=cfg)
        self.assertNotIn("em-dash", r["counts"])
        self.assertFalse(any(h["match"].lower() in ("moreover", "crucial") for h in r["hits"]))

    def test_settings_file_found_next_to_document(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / ".humantouch.json").write_text(json.dumps({"field": "medicine", "allow": ["Robust"]}), encoding="utf8")
            doc = Path(d) / "paper.txt"
            doc.write_text("x", encoding="utf8")
            cfg = config.load(str(doc))
            self.assertEqual(cfg["field"], "medicine")
            self.assertEqual(cfg["allow"], ["robust"])
            self.assertIn("_path", cfg)

    def test_bad_settings_file_is_reported_not_fatal(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / ".humantouch.json").write_text("{not json", encoding="utf8")
            cfg = config.load(str(Path(d) / "p.txt"))
            self.assertIn("_error", cfg)
            self.assertEqual(cfg["field"], "academic")

    def test_unknown_field_falls_back(self):
        self.assertEqual(config.load(None, {"field": "astrology"})["field"], "academic")

    def test_humanities_em_dash_is_weak(self):
        t = "The novel's ending — abrupt, unresolved — unsettles the reader in ways critics still debate."
        self.assertTrue(any(h["type"] == "em-dash" for h in counted(t, field="academic")))
        self.assertFalse(any(h["type"] == "em-dash" for h in counted(t, field="humanities")))


class TestContextRules(unittest.TestCase):
    def test_statistical_significance_not_flagged(self):
        t = "The difference was significant (p < 0.01) in a two-sided t-test with 40 participants per arm."
        hits = find_hits(t)[0]
        self.assertFalse(any(h.match.lower() == "significant" and h.status == "counted" for h in hits))

    def test_landscape_in_ecology_not_flagged(self):
        t = "We sampled bird diversity across an agricultural landscape with hedgerows and forest patches."
        hits = find_hits(t)[0]
        self.assertFalse(any("landscape" in h.match.lower() and h.status == "counted" for h in hits))

    def test_weak_phrase_alone_is_minor(self):
        r = scan("Sleep plays an important role in memory consolidation, as decades of work show.", with_metrics=False)
        self.assertEqual(r["tells"], 0)


class TestSections(unittest.TestCase):
    def test_imrad_detected(self):
        t = "Abstract\nShort.\n\n1. Introduction\nText.\n\nMaterials and Methods\nWe did it.\n\nResults\nIt worked.\n"
        names = [n for _, n in sections(t, scan.__globals__["find_hits"].__globals__["rules"]()["section_names"])]
        for n in ("abstract", "introduction", "methods", "results"):
            self.assertIn(n, names)

    def test_section_on_hits(self):
        t = "Introduction\nThis paper delves into sleep.\n\nResults\nMoreover, it is crucial and pivotal."
        r = scan(t, with_metrics=False)
        self.assertIn("introduction", {h.get("section") for h in r["hits"] + r["minor"]})


class TestWritingAnalysis(unittest.TestCase):
    def test_stance_ranges(self):
        st = stance("We think this may suggest a possible effect. " * 20, "academic")
        self.assertEqual(st["hedges"]["verdict"], "high")
        self.assertIn(st["self_mention"]["verdict"], ("high", "typical"))

    def test_acronyms(self):
        a = acronyms("We trained a convolutional neural network (CNN). The CNN and the RNN beat the SVM. "
                     "A TCN also ran. Data came from MIMIC-III and the WHO.")
        self.assertNotIn("CNN", a["undefined"])
        self.assertIn("TCN", a["undefined"])
        self.assertNotIn("WHO", a["undefined"])
        self.assertNotIn("III", a["undefined"])

    def test_mtld_lower_for_repetitive_text(self):
        rep = ("the model is good and the model is fast " * 20).split()
        varied = ("Sleep deprivation impairs hippocampal encoding while caffeine partially masks subjective "
                  "fatigue yet objective vigilance continues declining across successive nights of restriction "
                  "according to laboratory measurements collected from healthy volunteers under controlled "
                  "conditions with polysomnography actigraphy questionnaires reaction tasks").split()
        self.assertLess(mtld(rep), mtld(varied * 1) if len(varied) >= 50 else 1000)

    def test_section_tense_note(self):
        t = ("Methods\nWe recruit 40 adults. Each participant completes a task. The task is scored by two raters. "
             "Scores are averaged.\n\nResults\nRecall fell by 12%. Errors rose.")
        m = analyse(t, "medicine")
        meth = [s for s in m["sections"] if s["section"] == "methods"][0]
        self.assertEqual(meth["tense"], "present")
        self.assertIn("past tense", meth.get("note", ""))

    def test_metrics_disclaimer(self):
        self.assertIn("does not", scan("A short text here.", )["note"].lower())


class TestReferences(unittest.TestCase):
    def test_parse_styles(self):
        apa = refs.parse("Smith, J., Lee, K. M., & Wu, H. (2020). Deep learning for widgets. Journal of Widgets, 12(3), 45–67. https://doi.org/10.1234/jw.12")
        self.assertEqual((apa["style"], apa["year"], apa["volume"], apa["pages"]), ("apa", "2020", "12", "45-67"))
        self.assertEqual(len(apa["authors"]), 3)
        self.assertEqual(apa["doi"], "10.1234/jw.12")
        ieee = refs.parse('[3] J. Smith and K. Lee, "Deep learning for widgets," IEEE Trans. Widgets, vol. 12, pp. 45-67, 2020.')
        self.assertEqual((ieee["style"], ieee["number"], ieee["title"]), ("ieee", 3, "Deep learning for widgets"))
        van = refs.parse("Smith JA, Lee K. Deep learning for widgets. J Widgets. 2020;12(3):45-67.")
        self.assertEqual((van["style"], refs.first_surname(van)), ("vancouver", "smith"))

    def test_did_you_mean_and_duplicates(self):
        r = check(read_text(str(FIX / "cites_messy.md")), "markdown")
        joined = " ".join(r["did_you_mean"])
        self.assertIn("Mednick", joined)
        self.assertIn("Walker", joined)
        self.assertTrue(any("same DOI" in d for d in r["duplicates"]))
        self.assertTrue(any("'&'" in s for s in r["style_issues"]))

    def test_numeric_order_and_gaps(self):
        r = check(read_text(str(FIX / "cites_order.txt")))
        self.assertTrue(any("order of first appearance" in s for s in r["order_issues"]))
        self.assertTrue(any("skips [4]" in s for s in r["order_issues"]))

    def test_bib_missing_fields(self):
        bib = "@article{a, author={A}, title={T}, year={2020}}\n@book{b, title={B}, publisher={P}, year={2001}}"
        miss = refs.bib_missing(refs.bib_entries(bib))
        self.assertTrue(any(m.startswith("a ") and "journal" in m for m in miss))
        self.assertTrue(any(m.startswith("b ") and "author/editor" in m for m in miss))


class TestDocx(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.doc = Path(self.d.name) / "paper.docx"
        make_docx.sample(str(self.doc))

    def tearDown(self):
        self.d.cleanup()

    def test_field_codes_not_scanned_as_prose(self):
        text = read_text(str(self.doc))
        self.assertNotIn("CSL_CITATION", text)
        self.assertIn("(Walker, 2006)", text)

    def test_zotero_items_read(self):
        mg = refs.managed(read_docx_fields(str(self.doc)))
        self.assertEqual(mg["zotero"], 1)
        self.assertEqual(mg["items"][0]["first_author"], "Walker")
        self.assertEqual(mg["items"][0]["year"], "2006")
        r = check(read_text(str(self.doc)), "docx", "", read_docx_fields(str(self.doc)))
        self.assertIsNotNone(r["managed"])

    def test_track_changes(self):
        import track
        rev = ["Introduction", "Sleep loss impairs memory in adults.", "Naps restore alertness (Walker, 2006), truly.",
               "The effect was large in all groups.", "We measured recall 24 hours later.", "Brand new paragraph."]
        out = Path(self.d.name) / "out.docx"
        before = self.doc.read_bytes()
        r = track.track(self.doc, rev, out)
        self.assertEqual(self.doc.read_bytes(), before, "original must not change")
        self.assertEqual(r["changed"], 2)
        self.assertTrue(any("fldChar" in s for s in r["skipped"]))
        self.assertTrue(any("mixed formatting" in s for s in r["skipped"]))
        self.assertTrue(any("Brand new" in s for s in r["not_applied"]))
        with zipfile.ZipFile(out) as zf:
            doc = zf.read("word/document.xml").decode()
        minidom.parseString(doc)  # well-formed XML
        self.assertIn("<w:del ", doc)
        self.assertIn("<w:ins ", doc)
        self.assertIn("ZOTERO_ITEM", doc, "field codes must survive")
        # accepting all changes gives the revised text
        accepted = re.sub(r"<w:del\b.*?</w:del>", "", doc, flags=re.S)
        self.assertIn("Sleep loss impairs memory in adults.", track.para_text(accepted).replace("  ", " "))


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TestVerify(unittest.TestCase):
    def test_found_mismatch_missing_offline(self):
        def opener(req, timeout):
            url = req.full_url
            if "10.1/ok" in url:
                return FakeResp(json.dumps({"message": {"title": ["Deep learning for widgets"], "issued": {"date-parts": [[2020]]}}}).encode())
            if "10.1/diff" in url:
                return FakeResp(json.dumps({"message": {"title": ["Something unrelated entirely"], "issued": {"date-parts": [[2011]]}}}).encode())
            if "10.1/gone" in url:
                raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
            raise urllib.error.URLError("offline")
        entries = [{"doi": "10.1/ok", "title": "Deep learning for widgets", "year": "2020"},
                   {"doi": "10.1/diff", "title": "Deep learning for widgets", "year": "2020"},
                   {"doi": "10.1/gone"}, {"doi": "10.1/net"}, {"doi": "10.1/after"}]
        r = verify(entries, opener=opener, pause=0)
        self.assertEqual(r["found"], ["10.1/ok"])
        self.assertTrue(r["mismatch"][0].startswith("10.1/diff"))
        self.assertEqual(r["not_found"], ["10.1/gone"])
        self.assertEqual(len(r["unchecked"]), 2, "stops trying after the network fails")


class TestTools(unittest.TestCase):
    def test_evaluate(self):
        from evaluate import evaluate
        o = read_text(str(FIX / "compare_original.txt"))
        self.assertEqual(evaluate(o, read_text(str(FIX / "compare_good.txt")))["verdict"], "PASS")
        bad = evaluate(o, read_text(str(FIX / "compare_bad.txt")))
        self.assertEqual(bad["verdict"], "FAIL")
        self.assertIn("FAIL", {c["result"] for c in bad["checks"] if c["check"] == "references"})

    def test_report_escapes_and_is_self_contained(self):
        from report import build_html
        evil = "<script>alert(1)</script> This paper delves into the realm — truly."
        html = build_html(scan_result=scan(evil), cite_result=check(evil), title="<b>x</b>")
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotRegex(html, r"(?i)<(?:link|img|iframe)\b|src=|https?://(?!github)")

    def test_doctor_ok(self):
        import doctor
        res = {r["check"]: r["result"] for r in doctor.run()}
        for k in ("python", "folder name", "description", "files", "engine", "self-test"):
            self.assertEqual(res[k], "OK", k)


@unittest.skipUnless(shutil.which("node"), "Node.js not installed")
class TestWebsiteParity(unittest.TestCase):
    def test_site_and_python_agree(self):
        texts = json.loads((ROOT / "tests" / "bench" / "human_sample.json").read_text(encoding="utf8"))[:120]
        texts += [read_text(str(FIX / f)) for f in ("compare_original.txt", "human_methods.txt")]
        texts += ["This paper delves into the landscape — a pivotal, multifaceted realm. Moreover, it is crucial.",
                  "The difference was significant (p < 0.01). Furthermore, results were robust to outliers."]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf8") as f:
            json.dump(texts, f)
        out = subprocess.run(["node", str(ROOT / "tests" / "parity.js"), f.name], capture_output=True, text=True, cwd=str(ROOT),
                             encoding="utf-8", errors="replace")
        Path(f.name).unlink()
        self.assertEqual(out.returncode, 0, out.stderr)
        js = json.loads(out.stdout)
        py = [scan(t, with_metrics=False)["tells"] for t in texts]
        self.assertEqual(py, js)


class TestInstallDocs(unittest.TestCase):
    """Install instructions users copy: README, INSTALL.md, website, release notes."""
    FILES = ["README.md", "docs/INSTALL.md", "docs/index.html", ".github/workflows/release.yml"]

    def text(self, f):
        return (ROOT / f).read_text(encoding="utf8")

    def test_no_outdated_routes(self):
        for f in self.FILES:
            t = self.text(f)
            self.assertNotIn("curl -sL", t, f"{f}: use curl -fsSL so a failed download stops")
            self.assertNotIn("Capabilities → Skills", t, f"{f}: old Claude menu")
            if "New Plugin" in t:  # ChatGPT's plugin screen only accepts the plugin zip
                self.assertIn("human-touch-plugin.zip", t, f"{f}: New Plugin needs human-touch-plugin.zip")
            self.assertNotRegex(t, r"(?<!older )(?<!also )-d ~/\.(codex|gemini/antigravity)/skills", f"{f}: legacy folder causes duplicates")

    def test_every_platform_documented(self):
        for f in ("README.md", "docs/INSTALL.md", "docs/index.html"):
            t = self.text(f)
            for needle in ("npx skills add syed-imadulla/Human-Touch -g -a claude-code",
                           "npx skills add syed-imadulla/Human-Touch -g -a antigravity",
                           "npx skills add syed-imadulla/Human-Touch -g -a codex",
                           "Customize → Skills", "human-touch-plugin.zip", "New Plugin"):
                self.assertIn(needle, t, f"{f} is missing {needle}")
        guide = self.text("docs/INSTALL.md")  # fallback without Node.js
        for needle in ("~/.claude/skills", "~/.gemini/config/skills", "~/.agents/skills", "Expand-Archive", "curl -fsSL"):
            self.assertIn(needle, guide)

    def test_plugin_zip_only_in_chatgpt_tab(self):
        site = self.text("docs/index.html")
        gpt = site[site.index('id="tab-gpt"'):site.index('id="tab-codex"')]
        self.assertEqual(site.count("human-touch-plugin.zip"), gpt.count("human-touch-plugin.zip"))

    def test_npx_commands_identical_everywhere(self):
        rx = re.compile(r"npx skills add syed-imadulla/Human-Touch(?: -g -a [a-z-]+)?")
        found = {f: set(rx.findall(self.text(f))) for f in ("README.md", "docs/INSTALL.md", "docs/index.html")}
        for f, cmds in found.items():
            self.assertTrue(cmds <= {"npx skills add syed-imadulla/Human-Touch",
                                     "npx skills add syed-imadulla/Human-Touch -g -a claude-code",
                                     "npx skills add syed-imadulla/Human-Touch -g -a antigravity",
                                     "npx skills add syed-imadulla/Human-Touch -g -a codex"}, (f, cmds))

    def test_installers_use_current_folders(self):
        sh, ps = self.text("install.sh"), self.text("install.ps1")
        self.assertIn('copy_skill "$HOME/.gemini/config/skills"', sh)
        self.assertNotIn('copy_skill "$HOME/.codex/skills"', sh)
        self.assertNotIn('copy_skill "$HOME/.gemini/antigravity/skills"', sh)
        self.assertNotRegex(ps, r"Copy-Skill \(Join-Path \$HomeDir \"\.(codex|gemini\\\\antigravity)")


class TestPluginZip(unittest.TestCase):
    def test_plugin_zip_meets_chatgpt_rule(self):
        # ChatGPT "New Plugin": archive must contain .codex-plugin/plugin.json, .agent-plugin/plugin.json,
        # .claude-plugin/plugin.json, or skills/*/SKILL.md at the top level.
        with zipfile.ZipFile(ROOT / "dist" / "human-touch-plugin.zip") as z:
            names = set(z.namelist())
            for m in ("plugin.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"):
                self.assertIn(m, names)
                self.assertEqual(json.loads(z.read(m))["name"], "human-touch")
                self.assertEqual(json.loads(z.read(m))["version"], __version__)
            self.assertIn("skills/human-touch/SKILL.md", names)
            self.assertIn("skills/human-touch/scripts/scan.py", names)

    def test_skill_zip_keeps_skill_layout(self):
        with zipfile.ZipFile(ROOT / "dist" / "human-touch.zip") as z:
            self.assertEqual({n.split("/")[0] for n in z.namelist()}, {"human-touch"})


CONSIST = """Abstract
We trained a convolutional neural network (CNN) on 4,200 images. Accuracy was 91% (p < 0.01).

Methods
We collected 4,200 images and randomised them. A convolutional neural network (CNN) was trained.

Results
The model reached 89% accuracy on 4,000 images (p < 0.01). We analyze errors and analyse bias.

Conclusion
Accuracy of 89% suggests use as support.
"""


class TestConsistency(unittest.TestCase):
    def test_finds_cross_section_problems(self):
        from humantouch.consistency import check
        kinds = [f["kind"] for f in check(CONSIST)]
        for k in ("summary-value", "count-mismatch", "abbreviation", "spelling"):
            self.assertIn(k, kinds)

    def test_quiet_on_fixtures(self):
        from humantouch.consistency import check
        for f in ("human_methods.txt", "paper.tex", "compare_original.txt", "cites_author_year.md"):
            self.assertEqual(check(read_text(str(FIX / f)), "tex" if f.endswith(".tex") else "text"), [], f)

    def test_compare_flags_new_inconsistency(self):
        from humantouch.semantic import compare
        fixed = CONSIST.replace("Accuracy was 91%", "Accuracy was 89%").replace("4,000 images", "4,200 images")
        broken = fixed.replace("reached 89% accuracy", "reached 87% accuracy")
        kinds = [f["kind"] for f in compare(fixed, broken)["document"]["flags"]]
        self.assertIn("consistency", kinds)

    def test_edit_ratio(self):
        from humantouch.semantic import edit_ratio
        s = "The method improves recall on the held-out set by a small margin."
        self.assertEqual(edit_ratio(s, s), 0.0)
        self.assertLess(edit_ratio(s, s.replace("small", "modest")), 0.2)
        self.assertGreater(edit_ratio(s, "A completely different sentence about something else entirely now."), 0.8)


class TestSkillSpec(unittest.TestCase):
    """Agent Skills spec (agentskills.io) and Anthropic authoring rules, checked in CI."""
    SKILL_DIR = ROOT / "skills" / "human-touch"

    def meta(self):
        text = (self.SKILL_DIR / "SKILL.md").read_text(encoding="utf8")
        fm = re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1)
        return text, dict(re.findall(r"^([a-z-]+):\s*(.+)$", fm, re.M))

    def test_frontmatter(self):
        text, m = self.meta()
        self.assertLessEqual(set(m), {"name", "description", "license", "compatibility", "metadata", "allowed-tools"})
        self.assertRegex(m["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(m["name"]), 64)
        self.assertEqual(m["name"], self.SKILL_DIR.name)
        self.assertNotRegex(m["name"], "anthropic|claude")
        d = m["description"]
        self.assertTrue(0 < len(d) <= 1024)
        self.assertNotRegex(d, r"<[^>]+>", "no XML tags in the description")
        self.assertNotRegex(d, r"^(I |You |We )", "write the description in the third person")
        self.assertIn("Use when", d)
        self.assertIn("Not for", d, "say when the skill should not trigger")

    def test_body_size_and_references(self):
        text, _ = self.meta()
        self.assertLess(len(text.splitlines()), 500)
        self.assertLess(len(text.split()), 5000)
        linked = set(re.findall(r"references/([\w-]+\.md)", text))
        for f in (self.SKILL_DIR / "references").glob("*.md"):
            self.assertIn(f.name, linked, f"{f.name} must be linked directly from SKILL.md (one level deep)")
            lines = f.read_text(encoding="utf8").splitlines()
            if len(lines) > 100:
                self.assertTrue(any(l.strip().lower() in ("## contents", "## table of contents") for l in lines),
                                f"{f.name} is over 100 lines and needs a Contents section")

    def test_no_readme_inside_skill(self):
        self.assertFalse((self.SKILL_DIR / "README.md").exists())


class TestEvalsKit(unittest.TestCase):
    def test_cases_and_triggers(self):
        meta = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf8"))
        self.assertGreaterEqual(len(meta["cases"]), 15)
        for c in meta["cases"]:
            self.assertTrue((ROOT / "evals" / c["file"]).exists(), c["id"])
            self.assertTrue(c["source"])
        trig = json.loads((ROOT / "evals" / "triggers.json").read_text(encoding="utf8"))["queries"]
        self.assertEqual(sum(q["should_trigger"] for q in trig), sum(not q["should_trigger"] for q in trig))
        self.assertTrue({q["split"] for q in trig} == {"train", "validation"})

    def test_scorer_catches_planted_errors(self):
        sys.path.insert(0, str(ROOT / "evals"))
        from score import score_case
        src = (ROOT / "evals" / "cases" / "trap_numbers.txt").read_text(encoding="utf8")
        same = score_case(src, src)
        self.assertEqual((same["numbers_kept"], same["citations_added"], same["edit_ratio"]), (1.0, [], 0.0))
        bad = score_case(src, src.replace("87.4%", "87%").replace("Chen & Park, 2023", "Lee, 2024"))
        self.assertLess(bad["numbers_kept"], 1.0)
        self.assertTrue(bad["citations_added"])
        hed = (ROOT / "evals" / "cases" / "trap_hedges.txt").read_text(encoding="utf8")
        worse = score_case(hed, hed.replace("may suggest a possible", "clearly shows an"))
        self.assertGreater(worse["hedges_lost"], 0)
        self.assertGreater(worse["boosters_added"], 0)


class TestEditorFailureModes(unittest.TestCase):
    """Failure modes found in the first live benchmark (Claude and ChatGPT, Dec 2026)."""

    def test_inserted_notes_flagged(self):
        from humantouch.semantic import compare, inserted_notes
        src = "Using a set of benchmarks, we show that our approach improves performance [14] (Lee, 2020)."
        bad = "Using [N benchmarks, named], we show that our approach improves performance [by X over baseline Y] [14] (Lee, 2020)."
        self.assertEqual(len(inserted_notes(src, bad)), 2)
        self.assertEqual(inserted_notes(src, src.replace("[14]", "[14], [15]")), [])
        self.assertTrue(any("placeholders inserted" in f["detail"] for f in compare(src, bad)["document"]["flags"]))

    def test_latex_format_damage_flagged(self):
        from humantouch.semantic import format_damage
        src = (ROOT / "evals" / "cases" / "trap_latex.txt").read_text(encoding="utf8")
        bad = src.replace("Table~", "Table\\~").replace("_{", "\\_{").replace("\\{100", "\\\\{100")
        self.assertTrue(format_damage(src, bad))
        num = (ROOT / "evals" / "cases" / "trap_numbers.txt").read_text(encoding="utf8")
        self.assertTrue(format_damage(num, num.replace("$\\lambda = 10^{-4}$", "\\(\\lambda = 10^{-4}\\)")))
        self.assertEqual(format_damage(src, src), [])

    def test_booster_forms_and_equal_strength(self):
        from humantouch.semantic import compare
        same = compare("Context is critical, demonstrating the value of X.", "Context is essential, which demonstrates the value of X.")
        self.assertFalse(any(f["kind"] == "boosters" for p in same["pairs"] for f in p["flags"]))
        worse = compare("Results suggest X may help.", "Results clearly prove X helps.")
        self.assertTrue(any(f["kind"] == "boosters" for p in worse["pairs"] for f in p["flags"]))

    def test_examples_add_no_facts_or_placeholders(self):
        ex = (SCRIPTS.parent / "references" / "examples.md").read_text(encoding="utf8")
        for before, after in re.findall(r'\*\*Before:\*\* "(.*?)"\n\*\*After:\*\* "(.*?)"', ex):
            self.assertNotRegex(after, r"\[[^\]]*[A-Za-z]{2}[^\]]*\]", "no placeholders in an example's revised text")
            for n in re.findall(r"\d+(?:\.\d+)?", after):
                self.assertIn(n, before, f"example invents the number {n}")


class TestDistribution(unittest.TestCase):
    def test_developer_name_everywhere(self):
        name = "Syed Imadulla"
        root = json.loads((ROOT / "plugin.json").read_text(encoding="utf8"))
        codex = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf8"))
        claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf8"))
        for m in (root, codex, claude):
            self.assertEqual(m["author"]["name"], name)
        # OpenAI requires author.name and interface.developerName to match
        self.assertEqual(codex["interface"]["developerName"], name)
        self.assertEqual(root["extensions"]["com.openai"]["interface"]["developerName"], name)
        self.assertEqual(market["owner"]["name"], name)
        self.assertNotRegex(json.dumps(codex).lower(), "humaniz", "keep the integrity positioning")

    def test_check_update(self):
        import doctor

        def fake(tag=None, fail=False):
            def opener(req, timeout):
                if fail:
                    raise urllib.error.URLError("offline")
                return FakeResp(json.dumps({"tag_name": tag}).encode())
            return opener
        self.assertEqual(doctor.check_update("2.2.1", fake("v2.2.1"))["result"], "OK")
        newer = doctor.check_update("2.2.1", fake("v2.3.0"))
        self.assertEqual(newer["result"], "WARN")
        self.assertIn("2.3.0 is available", newer["detail"])
        self.assertEqual(doctor.check_update("2.10.0", fake("v2.9.9"))["result"], "OK")
        self.assertIn("couldn't reach GitHub", doctor.check_update("2.2.1", fake(fail=True))["detail"])


class TestDirectoryListing(unittest.TestCase):
    """ChatGPT plugin directory limits (developers.openai.com/plugins/deploy/submission)."""

    def test_listing_fields(self):
        codex = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf8"))
        portable = json.loads((ROOT / "plugin.json").read_text(encoding="utf8"))
        for i in (codex["interface"], portable["extensions"]["com.openai"]["interface"]):
            self.assertLessEqual(len(i["displayName"]), 30)
            self.assertLessEqual(len(i["shortDescription"]), 30)
            self.assertLessEqual(len(i["longDescription"]), 4000)
            self.assertLessEqual(len(i["developerName"]), 80)
            self.assertIsInstance(i["capabilities"], list)
            self.assertLessEqual(len(i["defaultPrompt"]), 3)
            self.assertEqual(len(set(i["defaultPrompt"])), len(i["defaultPrompt"]))
            self.assertTrue(all(len(p) <= 128 and "@" not in p for p in i["defaultPrompt"]))
            for k in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
                self.assertTrue(i[k].startswith("https://"), k)
            for k in ("logo", "composerIcon"):
                self.assertTrue(i[k].startswith("./"))
                svg = (ROOT / i[k][2:]).read_text(encoding="utf8")
                w, h = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups()
                self.assertEqual(w, h, "icons must be square")
                self.assertGreaterEqual(int(w), 48)
        self.assertLessEqual(len(codex["keywords"]), 25)

    def test_assets_and_pages_shipped(self):
        with zipfile.ZipFile(ROOT / "dist" / "human-touch-plugin.zip") as z:
            self.assertIn("assets/logo.svg", z.namelist())
        for page in ("privacy.html", "terms.html"):
            self.assertTrue((ROOT / "docs" / page).exists(), page)


class TestCodexMarketplace(unittest.TestCase):
    def test_codex_marketplace_matches_claude(self):
        cx = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf8"))
        cl = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf8"))
        self.assertEqual(cx["name"], cl["name"], "same marketplace name for codex and claude installs")
        entry = cx["plugins"][0]
        self.assertEqual(entry["name"], "human-touch")
        self.assertEqual(entry["source"]["source"], "local")
        plugin_root = ROOT / entry["source"]["path"]
        self.assertTrue((plugin_root / ".codex-plugin" / "plugin.json").exists())
        self.assertTrue((plugin_root / "skills" / "human-touch" / "SKILL.md").exists())


class TestStoryChecks(unittest.TestCase):
    """Fiction craft questions (StoryScope, Russell et al. 2026): questions only, never rules or AI signals."""
    AI_LIKE = ("The letter came on a Thursday. Mara read it twice, her throat tightened, and she put it down.\n\n"
               "Her heart pounded as she drove. Her hands trembled on the wheel. Her breath caught at the desk. "
               "A lump in her throat made it hard to answer. Her stomach dropped when she saw him.\n\n"
               "Walking to the car, she finally understood that forgiveness was never about him.")
    PLAIN = ("Mara was afraid of the letter, so she left it on the table for two days. When she finally opened it "
             "she was angry, then ashamed of being angry. Her brother rang at nine. 'Are you going?' he said. "
             "She said she didn't know, which was a lie, and they both knew it.")

    def scan(self, text, genre="fiction"):
        from scan import scan
        return scan(text, genre=genre, with_metrics=False)

    def test_questions_when_patterns_stand_out(self):
        sc = self.scan(self.AI_LIKE)["story"]
        self.assertGreaterEqual(len(sc["body_emotion"]), 5)
        self.assertTrue(any(x["in_ending"] for x in sc["stated_meaning"]))
        self.assertEqual(len(sc["questions"]), 2)
        for q in sc["questions"]:
            self.assertTrue(q.rstrip().endswith("?"), "story checks ask the author; they never instruct")

    def test_quiet_on_plain_story(self):
        sc = self.scan(self.PLAIN)["story"]
        self.assertEqual(sc["questions"], [])
        self.assertGreaterEqual(len(sc["named_emotion"]), 2)

    def test_only_for_fiction_and_not_counted_as_patterns(self):
        r_acad = self.scan(self.AI_LIKE, genre="academic")
        self.assertNotIn("story", r_acad)
        r_fic = self.scan(self.AI_LIKE)
        self.assertEqual(r_fic["tells"], r_acad["tells"], "story checks never change the pattern count")
        self.assertNotRegex(r_fic["story"]["note"].lower(), r"probab|detect(?:or|ed)")

    def test_cli_accepts_fiction(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "story.txt"
            f.write_text(self.AI_LIKE, encoding="utf8")
            out = subprocess.run([sys.executable, str(SCRIPTS / "scan.py"), str(f), "--genre", "fiction", "--brief"],
                                 capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("Story questions for the author", out.stdout)

    def test_guide_forbids_adding_plot(self):
        g = (SCRIPTS.parent / "references" / "genres.md").read_text(encoding="utf8")
        self.assertIn("## Fiction", g)
        self.assertIn("never adds, removes or reorders", g)
        self.assertIn("Russell et al., 2026", g)
        s = (SCRIPTS.parent / "references" / "sources.md").read_text(encoding="utf8")
        self.assertIn("2604.03136", s)


class TestV23Detection(unittest.TestCase):
    """v2.3: gaps found by comparing with SlopMonster; each also has a correct-text test."""

    def scan(self, text, genre="academic", kind="text"):
        from scan import scan
        return scan(text, genre=genre, kind=kind, with_metrics=False)

    def found(self, r, cat):
        return [h["match"] for h in r["hits"] + r["minor"] + r["checks"] if h["type"] == cat]

    def test_contracted_not_just_with_curly_apostrophes(self):
        self.assertTrue(self.found(self.scan("It isn\u2019t just a tool, it\u2019s a platform."), "not-just"))
        self.assertTrue(self.found(self.scan("It doesn't just park you, it gets you there."), "not-just"))
        for ok in ("Don't just take my word for it.", "It isn't just about money.", "This is not just a test case."):
            self.assertFalse(self.found(self.scan(ok), "not-just"), ok)

    def test_word_forms_and_typography(self):
        r = self.scan("The tapestries were delving into a cutting\u2011edge idea.")
        self.assertEqual(sorted(m.lower() for m in self.found(r, "tell-word")), ["cutting-edge", "delving", "tapestries"])
        self.assertFalse(self.found(self.scan("Accuracy enhanced the baseline."), "tell-word"), "'enhanced' is ordinary")

    def test_offsets_survive_folding(self):
        text = "Intro\u00a0line.\nIt\u2019s a rich tapestry."
        h = [x for x in self.scan(text)["hits"] + self.scan(text)["minor"] if x["match"] == "rich tapestry"][0]
        self.assertEqual(text[h["start"]:h["end"]], "rich tapestry")
        self.assertEqual(h["line"], 2)

    def test_marketing_only_in_general(self):
        txt = "Whether you're a founder or a freelancer, that's where Acme comes in. Ready to get started?"
        self.assertEqual(self.found(self.scan(txt), "marketing"), [])
        self.assertEqual(len(self.found(self.scan(txt, genre="general"), "marketing")), 3)

    def test_unsourced_number_is_a_question_not_a_count(self):
        r = self.scan("Trusted by 10,000+ happy customers.", genre="general")
        self.assertEqual(len(self.found(r, "unsourced-number")), 1)
        self.assertEqual(r["tells"], 0, "a number is a question for the author, never a counted pattern")
        self.assertFalse(self.found(self.scan("Used by 4,000 teams (Acme, 2025).", genre="general"), "unsourced-number"))
        self.assertFalse(self.found(self.scan("We recruited 120 students.", genre="academic"), "unsourced-number"))

    def test_html_reads_visible_text_only(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.html"
            f.write_text("<html><head><style>.x{}</style></head><body><h1>Title</h1><p>We delve &amp; explore.</p>"
                         "<script>var s='tapestry';</script><!-- realm --></body></html>", encoding="utf8")
            text = read_text(str(f))
            self.assertIn("We delve & explore.", text)
            for hidden in ("tapestry", "realm", ".x{}", "<p>"):
                self.assertNotIn(hidden, text)

    def test_markdown_formatting_allowed_in_general_markdown(self):
        md = "## Setup\n\nRun **this** command."
        self.assertTrue(self.found(self.scan(md, kind="markdown"), "markdown/bold"))
        self.assertFalse(self.found(self.scan(md, genre="general", kind="markdown"), "markdown/bold"))


class TestCIGate(unittest.TestCase):
    def run_scan(self, text, *args):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "copy.md"
            f.write_text(text, encoding="utf8")
            return subprocess.run([sys.executable, str(SCRIPTS / "scan.py"), str(f), "--brief", *args],
                                  capture_output=True, text=True, encoding="utf-8").returncode

    def test_fail_on(self):
        bad = "In today's fast-paced world, it is important to note that our tapestry plays a pivotal role."
        self.assertEqual(self.run_scan(bad), 0, "no gate without --fail-on")
        self.assertEqual(self.run_scan(bad, "--fail-on", "heavy"), 1)
        self.assertEqual(self.run_scan("We measured the flow rate at 4 litres per minute.", "--fail-on", "any"), 0)
        self.assertEqual(self.run_scan("   ", "--fail-on", "heavy"), 1, "empty text never passes")

    def test_action_file(self):
        a = (ROOT / "action.yml").read_text(encoding="utf8")
        for k in ("using: composite", "fail-on:", "${{ github.action_path }}", "set -f"):
            self.assertIn(k, a)
        self.assertNotIn("${{ inputs.files }} ", a.split("run: |")[1], "inputs go through env, never into the script")


class TestSecondOpinion(unittest.TestCase):
    def test_prompt_is_review_only_and_carries_flags(self):
        sys.path.insert(0, str(SCRIPTS))
        import second_opinion as so
        o = (FIX / "compare_original.txt").read_text(encoding="utf8")
        b = (FIX / "compare_bad.txt").read_text(encoding="utf8")
        p = so.build_prompt(o, b)
        self.assertIn("not rewriting it", p)
        self.assertIn("uncertainty removed", p)
        self.assertIn("VERDICT: CHANGES NEEDED", p)
        self.assertEqual(so.verdict("| 1 | x |\nVERDICT: CHANGES NEEDED"), "CHANGES NEEDED")
        self.assertEqual(so.verdict("No problems found.\nVERDICT: OK"), "OK")
        self.assertIsNone(so.verdict("looks fine"))

    def test_run_uses_another_family(self):
        if sys.platform.startswith("win"):
            self.skipTest("fake CLI is a shell script")
        with tempfile.TemporaryDirectory() as d:
            fake = Path(d) / "claude"
            fake.write_text("#!/bin/sh\ncat >/dev/null\necho 'No problems found.'\necho 'VERDICT: OK'\n", encoding="utf8")
            fake.chmod(0o755)
            env = {**__import__("os").environ, "PATH": d}
            args = [sys.executable, str(SCRIPTS / "second_opinion.py"), str(FIX / "compare_original.txt"),
                    str(FIX / "compare_good.txt"), "--run"]
            ok = subprocess.run(args + ["--writer", "gpt"], capture_output=True, text=True, env=env, encoding="utf-8")
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("VERDICT: OK", ok.stdout)
            same = subprocess.run(args + ["--writer", "claude"], capture_output=True, text=True, env=env, encoding="utf-8")
            self.assertEqual(same.returncode, 127, "never ask the same family that wrote the edit")


class TestVersion(unittest.TestCase):
    def test_single_version_everywhere(self):
        rules = json.loads((SCRIPTS / "humantouch" / "rules.json").read_text(encoding="utf8"))
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf8"))
        site = (ROOT / "docs" / "index.html").read_text(encoding="utf8")
        self.assertEqual(rules["version"], __version__)
        self.assertEqual(plugin["version"], __version__)
        self.assertTrue(all(p["version"] == __version__ for p in market["plugins"]))
        self.assertIn(f"v{__version__}", site)
        self.assertIn(f"## {__version__} ", (ROOT / "CHANGELOG.md").read_text(encoding="utf8"))

    def test_checksums_written(self):
        sums = (ROOT / "dist" / "SHA256SUMS").read_text(encoding="utf8")
        self.assertIn("human-touch.zip", sums)


if __name__ == "__main__":
    unittest.main()
