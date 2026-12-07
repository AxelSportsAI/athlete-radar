"""Athletes from Wikidata (CC0): the best-known adults of a sport, and a clean fact sheet for each one.

Lessons from running this on ~100,000 athlete pages at Axel Sports AI:
- A sport tag is not enough: George VI and Sean Connery played tennis. Keep people whose *profession* is a sportsperson
  (any subclass of Q2066131), and drop descriptions like « actor », « king », « politician » unless they also say
  « player », « boxer »… (Weah, Pacquiao and Cantona stay athletes).
- The *main* sport is the first one Wikidata gives (preferred rank first), skipping karting (where F1 drivers start).
- Many famous names only have a « mul » label since 2024 (Federer, Djokovic): always fall back to it.
- The public Wikidata SPARQL service times out on big sports: QLever (University of Freiburg, same data) answers.
- Only adults (18+), and only sports facts: no family, address, social accounts or photos are read.
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request

from .sports import SPORTS, STARTER_SPORTS, sport_of_qid

UA = "athlete-radar/0.1 (+https://github.com/AxelSportsAI/athlete-radar)"
QLEVER = "https://qlever.cs.uni-freiburg.de/api/wikidata"
WIKIDATA_API = "https://www.wikidata.org/w/api.php"
SPORTSPERSON = "Q2066131"


def adult_cutoff(today: _dt.date | None = None) -> str:
    """Birth date (YYYY-MM-DD) on or before which a person is 18 or older."""
    today = today or _dt.date.today()
    return (today - _dt.timedelta(days=int(18 * 365.25))).isoformat()


def get_json(url: str, tries: int = 4, pause: float = 8.0) -> dict:
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/sparql-results+json, application/json"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(pause * (k + 1))
    return {}


def slugify(s: str) -> str:
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]


# ── ranking ───────────────────────────────────────────────────────
def ranking_query(qids: list[str], n: int, min_sitelinks: int, cutoff: str) -> str:
    values = " ".join("wd:" + q for q in qids)
    return f"""PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX wikibase: <http://wikiba.se/ontology#> PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT DISTINCT ?p ?sl WHERE {{
  ?p wdt:P641 ?s. VALUES ?s {{ {values} }}
  ?p wdt:P106 ?o. ?o wdt:P279* wd:{SPORTSPERSON}.
  ?p wdt:P31 wd:Q5; wikibase:sitelinks ?sl; wdt:P569 ?born.
  FILTER(?sl >= {min_sitelinks}) FILTER(?born <= "{cutoff}T00:00:00Z"^^xsd:dateTime)
}} ORDER BY DESC(?sl) LIMIT {n}"""


def top_athletes(sport: str, n: int = 50, min_sitelinks: int | None = None) -> list[tuple[str, int]]:
    """The n best-known adult athletes of a sport, as (QID, number of Wikipedias with an article).

    Light queries first (very famous athletes only), then wider: a heavy query can come back incomplete without error.
    """
    if sport not in SPORTS:
        raise KeyError(f"unknown sport {sport!r}; see athlete_radar.sports.SPORTS")
    qids, floor = SPORTS[sport]["qids"], SPORTS[sport]["min_sitelinks"] if min_sitelinks is None else min_sitelinks
    out: list[tuple[str, int]] = []
    for s in sorted({40, 20, 10, 5, 3, 1, floor}, reverse=True):
        if s < floor:
            break
        d = get_json(QLEVER + "?" + urllib.parse.urlencode({"query": ranking_query(qids, n, s, adult_cutoff())}))
        out = [(b["p"]["value"].rsplit("/", 1)[1], int(b["sl"]["value"])) for b in d.get("results", {}).get("bindings", [])]
        if len(out) >= n:
            break
    return out


# ── entities ──────────────────────────────────────────────────────
def entities(qids: list[str], props: str = "labels|descriptions|claims|sitelinks", languages: str = "en|mul") -> dict:
    out: dict = {}
    for i in range(0, len(qids), 50):
        d = get_json(WIKIDATA_API + "?" + urllib.parse.urlencode({
            "action": "wbgetentities", "ids": "|".join(qids[i:i + 50]), "props": props, "languages": languages,
            "sitefilter": "enwiki", "format": "json"}))
        if not d.get("entities"):
            raise RuntimeError(f"Wikidata batch {i // 50} came back empty: stopping rather than returning a partial list")
        out.update(d["entities"])
        time.sleep(0.3)
    return out


def claims(e: dict, p: str) -> list[dict]:
    return [c for c in e.get("claims", {}).get(p, []) if c.get("rank") != "deprecated" and c.get("mainsnak", {}).get("snaktype") == "value"]


def qid(c: dict) -> str | None:
    v = c["mainsnak"]["datavalue"]["value"]
    return v.get("id") if isinstance(v, dict) else None


def time_of(c: dict) -> str:
    return c["mainsnak"]["datavalue"]["value"]["time"][1:11]


def qualifier_year(c: dict, p: str) -> str | None:
    try:
        return c.get("qualifiers", {}).get(p, [])[0]["datavalue"]["value"]["time"][1:5]
    except (IndexError, KeyError, TypeError):
        return None


def label(e: dict, lang: str = "en") -> str | None:
    labels = e.get("labels", {})
    return (labels.get(lang) or labels.get("mul") or labels.get("en") or {}).get("value")


def main_sport(e: dict) -> str | None:
    """The athlete's main sport key: the first P641 (preferred rank first), skipping starter sports like karting."""
    cs = sorted(claims(e, "P641"), key=lambda c: c.get("rank") != "preferred")
    first = next((qid(c) for c in cs if qid(c) and qid(c) not in STARTER_SPORTS), None)
    return sport_of_qid(first) if first else None


