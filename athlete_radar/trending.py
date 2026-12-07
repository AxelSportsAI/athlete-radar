"""Which athletes is the world searching for right now? Google's public « Trending now » feed, country by country,
matched to Wikidata. At Axel Sports AI this runs every hour so an athlete's page exists before the search peak is over.

Rules that matter (all learned the hard way):
- A trending search like « lazio vs atalanta » is a match, not a person: skipped.
- « is christian watson playing this week » → the question words are removed before the Wikidata lookup.
- The athlete's whole name must be in the search: an Arabic search for one John Ratcliffe once found a cricketer of
  the same name.
- One athlete per search, and only Wikidata's best match: « bradley cooper » trends for the actor, so a namesake
  sprinter is never returned in his place.
"""
from __future__ import annotations

import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from . import wikidata as wd

DEFAULT_COUNTRIES = ["US", "GB", "IN", "FR", "NG", "BR", "ES", "DE", "IT", "AU"]
MATCH = re.compile(r"\b(vs\.?|v|versus|contre|x)\b|\s[-–]\s")
NOISE = re.compile(r"\b(is|are|was|will|did|does|playing|play|this|week|today|tonight|injury|injured|news|stats|age|height|"
                   r"wife|husband|girlfriend|net worth|contract|salary|trade|status|update|score|highlights|game|match)\b", re.I)


def is_match(search: str) -> bool:
    return bool(MATCH.search(search.lower()))


def strip_noise(search: str) -> str:
    return re.sub(r"\s+", " ", NOISE.sub(" ", search)).strip()


def name_in_search(name: str, search: str) -> bool:
    """The athlete's whole name is in the search, or the search (question words removed, 2+ words) is in the name."""
    n, s = set(wd.slugify(name).split("-")), set(wd.slugify(search).split("-"))
    bare = set(wd.slugify(strip_noise(search)).split("-")) - {""}
    return n <= s or (len(bare) >= 2 and bare <= n)


def trending_searches(countries: list[str] | None = None, pause: float = 0.5) -> dict[str, set[str]]:
    """{search (lowercase): {countries where it trends}}, matches left out."""
    seen: dict[str, set[str]] = {}
    for c in countries or DEFAULT_COUNTRIES:
        try:
            req = urllib.request.Request(f"https://trends.google.com/trending/rss?geo={c}", headers={"User-Agent": wd.UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                root = ET.fromstring(r.read())
        except Exception:
            continue
        for item in root.iter("item"):
            t = (item.findtext("title") or "").strip()
            if t and not is_match(t):
                seen.setdefault(t.lower(), set()).add(c)
        time.sleep(pause)
    return seen


def lookup(search: str) -> list[str]:
    """Wikidata items whose name matches the search: the full search first, then without the question words."""
    tries = [search]
    bare = strip_noise(search)
    if bare and bare != search and len(bare.split()) >= 2:
        tries.append(bare)
    for s in tries:
        d = wd.get_json(wd.WIKIDATA_API + "?" + urllib.parse.urlencode(
            {"action": "wbsearchentities", "search": s, "language": "en", "type": "item", "limit": 3, "format": "json"}))
        ids = [x["id"] for x in d.get("search", [])]
        if ids:
            return ids
    return []


def trending_athletes(countries: list[str] | None = None) -> list[dict]:
    """The athletes trending now: their fact sheet, plus the search and the countries where it trends."""
    searches = trending_searches(countries)
    candidates: dict[str, tuple[str, set[str], int]] = {}
    for s, where in searches.items():
        for rank, q in enumerate(lookup(s)):
            candidates.setdefault(q, (s, where, rank))
        time.sleep(0.2)
    if not candidates:
        return []
    # homonyms (« andy murray » is also a boxer): Wikidata's search ranks the best-known person first
    sheets = sorted(wd.fact_sheets(sorted(candidates)), key=lambda x: candidates[x["qid"]][2])
    taken, out = set(), []
    for sheet in sheets:
        search, where, rank = candidates[sheet["qid"]]
        # only the best match: if the person Google means is an actor (« bradley cooper »), never pick a namesake athlete
        if rank > 0 or search in taken or not name_in_search(sheet["name"], search):
            continue
        taken.add(search)
        out.append({**sheet, "search": search, "trending_in": sorted(where)})
    return out
