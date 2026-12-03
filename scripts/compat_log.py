#!/usr/bin/env python3
"""Keep a small CSV log of what happened when one avatar went into one app.

Usage:
  python3 scripts/compat_log.py add --avatar a.vrm --app VRChat --result partial \
      --note "shaders flat, expressions missing"
  python3 scripts/compat_log.py show
  python3 scripts/compat_log.py summary

Results: ok, partial, broken. The log file defaults to .compat_log.csv (not committed).
"""
import argparse
import csv
import datetime
import os
import sys
from collections import Counter, defaultdict

FIELDS = ["date", "avatar", "app", "result", "note"]
RESULTS = ("ok", "partial", "broken")
DEFAULT_LOG = ".compat_log.csv"


def add(path, avatar, app, result, note, today=None):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({"date": today or datetime.date.today().isoformat(),
                    "avatar": avatar, "app": app, "result": result, "note": note})


def rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summary(path):
    """Return {app: Counter(result)} so you can see which apps survive the trip."""
    out = defaultdict(Counter)
    for r in rows(path):
        out[r["app"]][r["result"]] += 1
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", default=DEFAULT_LOG)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--avatar", required=True)
    a.add_argument("--app", required=True)
    a.add_argument("--result", required=True, choices=RESULTS)
    a.add_argument("--note", default="")
    sub.add_parser("show")
    sub.add_parser("summary")
    args = ap.parse_args(argv)
    if args.cmd == "add":
        add(args.log, args.avatar, args.app, args.result, args.note)
        print("logged")
    elif args.cmd == "show":
        for r in rows(args.log):
            print(" | ".join(r[k] for k in FIELDS))
    else:
        for app, counts in sorted(summary(args.log).items()):
            parts = ", ".join("%s %d" % (k, counts[k]) for k in RESULTS if counts[k])
            print("%-20s %s" % (app, parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