def height_cm(e: dict) -> int | None:
    for c in claims(e, "P2048"):
        v = c["mainsnak"]["datavalue"]["value"]
        a, unit = float(v["amount"]), v.get("unit", "")
        h = round(a * 100) if unit.endswith("Q11573") else round(a) if unit.endswith("Q174728") else None  # metre, centimetre
        if h and 120 <= h <= 240:
            return h
    return None


def weight_kg(e: dict) -> int | None:
    for c in claims(e, "P2067"):
        v = c["mainsnak"]["datavalue"]["value"]
        if v.get("unit", "").endswith("Q11570") and 35 <= float(v["amount"]) <= 200:  # kilogram
            return round(float(v["amount"]))
    return None


FAMOUS_FOR_ELSE = re.compile(r"\b(sultan|king|queen|prince|princess|emperor|empress|monarch|president|prime minister|minister|"
                             r"politician|actor|actress|singer|rapper|songwriter|musician|comedian|writer|novelist|philosopher|"
                             r"businessperson|television|tycoon|journalist|director|producer|model)\b", re.I)
SPORTY = re.compile(r"(player|footballer|boxer|athlete|cricketer|runner|sprinter|swimmer|driver|racer|golfer|jockey|cyclist|"
                    r"wrestler|skier|gymnast|fencer|rower|skater|surfer|climber|fighter|judoka|karateka|coach|manager|olympi|"
                    r"champion|sailor|archer|shooter|diver|triathlete|biathlete|weightlifter|rider|bowler|snowboarder|"
                    r"skateboarder|paddler|canoeist|kayaker|darts|snooker|curler)", re.I)


def is_athlete(description: str | None, n_teams: int) -> bool:
    """False for someone famous for something else (an actor who once played), unless the description is sporty."""
    d = description or ""
    return not (FAMOUS_FOR_ELSE.search(d) and not SPORTY.search(d) and n_teams < 3)


def fact_sheets(qids: list[str], cutoff: str | None = None) -> list[dict]:
    """Clean, sourced fact sheets for these QIDs; non-athletes, minors and other sports are dropped."""
    cutoff = cutoff or adult_cutoff()
    ents = entities(list(qids))
    refs: set[str] = set()
    for e in ents.values():
        for p in ("P27", "P1532", "P54", "P413", "P166"):
            refs.update(filter(None, (qid(c) for c in claims(e, p))))
    names = entities(sorted(refs), "labels") if refs else {}
    name_of = lambda q: label(names.get(q, {})) if q else None
    out = []
    for q in qids:
        e = ents.get(q)
        if not e or "missing" in e or not any(qid(c) == "Q5" for c in claims(e, "P31")):
            continue
        born = next((time_of(c) for c in claims(e, "P569")), None)
        name, sport = label(e), main_sport(e)
        if not name or not born or born > cutoff or not sport:
            continue
        teams = []
        for c in claims(e, "P54"):
            t = name_of(qid(c))
            if t:
                teams.append({"team": t, "from": qualifier_year(c, "P580"), "to": qualifier_year(c, "P582")})
        teams.sort(key=lambda x: (x["to"] is not None, -(int(x["from"]) if x["from"] else 0)))
        description = (e.get("descriptions", {}).get("en") or {}).get("value")
        if not is_athlete(description, len(teams)):
            continue
        countries = [qid(c) for c in claims(e, "P1532")] or [qid(c) for c in claims(e, "P27")]
        wiki = (e.get("sitelinks", {}).get("enwiki") or {}).get("title")
        out.append({
            "qid": q, "name": name, "slug": slugify(name), "sport": sport, "description": description,
            "born": born, "died": next((time_of(c) for c in claims(e, "P570")), None),
            "country": [n for n in (name_of(c) for c in countries[:2]) if n],
            "teams": teams[:10],
            "positions": [n for n in (name_of(qid(c)) for c in claims(e, "P413")) if n][:3],
            "height_cm": height_cm(e), "weight_kg": weight_kg(e),
            "awards": [n for n in (name_of(qid(c)) for c in claims(e, "P166")) if n][:8],
            "sources": {"wikidata": f"https://www.wikidata.org/wiki/{q}",
                        "wikipedia": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(wiki.replace(' ', '_'))}" if wiki else None},
        })
    return out
