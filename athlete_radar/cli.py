"""athlete-radar command line.

    athlete-radar trending                      # athletes trending on Google now (10 countries)
    athlete-radar trending --countries US,GB    # in these countries
    athlete-radar top tennis -n 20              # the 20 best-known adult tennis players
    athlete-radar sports                        # the sports it knows
Add --json for machine-readable output.
"""
from __future__ import annotations

import argparse
import json
import sys

from . import trending as tr
from . import wikidata as wd
from .sports import SPORTS


def line(a: dict) -> str:
    bits = [a["name"], a["sport"], ", ".join(a["country"]) or "?", f"born {a['born'][:4]}"]
    if a.get("height_cm"):
        bits.append(f"{a['height_cm']} cm")
    if a["teams"]:
        bits.append(a["teams"][0]["team"])
    s = " · ".join(bits)
    if a.get("search"):
        s += f"   ← « {a['search']} » ({', '.join(a['trending_in'])})"
    return s


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="athlete-radar", description="Athletes from Wikidata (CC0), and the ones trending on Google now.")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("trending", help="athletes trending on Google now")
    t.add_argument("--countries", default=",".join(tr.DEFAULT_COUNTRIES), help="comma-separated country codes")
    t.add_argument("--json", action="store_true")
    o = sub.add_parser("top", help="best-known adult athletes of a sport")
    o.add_argument("sport", choices=sorted(SPORTS))
    o.add_argument("-n", type=int, default=20)
    o.add_argument("--json", action="store_true")
    sub.add_parser("sports", help="list the sports")
    a = p.parse_args(argv)

    if a.cmd == "sports":
        for k, v in SPORTS.items():
            print(f"{k:20} {v['name']}")
        return 0
    if a.cmd == "trending":
        athletes = tr.trending_athletes([c.strip().upper() for c in a.countries.split(",") if c.strip()])
    else:
        athletes = wd.fact_sheets([q for q, _ in wd.top_athletes(a.sport, a.n)])
    if a.json:
        json.dump(athletes, sys.stdout, ensure_ascii=False, indent=1)
        print()
    else:
        for x in athletes:
            print(line(x))
        if not athletes:
            print("no athlete found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
