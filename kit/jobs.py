"""Role-level screening. Claude reads primary sources. This code checks supplied evidence."""
import difflib
import re
from datetime import date
from urllib.parse import parse_qsl, urlencode, urlunsplit

from .profile import (INBOX, LEDGER, check, choice, current, nonempty,
                      read, required, safe, url, write)

REGISTER = "https://ind.nl/en/public-register-recognised-sponsors/public-register-work"
JOB = {
    "company": "", "title": "", "url": "", "requisition": "", "checked": "",
    "live": False, "location": "", "area": "unknown", "mode": "unknown",
    "engagement": "employee", "jd": "", "location_quote": "", "language_ok": "unknown",
    "sponsorship": "unknown", "sponsor_quote": "", "nl_remote": "unknown", "remote_quote": "",
    "employer_evidence": "", "employer_reference": "", "entity": "", "register": "unknown",
    "register_checked": "", "kvk": "", "income": "unknown", "income_evidence": "",
    "income_source": "", "route": "unknown", "notes": "", "requirements": []
}
REQUIREMENT = {"quote": "", "coverage": "unknown", "claims": [], "why": ""}
STATES = ("selected", "drafted", "applied", "interview", "offer", "rejected",
          "withdrawn", "declined", "dismissed", "closed")
TERMINAL = ("rejected", "withdrawn", "declined", "dismissed", "closed")
LABELS = ("SPONSORSHIP OFFERED", "RECOGNISED ONLY", "CHECK FIRST", "EXCLUDED")
NEGATIVE = re.compile(
    r"\b(?:no (?:visa |immigration |work permit )?sponsorship|(?:cannot|can't|can not|"
    r"unable to|do not|don't|will not|won't|not able to) (?:currently )?(?:offer |provide |support )?"
    r"(?:any |a )?(?:work |visa |immigration |work permit )?sponsor(?:ship)?|"
    r"sponsorship (?:is )?not (?:available|provided|offered)|without (?:the need for )?"
    r"(?:visa |employer )?sponsorship|geen (?:visa|visum)?sponsoring)\b", re.I)
SPONSOR_WORDS = re.compile(
    r"\b(?:sponsor\w*|visa\w*|visum\w*|immigration|work permit|residence permit|"
    r"kennismigrant\w*|werkvergunning\w*|blue card)\b", re.I)
NL_WORDS = re.compile(r"\b(?:the netherlands|netherlands|nederland|nl|dutch)\b", re.I)


def day(value):
    dt = date.fromisoformat(value)
    check(dt <= date.today(), "Future verification date")
    return dt


def norm(text):
    return " ".join(text.lower().replace("’", "'").split())


