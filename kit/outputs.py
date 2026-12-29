"""Generate local, versioned materials. No network or messaging functions."""
from collections import Counter, OrderedDict
from datetime import date, timedelta
from html import escape
from pathlib import Path

from .jobs import LABELS, day, event, lookup, result
from .profile import LEDGER, check, current, nonempty, read, safe, write

STYLE = """
*{box-sizing:border-box}
body{margin:0 auto;padding:15mm;max-width:210mm;font:11pt/1.42 Arial,sans-serif;color:#182a36}
h1,h2,h3,p{margin:0}
h1{font-size:24pt;line-height:1.12;letter-spacing:-.7pt}
header{border-top:4px solid #00695d;padding-top:12px}
header p{margin:4pt 0}
a{color:#00695d;text-underline-offset:2px;overflow-wrap:anywhere}
h2{font-size:13pt;color:#00695d;border-bottom:1px solid #afc8c3;padding-bottom:3pt;margin:14pt 0 5pt}
h3{font-size:11.5pt;margin:8pt 0 3pt}
ul{padding-left:16pt;margin:3pt 0 6pt}
li{margin:0 0 3pt}
h1,h2,h3,header{break-after:avoid}
li,p{break-inside:avoid}
@page{size:A4;margin:15mm}
@media print{body{padding:0;max-width:none}a{color:inherit}}
"""


def link(value):
    text = escape(value)
    return f'<a href="{text}">{text}</a>'


def resume(profile, job, claims):
    check(nonempty(profile.get("contact")), "Confirm the contact line before rendering")
    check(any(c["kind"] in ("experience", "project") for c in claims),
          "Select an approved project or experience")
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">',
             '<title>' + escape(profile["name"]) + ' | CV</title>',
             '<style>' + STYLE + '</style></head><body><header>',
             '<h1>' + escape(profile["name"]) + '</h1>',
             '<p>Target role · ' + escape(job["title"]) + '</p>',
             '<p>' + escape(profile["contact"]) + '</p>']
    if profile.get("portfolio_url"):
        parts.append('<p>Portfolio · ' + link(profile["portfolio_url"]) + '</p>')
    parts.append('</header>')
    for kind, label in (("summary", "Profile"), ("skill", "Skills"), ("experience", "Experience"),
                        ("project", "Selected projects"), ("education", "Education"), ("language", "Languages")):
        groups = OrderedDict()
        for claim in claims:
            if claim["kind"] == kind:
                groups.setdefault(claim.get("group", ""), []).append(claim)
        if not groups:
            continue
        parts.append(f'<section><h2>{label}</h2>')
        for group, items in groups.items():
            if group:
                parts.append('<h3>' + escape(group) + '</h3>')
            tag = "p" if kind == "summary" else "li"
            if tag == "li":
                parts.append("<ul>")
            for c in items:
                item = escape(c["text"])
                if c.get("url"):
                    item += " · " + link(c["url"])
                parts.append(f'<{tag}>{item}</{tag}>')
            if tag == "li":
                parts.append("</ul>")
        parts.append('</section>')
    return '\n'.join(parts + ["</body></html>"]) + "\n"


def next_version(folder, stem, suffix):
    for number in range(1, 10000):
        path = safe(folder / f"{stem}-{number:02d}.{suffix}")
        if not path.exists() and not path.with_suffix(".sources.json").exists():
            return path
    raise ValueError("Too many revisions")


