"""Offline simulations. All people, employers, figures and vacancy examples are fictional."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from datetime import date, timedelta
from pathlib import Path
from shutil import copytree

from kit import jobs, outputs, profile as p

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today().isoformat()
OLD = (date.today() - timedelta(days=40)).isoformat()
PAY = "https://ind.nl/en/required-amounts-income-requirements"


def candidate():
    shared = dict(p.CLAIM, text="Optimised paid search ads for spring.",
                  source="case study page 2", status="approved", share=True,
                  group="Campaign specialist · Example Studio · 2022–2024")
    case = dict(shared, id="C02", kind="project", group="Spring <Launch> & Social",
                text="Compared two landing pages.", url="https://portfolio.example/spring")
    private = dict(shared, id="C03", share=False, text="Confidential results.")
    pending = dict(shared, id="C04", status="pending", text="Unverified budget.")
    return dict(p.CANDIDATE, name="Alex Example", contact="alex@example.org",
                claims=[shared, case, private, pending])


def preferences(**extra):
    settings = dict(p.PREFERENCES, titles=["Performance marketing"], languages=["English"])
    settings.update(extra)
    return settings


def role(**extra):
    job = dict(jobs.JOB, company="Example Studio", title="Performance Marketer",
               url="https://jobs.example/jobs?req=37", requisition="37", live=True,
               checked=TODAY, mode="hybrid", location="Amsterdam", area="amsterdam",
               language_ok="yes", location_quote="Amsterdam",
               jd="Hybrid in Amsterdam. We offer visa sponsorship. Manage paid search. Build landing pages.",
               sponsorship="offered", sponsor_quote="We offer visa sponsorship.",
               requirements=[dict(jobs.REQUIREMENT, quote="Manage paid search", claims=["C01"],
                                  why="Ran paid search", coverage="direct"),
                             dict(jobs.REQUIREMENT, quote="Build landing pages", claims=["C02"],
                                  why="Tested pages, did not build them", coverage="partial")])
    job.update(extra)
    return job


def listed(**extra):
    fields = dict(register="listed", entity="Example Studio B.V.", kvk="01234567",
                  register_checked=TODAY, sponsorship="unknown", sponsor_quote="",
                  jd="Hybrid in Amsterdam. Manage paid search. Build landing pages.")
    fields.update(extra)
    return role(**fields)


class Screening(unittest.TestCase):
    def group(self, j, expected, **settings):
        label, reasons = jobs.screen(j, preferences(**settings))
        self.assertEqual(label, jobs.LABELS[expected], reasons)
        return reasons

    def test_explicit_offer_has_route_caveat(self):
        self.assertIn("Permit route unresolved", self.group(role(), 0))

    def test_recognition_is_not_an_offer(self):
        self.group(listed(), 1)
        self.group(listed(sponsorship="no", sponsor_quote="No sponsorship",
                          jd="Amsterdam. No sponsorship."), 3)

    def test_negative_or_vague_text_not_promoted(self):
        self.group(role(jd="Amsterdam. We cannot offer visa sponsorship.",
                        sponsor_quote="offer visa sponsorship"), 2)
        self.group(role(jd="Amsterdam. Relocation assistance.", sponsor_quote="Relocation assistance"), 2)

    def test_remote_requires_nl_and_sponsorship(self):
        remote = role(mode="remote", location="Remote", location_quote="Remote", area="outside",
                      jd="Remote in the Netherlands. We offer visa sponsorship.")
        self.group(remote, 2)
        self.group(dict(remote, nl_remote="yes", remote_quote="Remote in the Netherlands"), 0)
        self.group(dict(remote, sponsor_quote="", sponsorship="unknown", nl_remote="yes",
                        remote_quote="Remote in the Netherlands", jd="Remote in the Netherlands."), 2)
        self.group(dict(remote, nl_remote="no", remote_quote="Remote within Spain",
                        jd="Remote within Spain. We offer visa sponsorship."), 3)
        self.group(dict(remote, nl_remote="yes", remote_quote="Remote in Europe",
                        jd="Remote in Europe. We offer visa sponsorship."), 2)

    def test_hsm_recognition_and_other_routes(self):
        self.group(role(), 2, permit_route="hsm")
        self.group(role(route="blue_card"), 0, permit_route="blue_card")
        self.group(listed(register_checked=OLD), 2)
        self.group(role(route="hsm", income="below", income_evidence="Synthetic pay test",
                        income_source=PAY), 3, permit_route="hsm")

    def test_missing_quotes_and_register_ids(self):
        for j in (role(sponsor_quote="fabricated"), listed(kvk=""), role(location_quote="Groningen"),
                  role(checked="2099-12-01"), role(url="javascript:void(0)"),
                  role(register="listed", register_checked=TODAY, kvk="12345678")):
            with self.assertRaises(ValueError):
                jobs.screen(j, preferences())

    def test_other_exclusions_and_unknowns(self):
        for j in (role(live=False), role(area="outside"), role(language_ok="no"),
                  role(engagement="contractor"), role(sponsorship="no")):
            self.group(j, 3)
        self.group(role(area="randstad", location="Utrecht", location_quote="Utrecht",
                        jd="Utrecht. We offer visa sponsorship."), 0)
        for j in (role(checked=OLD), role(language_ok="unknown"), role(mode="unknown")):
            self.group(j, 2)

    def test_coverage(self):
        claims = {"C01": {}, "C02": {}}
        self.assertEqual(jobs.assess(role(), claims)["fit"], 75)
        self.assertIsNone(jobs.assess(role(requirements=[]), claims)["fit"])
        with self.assertRaises(ValueError):
            jobs.assess(role(), {"C02": {}})
        job = role()
        job["requirements"].append(job["requirements"][0])
        with self.assertRaises(ValueError):
            jobs.assess(job, claims)


class Workflow(unittest.TestCase):
    def setUp(self):
        self.old = Path.cwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        p.init()
        p.write(p.PROFILE, candidate())
        p.write(p.SEARCH, preferences())
        p.approve(True)

    def tearDown(self):
        os.chdir(self.old)
        self.tmp.cleanup()

    def add(self, item=None, **kw):
        file = p.write(p.INBOX / "role.json", role() if item is None else item)
        return jobs.record(file, **kw)["id"]

    def test_init_preserves_and_intake_reads_docx(self):
        p.init()
        self.assertEqual(p.current()[0]["name"], "Alex Example")
        doc = Path("my-profile/experience/cv.docx")
        with zipfile.ZipFile(doc, "w") as archive:
            archive.writestr("word/document.xml",
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:p><w:r><w:t>Paid search</w:t></w:r></w:p></w:document>')
        Path("my-profile/projects/filtered.docx").write_bytes(b"bad")
        files = p.intake()
        self.assertEqual(len(files), 4)
        self.assertEqual(Path(files[0]["text_copy"]).read_text(), "Paid search")
        self.assertIn("Could not read", files[1]["action"])

    def test_profile_changes_invalidate_matches(self):
        jid = self.add()
        p.write(p.SEARCH, preferences(levels=["specialist"]))
        with self.assertRaises(ValueError):
            jobs.shortlist()
        with self.assertRaises(ValueError):
            p.approve(False)
        p.approve(True)
        self.assertIsNone(jobs.shortlist()[0]["fit"])
        self.assertEqual(self.add(refresh=jid), jid)
        self.assertEqual(jobs.shortlist()[0]["fit"], 75)

    def test_pending_and_confidential_claims(self):
        jid = self.add()
        jobs.track(jid, "selected", "", True)
        for claim in ("C03", "C04", "C99"):
            with self.assertRaises(ValueError):
                outputs.draft(jid, "cv", ["C01", claim])
        self.assertFalse(list(Path("applications").rglob("*")))

    def test_approval_and_scope(self):
        p.write(p.SEARCH, preferences(sponsorship_required=False))
        with self.assertRaises(ValueError):
            p.approve(True)
        p.write(p.SEARCH, preferences())
        p.write(p.PROFILE, dict(candidate(), claims=[]))
        with self.assertRaises(ValueError):
            p.approve(True)

    def test_duplicate_handling(self):
        jid = self.add()
        with self.assertRaises(ValueError):
            self.add(role(url=role()["url"] + "&utm_source=test", requisition=""))
        with self.assertRaises(ValueError):
            self.add(role(url="https://other.example/job"))
        with self.assertRaises(ValueError):
            self.add(role(url="https://other.example/job", requisition=""))
        self.add(role(url="https://jobs.example/jobs?req=38", requisition="38"))
        self.assertEqual(len(jobs.shortlist()), 2)
        jobs.track(jid, "applied", "Person reported applying", True)
        self.add(refresh=jid)
        self.assertEqual(p.read(p.LEDGER)["jobs"][jid]["state"], "applied")
        self.assertEqual(len(jobs.shortlist()), 1)
        with self.assertRaises(ValueError):
            self.add(role(requisition="99"), refresh=jid)

    def test_role_selection(self):
        jid = self.add()
        with self.assertRaises(ValueError):
            outputs.draft(jid, "cv", ["C01"])
        with self.assertRaises(ValueError):
            jobs.track(jid, "applied", "", False)
        excluded = self.add(role(live=False, url="https://jobs.example/closed", requisition="41"))
        with self.assertRaises(ValueError):
            jobs.track(excluded, "selected", "", True)
        self.assertEqual(len(jobs.shortlist()), 1)
        self.assertEqual(len(jobs.shortlist(show_all=True)), 2)

    def test_render_and_review(self):
        jid = self.add()
        jobs.track(jid, "selected", "", True)
        cv = outputs.draft(jid, "cv", ["C01", "C02"])
        first = Path(cv["draft"]).read_text()
        self.assertIn("Spring &lt;Launch&gt; &amp; Social", first)
        self.assertIn("https://portfolio.example/spring", first)
        self.assertNotIn("Confidential", first)
        self.assertNotIn("Unverified", first)
        self.assertNotEqual(cv["draft"], outputs.draft(jid, "cv", ["C01"])["draft"])
        self.assertEqual(p.read(p.LEDGER)["jobs"][jid]["state"], "drafted")
        with self.assertRaises(ValueError):
            outputs.draft(jid, "letter", ["C01"])
        inp = Path("applications") / jid / "letter-input.json"
        p.write(inp, {"paragraphs": [{"text": "I want to work in search.", "claims": []},
                                     {"text": "I optimised paid search ads.", "claims": ["C01"]}]})
        with self.assertRaises(ValueError):
            outputs.draft(jid, "letter", ["C02"])
        letter = outputs.draft(jid, "letter", ["C01"])
        self.assertIn("Alex Example", Path(letter["draft"]).read_text())
        self.assertFalse(letter["sent"])
        jobs.track(jid, "applied", "Candidate confirms cv-01", True)
        self.assertIn("Candidate confirms cv-01", Path(outputs.interview(jid)).read_text())
        report = Path(outputs.weekly()).read_text()
        self.assertIn("drafted · 1", report)
        self.assertIn("applied · 1", report)

    def test_safe_paths(self):
        for path in ("README.md", "../outside", "my-profile/../kit/jobs.py"):
            with self.assertRaises(ValueError):
                p.write(path, "no")
        with self.assertRaises(ValueError):
            jobs.form("../../bad")
        if os.name != "nt":
            Path("my-profile/link").symlink_to(self.old)
            with self.assertRaises(ValueError):
                p.write("my-profile/link/example", "no")

    def test_cli_from_outside_project(self):
        checkout = Path("clean checkout")
        copytree(ROOT / "kit", checkout / "kit")
        (checkout / "gig.py").write_bytes((ROOT / "gig.py").read_bytes())
        cli = [sys.executable, str(checkout / "gig.py")]
        subprocess.run(cli + ["init"], check=True, capture_output=True)
        self.assertTrue((checkout / p.PROFILE).exists())
        self.assertEqual(subprocess.run(cli + ["check"], capture_output=True).returncode, 2)
        schema = json.loads(subprocess.check_output(cli + ["schema"]))
        self.assertIn("requirement", schema)


class Distribution(unittest.TestCase):
    def test_skills_and_guides(self):
        skills = sorted((ROOT / ".claude/skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills), 11)
        guide = (ROOT / "START_HERE.md").read_text(encoding="utf-8")
        for file in skills:
            body = file.read_text(encoding="utf-8")
            self.assertIn("name: " + file.parent.name + "\n", body)
            self.assertIn("disable-model-invocation: true", body)
            self.assertIn("/" + file.parent.name, guide)
            self.assertIn("$ARGUMENTS", body)
        import re
        for file in [*skills, *ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]:
            for path in re.findall(r"\]\((?!https?://)([^)]+)\)", file.read_text(encoding="utf-8")):
                self.assertTrue((file.parent / path).is_file(), (file, path))


if __name__ == "__main__":
    unittest.main()
