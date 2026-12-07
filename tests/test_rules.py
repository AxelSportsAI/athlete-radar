"""Offline tests: the rules that decide who is an athlete, without calling Wikidata or Google."""
import datetime as dt

from athlete_radar import trending as tr
from athlete_radar import wikidata as wd


def claim(value, rank="normal", qualifiers=None):
    return {"rank": rank, "mainsnak": {"snaktype": "value", "datavalue": {"value": value}}, **({"qualifiers": qualifiers} if qualifiers else {})}


def item(q, rank="normal"):
    return claim({"id": q}, rank)


def test_slugify_strips_accents():
    assert wd.slugify("Juan Manuel Cerúndolo") == "juan-manuel-cerundolo"
    assert wd.slugify("Kylian Mbappé") == "kylian-mbappe"


def test_adult_cutoff_is_18_years():
    assert wd.adult_cutoff(dt.date(2026, 12, 6)) == "2008-12-06"


def test_matches_are_not_people():
    assert tr.is_match("lazio vs atalanta")
    assert tr.is_match("psg - marseille")
    assert not tr.is_match("caitlin clark")


def test_question_words_are_removed():
    assert tr.strip_noise("is christian watson playing this week") == "christian watson"


def test_whole_name_must_be_in_the_search():
    assert tr.name_in_search("Caitlin Clark", "caitlin clark stats")
    assert not tr.name_in_search("John Ratcliffe", "ratcliffe")
    assert tr.name_in_search("Andy Murray Bartoli", "andy murray net worth")  # a longer Wikidata label


def test_main_sport_skips_karting_and_prefers_preferred_rank():
    hamilton = {"claims": {"P641": [item("Q192420"), item("Q1968")]}}  # karting, Formula One
    assert wd.main_sport(hamilton) == "motorsport"
    simeone = {"claims": {"P641": [item("Q1582389"), item("Q2736", rank="preferred")]}}  # padel, football (preferred)
    assert wd.main_sport(simeone) == "football"


def test_height_units():
    metres = {"claims": {"P2048": [claim({"amount": "+1.88", "unit": "http://www.wikidata.org/entity/Q11573"})]}}
    cm = {"claims": {"P2048": [claim({"amount": "+206", "unit": "http://www.wikidata.org/entity/Q174728"})]}}
    absurd = {"claims": {"P2048": [claim({"amount": "+18.8", "unit": "http://www.wikidata.org/entity/Q11573"})]}}
    assert wd.height_cm(metres) == 188
    assert wd.height_cm(cm) == 206
    assert wd.height_cm(absurd) is None


def test_famous_for_something_else_is_not_an_athlete():
    assert not wd.is_athlete("Scottish actor (1930–2020)", 0)
    assert not wd.is_athlete("King of the United Kingdom from 1936 to 1952", 0)
    assert wd.is_athlete("Liberian politician and former footballer", 5)
    assert wd.is_athlete("Spanish tennis player", 0)


def test_deprecated_claims_are_ignored():
    e = {"claims": {"P54": [item("Q1"), {**item("Q2"), "rank": "deprecated"}]}}
    assert [wd.qid(c) for c in wd.claims(e, "P54")] == ["Q1"]


def test_label_falls_back_to_mul():
    assert wd.label({"labels": {"mul": {"value": "Roger Federer"}}}) == "Roger Federer"


def test_ranking_query_keeps_adults_and_sportspeople():
    q = wd.ranking_query(["Q847"], 10, 5, "2008-12-06")
    assert "wd:Q2066131" in q and '"2008-12-06T00:00:00Z"' in q and "LIMIT 10" in q