def key(link):
    p = url(link)
    params = sorted((k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
                    if not k.lower().startswith("utm_") and k.lower() not in ("gh_src", "gclid", "fbclid"))
    return urlunsplit(("", p.netloc.lower().removeprefix("www."), p.path.rstrip("/"),
                       urlencode(params), p.fragment if "/" in p.fragment else ""))


def evidence(job, field):
    q = job.get(field, "")
    primary = job["jd"]
    extra = job.get("employer_evidence", "")
    check(nonempty(q) and (norm(q) in norm(primary) or norm(q) in norm(extra)), f"Unverified {field}")


def validate(job):
    required(job, "title", "company", "url", "checked", "location", "jd")
    check(url(job["url"]).scheme == "https", "Record the direct HTTPS vacancy page")
    day(job["checked"])
    check(type(job.get("live")) is bool, "Set live to true only for verified live roles")
    choice(job, "mode", ("onsite", "hybrid", "remote", "unknown"))
    choice(job, "area", ("amsterdam", "randstad", "outside", "unknown"))
    choice(job, "engagement", ("employee", "contractor", "unknown"))
    choice(job, "language_ok", ("yes", "no", "unknown"))
    choice(job, "sponsorship", ("offered", "no", "unknown"))
    choice(job, "nl_remote", ("yes", "no", "unknown"))
    choice(job, "register", ("listed", "missing", "unknown"))
    choice(job, "income", ("met", "below", "unknown"))
    choice(job, "route", ("hsm", "blue_card", "other", "unknown"))
    if job.get("employer_evidence"):
        required(job, "employer_reference")
    if job["area"] != "unknown" or job["mode"] != "unknown":
        evidence(job, "location_quote")
    if job["sponsorship"] != "unknown":
        evidence(job, "sponsor_quote")
    if job["nl_remote"] != "unknown":
        evidence(job, "remote_quote")
    if job["register"] != "unknown":
        required(job, "entity", "register_checked")
        day(job["register_checked"])
        if job["register"] == "listed":
            check(re.fullmatch(r"\d{8}", job.get("kvk", "")), "Record the exact eight-digit KVK number")
    if job["income"] != "unknown":
        required(job, "income_evidence", "income_source")
        check(url(job["income_source"]).hostname in ("ind.nl", "www.ind.nl"), "Use a current IND income source")
        check(job["route"] != "unknown", "Income checks require a known route")
    check(isinstance(job.get("requirements"), list), "Use a list of role requirements")


def assess(job, claims):
    seen, strengths, gaps, count = set(), [], [], 0
    for item in job["requirements"]:
        required(item, "quote", "why")
        q = norm(item["quote"])
        check(q in norm(job["jd"]) and q not in seen, "Missing or duplicate requirement quote")
        seen.add(q)
        choice(item, "coverage", ("direct", "partial", "gap", "unknown"))
        ids = item.get("claims", [])
        check(isinstance(ids, list) and all(c in claims for c in ids), "Unknown or unconfirmed evidence ID")
        supported = item["coverage"] in ("direct", "partial")
        check(bool(ids) == supported, "Direct and partial matches require approved evidence IDs only")
        if supported:
            count += 2 if item["coverage"] == "direct" else 1
            strengths.extend(ids)
        else:
            gaps.append(item["quote"])
    return {"fit": round(count * 50 / len(seen)) if seen else None,
            "strengths": list(dict.fromkeys(strengths)), "questions": gaps}


def screen(job, prefs):
    validate(job)
    reasons = []
    exclusions = []
    remote = job["mode"] == "remote"
    if not job["live"]:
        exclusions.append("Vacancy not verified live")
    if job["language_ok"] == "no":
        exclusions.append("Required language unavailable")
    if job["language_ok"] == "unknown":
        reasons.append("Confirm language requirements")
    if job["engagement"] == "unknown":
        reasons.append("Confirm employment arrangement")
    elif job["engagement"] not in prefs["engagements"]:
        exclusions.append("Outside accepted employment arrangements")
    if remote:
        if job["nl_remote"] == "no":
            exclusions.append("Remote work from NL excluded")
        elif job["nl_remote"] != "yes":
            reasons.append("NL hiring unconfirmed")
        elif not NL_WORDS.search(job["remote_quote"]):
            reasons.append("Obtain explicit Netherlands hiring evidence")
    elif job["mode"] == "unknown" or job["area"] == "unknown":
        reasons.append("Confirm workplace")
    elif job["area"] == "outside":
        exclusions.append("Outside Amsterdam and Randstad")
    elif job["area"] == "amsterdam" and not re.search(
            r"\b(?:amsterdam|amstelveen)\b", norm(job["location"])):
        reasons.append("Resolve Amsterdam location")
    if job["sponsorship"] == "no":
        exclusions.append("Employer rules out sponsorship")
    elif NEGATIVE.search(norm(job["jd"] + " " + job.get("employer_evidence", ""))):
        reasons.append("Resolve negative sponsorship wording before relying on offer")
    elif job["sponsorship"] == "offered" and not SPONSOR_WORDS.search(job["sponsor_quote"]):
        reasons.append("Confirm explicit sponsorship wording")
    if (date.today() - day(job["checked"])).days > 7:
        reasons.append("Refresh vacancy evidence")
    route = prefs["permit_route"]
    if job["route"] not in (route, "unknown") and route != "unknown":
        reasons.append("Different permit route")
    if job["income"] == "below" and job["route"] == route:
        exclusions.append("Below verified income requirement for chosen route")
    if job["register"] != "unknown" and (date.today() - day(job["register_checked"])).days > 31:
        reasons.append("Refresh IND check")
    if route == "hsm" and job["register"] != "listed":
        reasons.append("Recognised employing entity unverified for HSM")
    if job["route"] == "hsm" and route == "unknown" and job["register"] != "listed":
        reasons.append("Verify employer recognition for proposed HSM route")
    if job["engagement"] == "contractor":
        reasons.append("Verify independent permission for this arrangement")
    if exclusions:
        return LABELS[3], exclusions + reasons
    if reasons:
        label = LABELS[2]
    elif job["sponsorship"] == "offered":
        label = LABELS[0]
    elif job["register"] == "listed":
        label = LABELS[1]
    else:
        label = LABELS[2]
    if job["sponsorship"] != "offered":
        reasons.append("No role-specific sponsorship offer")
    if route == "unknown" or job["route"] == "unknown":
        reasons.append("Permit route unresolved")
    if job["income"] != "met" or job["route"] != route:
        reasons.append("Income eligibility unverified")
    return label, reasons


def check_id(value):
    check(re.fullmatch(r"J\d{4,}", value), "Expected a role ID such as J0001")
    return value


def form(name):
    check(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,64}", name), "Use a short lowercase file name")
    path = INBOX / (name + ".json")
    check(not safe(path).exists(), "File exists. Use a new name.")
    return str(write(path, JOB))


def find_duplicates(job, rows):
    matches, near = [], []
    for jid, row in rows.items():
        prev = row["job"]
        same = norm(job["company"]) == norm(prev["company"])
        same_id = same and nonempty(job.get("requisition")) and (
            norm(job["requisition"]) == norm(prev.get("requisition", "")))
        if same_id or key(job["url"]) in row["urls"]:
            matches.append(jid)
        elif same and norm(job["title"]) == norm(prev["title"]) and (
                not job.get("requisition") or not prev.get("requisition")) and (
                norm(job["location"]) == norm(prev["location"]) or
                difflib.SequenceMatcher(None, job["jd"], prev["jd"], autojunk=True).ratio() > 0.9):
            near.append(jid)
    return matches, near


def event(data, jid, state, note=""):
    data["events"].append({"id": jid, "date": date.today().isoformat(),
                           "state": state, "note": note})


def record(path, refresh=None, distinct=False):
    path = str(path)
    check(safe(path).parent == INBOX and path.endswith(".json"), "Use an inbox JSON file")
    job = read(path)
    _, prefs, claims, digest = current()
    label, reasons = screen(job, prefs)
    match = assess(job, claims)
    data = read(LEDGER)
    matches, near = find_duplicates(job, data["jobs"])
    check(len(matches) <= 1, "Conflicting identities. Review " + str(matches))
    if refresh:
        check_id(refresh)
        check(matches == [refresh] or (not matches and refresh in near),
              "Refresh requires the same vacancy. Compare employer, URL and requisition.")
        row = data["jobs"][refresh]
        previous = row["job"]
        check(norm(previous["company"]) == norm(job["company"]) and
              not (previous.get("requisition") and job.get("requisition") and
                   norm(previous["requisition"]) != norm(job["requisition"])),
              "URL now points at another employer or requisition")
        if not job.get("requisition"):
            job["requisition"] = previous.get("requisition", "")
        jid = refresh
        row["history"].append(previous)
        event(data, jid, "refreshed")
    else:
        check(not matches, f"Already tracked {matches}. Use --refresh ID for the same vacancy.")
        check(not near or distinct, f"Possible duplicate {near}. Verify before --distinct.")
        jid = f"J{len(data['jobs']) + 1:04d}"
        row = {"state": "found", "urls": [], "history": []}
        data["jobs"][jid] = row
        event(data, jid, "found")
    row.update(job=job, review=digest, urls=list(dict.fromkeys(row["urls"] + [key(job["url"])])))
    write(LEDGER, data)
    return {"id": jid, "screen": label, "verify": reasons, **match}


def result(row, prefs, claims, digest):
    label, reasons = screen(row["job"], prefs)
    match = {"fit": None, "strengths": [], "questions": []}
    if row["review"] == digest:
        match = assess(row["job"], claims)
    else:
        reasons.insert(0, "Profile changed. Reassess before use.")
        if label != LABELS[3]:
            label = LABELS[2]
    return {"screen": label, "verify": reasons, **match}


def shortlist(scope="all", show_all=False):
    _, prefs, claims, digest = current()
    items = []
    for jid, row in read(LEDGER)["jobs"].items():
        job = row["job"]
        remote = job["mode"] == "remote"
        if scope == "remote" and not remote:
            continue
        if scope == "sponsors" and job["sponsorship"] != "offered" and job["register"] != "listed":
            continue
        data = result(row, prefs, claims, digest)
        if not show_all and (row["state"] != "found" or data["screen"] == LABELS[3]):
            continue
        items.append({"id": jid, "state": row["state"], **{k: job[k] for k in (
            "company", "title", "url", "location", "mode", "area", "checked", "sponsorship", "register")},
            "lane": "remote" if remote else job["area"], **data})
    return sorted(items, key=lambda x: (LABELS.index(x["screen"]),
                  {"amsterdam": 0, "randstad": 1, "remote": 2}.get(x["lane"], 3),
                  -(x["fit"] if x["fit"] is not None else -1), x["id"]))


def lookup(data, jid):
    check_id(jid)
    check(jid in data["jobs"], "Role not found")
    return data["jobs"][jid]


def track(jid, state, note, confirmed=False):
    data = read(LEDGER)
    row = lookup(data, jid)
    check(state in STATES, "Unknown stage")
    check(confirmed, "Only log an explicit user selection or confirmed outcome with --confirmed")
    check(state != row["state"], "Stage already recorded")
    if state == "selected":
        _, prefs, claims, digest = current()
        check(row["state"] == "found", "Only new roles can be selected")
        info = result(row, prefs, claims, digest)
        check(info["screen"] != LABELS[3] and info["fit"] is not None,
              "Resolve exclusions and complete a current match before selection")
        check((date.today() - day(row["job"]["checked"])).days <= 7, "Recheck stale listing first")
    elif state == "drafted":
        check(row["state"] == "selected", "Select the exact role first")
    row["state"] = state
    event(data, jid, state, note)
    write(LEDGER, data)
    return f"{jid} recorded as {state}. No external action."