def draft(jid, kind, ids):
    profile, prefs, claims, digest = current()
    data = read(LEDGER)
    row = lookup(data, jid)
    job = row["job"]
    check(row["state"] in ("selected", "drafted"), "Only draft after explicit selection")
    info = result(row, prefs, claims, digest)
    check(info["screen"] != LABELS[3] and info["fit"] is not None, "Refresh and reassess this role")
    check((date.today() - day(job["checked"])).days <= 7, "Refresh the listing first")
    check(ids and len(set(ids)) == len(ids), "Choose unique claim IDs")
    check(all(c in claims and claims[c]["share"] for c in ids),
          "Use only approved, shareable evidence")
    check(set(ids) & set(info["strengths"]), "Include at least one matched claim")
    items = [claims[i] for i in ids]
    folder = Path("applications") / jid
    if kind == "cv":
        contents = resume(profile, job, items)
        target = next_version(folder, "cv", "html")
    else:
        source = folder / "letter-input.json"
        if not safe(source).exists():
            write(source, {"paragraphs": [{"text": "", "claims": []},
                                         {"text": "", "claims": ids}, {"text": "", "claims": []}]})
            raise ValueError(f"Prepare the three paragraphs in {source}, then repeat the command")
        paragraphs = read(source).get("paragraphs")
        check(isinstance(paragraphs, list) and 2 <= len(paragraphs) <= 5, "Use 2 to 5 short paragraphs")
        references = []
        for p in paragraphs:
            check(nonempty(p.get("text")) and isinstance(p.get("claims"), list), "Complete all paragraphs")
            references.extend(p["claims"])
        check(set(references) == set(ids), "Letter citations must cover exactly the selected claims")
        contents = "\n\n".join(["Dear hiring team,"] + [p["text"].strip() for p in paragraphs]
                               + ["Kind regards,\n" + profile["name"]]) + "\n"
        target = next_version(folder, "cover-letter", "txt")
    write(target, contents)
    provenance = {"role": jid, "job": job, "profile_review": digest, "evidence": items,
                  "screen": info["screen"], "verify": info["verify"], "date": date.today().isoformat()}
    if kind == "letter":
        provenance["paragraphs"] = paragraphs
    write(target.with_suffix(".sources.json"), provenance)
    row["state"] = "drafted"
    event(data, jid, "drafted", str(target))
    write(LEDGER, data)
    return {"draft": str(target), "private_audit": str(target.with_suffix(".sources.json")),
            "verify": info["verify"], "stage": "drafted", "sent": False}


def interview(jid):
    _, prefs, claims, digest = current()
    data = read(LEDGER)
    row = lookup(data, jid)
    job = row["job"]
    info = result(row, prefs, claims, digest)
    check(row["review"] == digest, "Refresh the role mapping for this profile first")
    lines = [f"# {job['title']} at {job['company']}", "", job["url"], "",
             "## What to verify", "", *["- " + item for item in info["verify"]],
             "", "## Evidence to rehearse", ""]
    for r in job["requirements"]:
        lines += ["### " + r["quote"], "", r["why"], ""]
        for c in r["claims"]:
            lines += [f"- {c} · " + (claims[c]["text"] if claims[c]["share"] else "Private. Ask for a public example.")]
        lines += ["", "What did you personally change, how did you measure it, and what would you change next?"
                  if r["claims"] else "What related work can you describe without claiming this experience?", ""]
    lines += ["## Questions for the employer", "",
              "- How will you measure success in the first three months?",
              "- Which entity would employ me in the Netherlands, and which work permits can it support?",
              "", "## Application history", ""]
    lines += [f"- {e['date']} · {e['state']} · {e['note']}" for e in data["events"] if e["id"] == jid]
    lines += ["", "Confirm which CV was actually sent before rehearsing. Drafts alone do not establish that.", ""]
    return str(write(next_version(Path("interview-preparation") / jid, "brief", "md"), "\n".join(lines)))


def weekly():
    data = read(LEDGER)
    today = date.today()
    start = today - timedelta(days=6)
    events = [e for e in data["events"] if day(e["date"]) >= start]
    totals = Counter(stage for _, stage in {(e["id"], e["state"]) for e in events})
    stages = Counter(r["state"] for r in data["jobs"].values())
    rows = [f"# Weekly review · {start} through {today}", "",
            "## Unique vacancies reaching each stage in the last seven days", ""]
    rows.extend(f"- {k} · {v}" for k, v in sorted(totals.items()))
    if not totals:
        rows.append("No recorded activity in this window.")
    rows.extend(["", "## Current pipeline across all dates", ""])
    rows.extend(f"- {k} · {v}" for k, v in sorted(stages.items()))
    rows.extend(["", "## Recorded events this week", ""])
    for e in events:
        job = data["jobs"][e["id"]]["job"]
        rows.append(f"- {e['date']} · {e['id']} · {job['company']} · {job['title']} · {e['state']} · {e['note']}")
    rows += ["", "Outcomes may relate to older applications. Counts are not conversion rates.", ""]
    return str(write(next_version(Path("job-tracker/runs"), f"week-{today}", "md"), "\n".join(rows)))
