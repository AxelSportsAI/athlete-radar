"""The sports athlete-radar knows: key → English name, Wikidata items of the sport (P641) and the minimum number of
Wikipedias an athlete needs to count as well known. Ice hockey and field hockey, the three rugby codes, etc. are listed
with all their Wikidata items."""
from __future__ import annotations

SPORTS: dict[str, dict] = {
    "tennis": {"name": "Tennis", "qids": ["Q847"], "min_sitelinks": 10},
    "football": {"name": "Football", "qids": ["Q2736"], "min_sitelinks": 30},
    "basketball": {"name": "Basketball", "qids": ["Q5372"], "min_sitelinks": 10},
    "golf": {"name": "Golf", "qids": ["Q5377"], "min_sitelinks": 5},
    "cricket": {"name": "Cricket", "qids": ["Q5375"], "min_sitelinks": 5},
    "swimming": {"name": "Swimming", "qids": ["Q31920"], "min_sitelinks": 8},
    "boxing": {"name": "Boxing", "qids": ["Q32112"], "min_sitelinks": 8},
    "athletics": {"name": "Athletics", "qids": ["Q542", "Q3312129"], "min_sitelinks": 10},
    "cycling": {"name": "Cycling", "qids": ["Q3609", "Q221635", "Q520611", "Q53121"], "min_sitelinks": 8},
    "padel": {"name": "Padel", "qids": ["Q1582389"], "min_sitelinks": 2},
    "badminton": {"name": "Badminton", "qids": ["Q7291"], "min_sitelinks": 5},
    "table_tennis": {"name": "Table tennis", "qids": ["Q3930"], "min_sitelinks": 5},
    "pickleball": {"name": "Pickleball", "qids": ["Q866224"], "min_sitelinks": 1},
    "volleyball": {"name": "Volleyball", "qids": ["Q1734", "Q4543"], "min_sitelinks": 5},
    "handball": {"name": "Handball", "qids": ["Q8418"], "min_sitelinks": 5},
    "rugby": {"name": "Rugby", "qids": ["Q5849", "Q10962", "Q270102"], "min_sitelinks": 5},
    "gymnastics": {"name": "Gymnastics", "qids": ["Q326827", "Q61465"], "min_sitelinks": 8},
    "skiing": {"name": "Skiing", "qids": ["Q186222", "Q179687"], "min_sitelinks": 8},
    "equestrian": {"name": "Equestrian", "qids": ["Q902378", "Q211773", "Q216033", "Q179226"], "min_sitelinks": 5},
    "judo": {"name": "Judo", "qids": ["Q11420"], "min_sitelinks": 5},
    "karate": {"name": "Karate", "qids": ["Q11419"], "min_sitelinks": 3},
    "taekwondo": {"name": "Taekwondo", "qids": ["Q36389"], "min_sitelinks": 4},
    "mma": {"name": "MMA", "qids": ["Q114466"], "min_sitelinks": 5},
    "kickboxing": {"name": "Kickboxing", "qids": ["Q178678"], "min_sitelinks": 4},
    "muay_thai": {"name": "Muay Thai", "qids": ["Q120931"], "min_sitelinks": 3},
    "wrestling": {"name": "Wrestling", "qids": ["Q838089"], "min_sitelinks": 5},
    "fencing": {"name": "Fencing", "qids": ["Q12100"], "min_sitelinks": 5},
    "baseball": {"name": "Baseball", "qids": ["Q5369"], "min_sitelinks": 8},
    "ice_hockey": {"name": "Ice hockey", "qids": ["Q41466"], "min_sitelinks": 8},
    "hockey": {"name": "Field hockey", "qids": ["Q1455"], "min_sitelinks": 4},
    "rowing": {"name": "Rowing", "qids": ["Q159354"], "min_sitelinks": 5},
    "climbing": {"name": "Climbing", "qids": ["Q1541373"], "min_sitelinks": 3},
    "surfing": {"name": "Surfing", "qids": ["Q159992"], "min_sitelinks": 3},
    "petanque": {"name": "Pétanque", "qids": ["Q189317"], "min_sitelinks": 1},
    "squash": {"name": "Squash", "qids": ["Q133201"], "min_sitelinks": 3},
    "triathlon": {"name": "Triathlon", "qids": ["Q10980"], "min_sitelinks": 4},
    "figure_skating": {"name": "Figure skating", "qids": ["Q38108"], "min_sitelinks": 8},
    "snowboarding": {"name": "Snowboarding", "qids": ["Q178131"], "min_sitelinks": 4},
    "skateboarding": {"name": "Skateboarding", "qids": ["Q842284"], "min_sitelinks": 3},
    "motorsport": {"name": "Motorsport", "qids": ["Q1968", "Q5367", "Q5386", "Q506749"], "min_sitelinks": 8},
    "darts": {"name": "Darts", "qids": ["Q131471"], "min_sitelinks": 3},
    "snooker": {"name": "Snooker", "qids": ["Q11015"], "min_sitelinks": 4},
    "bowling": {"name": "Bowling", "qids": ["Q172809"], "min_sitelinks": 2},
    "archery": {"name": "Archery", "qids": ["Q108429"], "min_sitelinks": 4},
    "shooting": {"name": "Shooting", "qids": ["Q206989"], "min_sitelinks": 4},
    "canoe_kayak": {"name": "Canoe & kayak", "qids": ["Q213934", "Q20856109", "Q2094083"], "min_sitelinks": 4},
    "sailing": {"name": "Sailing", "qids": ["Q14085739"], "min_sitelinks": 4},
    "windsurfing": {"name": "Windsurfing", "qids": ["Q191051"], "min_sitelinks": 2},
    "water_polo": {"name": "Water polo", "qids": ["Q7707"], "min_sitelinks": 4},
    "diving": {"name": "Diving", "qids": ["Q7735"], "min_sitelinks": 4},
    "kitesurfing": {"name": "Kitesurfing", "qids": ["Q219554"], "min_sitelinks": 1},
    "lacrosse": {"name": "Lacrosse", "qids": ["Q185851"], "min_sitelinks": 2},
    "netball": {"name": "Netball", "qids": ["Q231200"], "min_sitelinks": 2},
    "curling": {"name": "Curling", "qids": ["Q136851"], "min_sitelinks": 3},
    "american_football": {"name": "American football", "qids": ["Q41323"], "min_sitelinks": 8},
    "aussie_rules": {"name": "Australian football", "qids": ["Q50776"], "min_sitelinks": 3},
    "bjj": {"name": "Brazilian jiu-jitsu", "qids": ["Q189336"], "min_sitelinks": 2},
    "ultimate": {"name": "Ultimate", "qids": ["Q244700"], "min_sitelinks": 1},
    "kabaddi": {"name": "Kabaddi", "qids": ["Q148636"], "min_sitelinks": 2},
    "biathlon": {"name": "Biathlon", "qids": ["Q166788"], "min_sitelinks": 5},
    "weightlifting": {"name": "Weightlifting", "qids": ["Q83462"], "min_sitelinks": 4},
}

# where an athlete starts before their real sport: never their main sport (F1 drivers list karting first)
STARTER_SPORTS = {"Q192420"}

_BY_QID = {q: k for k, v in SPORTS.items() for q in v["qids"]}


def sport_of_qid(q: str) -> str | None:
    return _BY_QID.get(q)
