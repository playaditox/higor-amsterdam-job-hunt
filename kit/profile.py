"""Private workspace, intake, review and evidence controls."""
import hashlib
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

PROFILE = Path("evidence-bank/candidate.json")
SEARCH = Path("search-preferences/search.json")
APPROVAL = Path("evidence-bank/review.json")
LEDGER = Path("job-tracker/jobs.json")
INBOX = Path("job-tracker/inbox")
PRIVATE = ("my-profile", "evidence-bank", "search-preferences", "job-tracker",
           "applications", "interview-preparation")
DIRECTORIES = [Path(p) for p in PRIVATE] + [
    Path("my-profile") / p for p in ("experience", "portfolio", "projects", "writing")
] + [INBOX, Path("job-tracker/runs"), Path("evidence-bank/extracted")]
KINDS = ("summary", "experience", "project", "skill", "education", "language")
CLAIM = {"id": "C01", "kind": "experience", "group": "", "text": "",
         "source": "", "status": "pending", "share": False, "url": ""}
CANDIDATE = {"name": "", "contact": "", "portfolio_url": "", "claims": []}
PREFERENCES = {
    "titles": [], "languages": [], "levels": [], "sectors": [], "avoid": [],
    "engagements": ["employee"], "salary_note": "", "work_country": "NL",
    "sponsorship_required": True, "permit_route": "unknown", "notes": ""
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def required(obj, *fields):
    check(isinstance(obj, dict), "Expected a JSON object")
    for field in fields:
        check(nonempty(obj.get(field)), "Missing text for " + field)


def choice(obj, field, choices):
    check(obj.get(field) in choices, f"{field} must be one of {', '.join(choices)}")


def url(value):
    check(nonempty(value) and not re.search(r'[\s<>\\\x00-\x1f]', value), "Invalid web link")
    parsed = urlsplit(value)
    check(parsed.scheme in ("https", "http") and parsed.hostname and not parsed.username
          and not parsed.password, "Use a public http(s) URL without credentials")
    return parsed


def safe(path):
    path = Path(path)
    check(not path.is_absolute() and ".." not in path.parts and path.parts
          and path.parts[0] in PRIVATE, "Use a path inside the private workspace")
    for element in (path, *path.parents):
        check(not element.is_symlink(), "Refusing symbolic link " + str(element))
    return path


def read(path):
    return json.loads(safe(path).read_text(encoding="utf-8-sig"))


def write(path, value):
    path = safe(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = value if isinstance(value, str) else json.dumps(
        value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as out:
        out.write(data)
    os.replace(out.name, path)
    return path


def seed(path, value):
    if not safe(path).exists():
        write(path, value)


def init():
    for path in DIRECTORIES:
        safe(path).mkdir(exist_ok=True, parents=True)
    seed("my-profile/target-roles.md", "# Job titles I want\n\n"
         "Write one title per line. Put favourites first. Add any exclusions at the end.\n")
    seed("my-profile/website-links.md", "# My website and case studies\n\n"
         "Paste public links, one per line. Say which parts you made and what may be shared.\n")
    seed(PROFILE, CANDIDATE)
    seed(SEARCH, PREFERENCES)
    seed(LEDGER, {"jobs": {}, "events": []})
    return "Private folders ready. Add your materials to my-profile/. Existing data was preserved."


def extract_docx(path):
    with zipfile.ZipFile(path) as archive:
        check(archive.getinfo("word/document.xml").file_size < 12_000_000, "Large DOCX. Export to PDF.")
        content = archive.read("word/document.xml")
    check(b"<!DOCTYPE" not in content.upper(), "Unsupported XML. Export to PDF.")
    word = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    root = ElementTree.fromstring(content)
    return "\n".join("".join(t.text or "" for t in p.iter(word + "t"))
                     for p in root.iter(word + "p"))


def intake():
    init()
    items = []
    for path in sorted(Path("my-profile").rglob("*")):
        if path.is_symlink():
            items.append({"file": str(path), "action": "Skipped link. Provide the file directly."})
            continue
        if not path.is_file() or any(p.startswith(".") for p in path.parts):
            continue
        safe(path)
        suffix = path.suffix.lower()
        info = {"file": str(path), "bytes": path.stat().st_size}
        if suffix == ".docx":
            try:
                content = extract_docx(path)
                check(content.strip(), "No extractable text")
                output = Path("evidence-bank/extracted") / path.relative_to("my-profile")
                info["text_copy"] = str(write(str(output) + ".txt", content))
                info["action"] = "Read extracted text. Ask for PDF if visuals matter."
            except (KeyError, OSError, ValueError, RuntimeError, zipfile.BadZipFile, ElementTree.ParseError):
                info["action"] = "Could not read DOCX. Request a PDF or pasted text."
        elif suffix in (".pdf", ".jpg", ".jpeg", ".png", ".webp", ".txt", ".md", ".csv", ".json"):
            info["action"] = "Read in Claude Code. Confirm unclear visuals or numbers."
        else:
            info["action"] = "Request PDF, text, CSV or screenshots. Do not execute files."
        items.append(info)
    write("evidence-bank/inventory.json", items)
    return items


def review():
    profile, search = read(PROFILE), read(SEARCH)
    required(profile, "name")
    check(isinstance(profile.get("contact"), str), "Use contact text or leave it empty")
    if profile.get("portfolio_url"):
        url(profile["portfolio_url"])
    check(isinstance(profile.get("claims"), list), "Expected a list of claims")
    claims, ids = {}, set()
    for c in profile["claims"]:
        required(c, "id", "kind", "text", "source")
        check(re.fullmatch(r"C[0-9]+", c["id"]) and c["id"] not in ids, "Invalid or duplicate claim ID")
        ids.add(c["id"])
        choice(c, "kind", KINDS)
        choice(c, "status", ("approved", "pending", "rejected"))
        check(type(c.get("share")) is bool, "Use true or false for share")
        if c["kind"] in ("experience", "project", "education"):
            required(c, "group")
        if c.get("url"):
            url(c["url"])
        if c["status"] == "approved":
            claims[c["id"]] = c
    check(claims, "Confirm at least one sourced claim before matching")
    for field in ("titles", "languages", "levels", "sectors", "avoid", "engagements"):
        values = search.get(field)
        check(isinstance(values, list) and all(nonempty(v) for v in values), f"Invalid {field}")
    check(search["titles"] and search["languages"] and search["engagements"],
          "Confirm titles, working languages and employment arrangements first")
    check(set(search["engagements"]) <= {"employee", "contractor"}, "Unknown employment arrangement")
    check(search.get("work_country") == "NL" and search.get("sponsorship_required") is True,
          "This edition assumes working from the Netherlands with sponsorship required")
    choice(search, "permit_route", ("unknown", "hsm", "blue_card", "other"))
    digest = hashlib.sha256(json.dumps([profile, search], sort_keys=True).encode()).hexdigest()
    return profile, search, claims, digest


def approve(confirmed):
    check(confirmed, "Show the candidate the exact profile and preferences. Await explicit confirmation.")
    profile, search, claims, digest = review()
    write(APPROVAL, {"fingerprint": digest})
    return f"Saved reviewed profile with {len(claims)} confirmed claims and {len(search['titles'])} titles."


def current():
    profile, search, claims, digest = review()
    check(safe(APPROVAL).exists() and read(APPROVAL).get("fingerprint") == digest,
          "Profile or preferences need review. Confirm the new version before using it.")
    return profile, search, claims, digest
