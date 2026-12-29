#!/usr/bin/env python3
"""Run from the downloaded Gig folder. No third-party Python packages needed."""
import argparse
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from kit import jobs, outputs, profile


def main():
    os.chdir(Path(__file__).resolve().parent)
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    for name in ("init", "intake", "check", "weekly", "schema"):
        commands.add_parser(name)
    commands.add_parser("approve").add_argument("--confirmed", action="store_true")
    commands.add_parser("form").add_argument("slug")
    record = commands.add_parser("record")
    record.add_argument("path")
    record.add_argument("--refresh", metavar="ID")
    record.add_argument("--distinct", action="store_true")
    listing = commands.add_parser("list")
    listing.add_argument("--scope", choices=("all", "remote", "sponsors"), default="all")
    listing.add_argument("--all", action="store_true", help="Include tracked and excluded roles")
    track = commands.add_parser("track")
    track.add_argument("id")
    track.add_argument("state", choices=jobs.STATES)
    track.add_argument("--note", default="")
    track.add_argument("--confirmed", action="store_true")
    draft = commands.add_parser("draft")
    draft.add_argument("id")
    draft.add_argument("kind", choices=("cv", "letter"))
    draft.add_argument("ids", nargs="+")
    commands.add_parser("interview").add_argument("id")
    a = cli.parse_args()
    actions = {
        "init": profile.init, "intake": profile.intake, "weekly": outputs.weekly,
        "check": lambda: {"validated_claim_ids": list(profile.review()[2]),
                          "reviewed": profile.APPROVAL.exists() and
                          profile.read(profile.APPROVAL).get("fingerprint") == profile.review()[3]},
        "schema": lambda: {"candidate": profile.CANDIDATE, "claim": profile.CLAIM,
                           "search": profile.PREFERENCES, "job": jobs.JOB,
                           "requirement": jobs.REQUIREMENT},
        "approve": lambda: profile.approve(a.confirmed), "form": lambda: jobs.form(a.slug),
        "record": lambda: jobs.record(a.path, a.refresh, a.distinct),
        "list": lambda: jobs.shortlist(a.scope, a.all),
        "track": lambda: jobs.track(a.id, a.state, a.note, a.confirmed),
        "draft": lambda: outputs.draft(a.id, a.kind, a.ids),
        "interview": lambda: outputs.interview(a.id),
    }
    try:
        result = actions[a.action]()
        print(result if isinstance(result, str) else json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as err:
        print("Gig needs attention: " + str(err), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
