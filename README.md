# athlete-radar

**Which athletes is the world searching for right now? And who are they?**
Google's trending searches, country by country, matched to clean athlete fact sheets from Wikidata (CC0). No API key.

[![Tests](https://github.com/AxelSportsAI/athlete-radar/actions/workflows/tests.yml/badge.svg)](https://github.com/AxelSportsAI/athlete-radar/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

```text
$ athlete-radar trending --countries GB,US,FR,IN,BR,NG,ES,DE
Jahmyr Gibbs · american_football · United States · born 2002 · 175 cm · Detroit Lions   ← « jahmyr gibbs » (US)
Andy Murray Bartoli · tennis · United Kingdom · born 1987 · 191 cm   ← « andy murray net worth » (GB)
Cristian Pavón · football · Argentina · born 1996 · 167 cm · Grêmio FBPA   ← « cristian pavón » (BR)
Nick Woltemade · football · Germany · born 2002 · 198 cm · Juventus FC   ← « nick woltemade » (IN)
...
```
<sub>A real run on 6 December 2026. Names and facts are Wikidata's, as they are that day.</sub>

<p align="center">
  🎾⚽🏀 Built and used in production by <a href="https://axelai.net/athletes?src=github"><b>Axel Sports AI</b></a>, the AI-powered social network for sports:
  it runs every hour so an athlete's page exists before the search peak is over (~100,000 athlete pages).
  Free on <a href="https://apps.apple.com/app/id6738391148">iPhone</a> and <a href="https://play.google.com/store/apps/details?id=com.tennis.ai">Android</a>.
</p>

## Why it is harder than it looks

Matching « a trending search » to « an athlete » goes wrong in many funny ways. Every rule below fixed a real mistake:

| Trap | What athlete-radar does |
|---|---|
| « lazio vs atalanta » trends | It is a match, not a person: skipped. |
| « is christian watson playing this week » | Question words are removed before the lookup. |
| « bradley cooper » trends (the actor) | Only Wikidata's **best** match is kept. If that person is not an athlete, nothing is returned, never a namesake sprinter. |
| « andy murray » is also a boxer and a hockey player | Wikidata's search ranks the best-known person first; that one wins. |
| George VI and Sean Connery « played tennis » | A sport tag is not enough: the person's **profession** must be a sportsperson, and descriptions like *actor*, *king*, *politician* are dropped unless they also say *player*, *boxer*… (George Weah and Manny Pacquiao stay athletes). |
| Lewis Hamilton lists karting first | The **main** sport skips starter sports (karting) and prefers Wikidata's *preferred* rank. |
| Federer and Djokovic have no English label | Since 2024 many famous names only have a multilingual (`mul`) label: always used as fallback. |
| Heights in metres, centimetres, or nonsense | Units are converted, and anything outside 120–240 cm is ignored. |
| The public SPARQL service times out on football | Rankings go through [QLever](https://qlever.cs.uni-freiburg.de) (University of Freiburg, same Wikidata). |

**Privacy by design:** only adults (18+) and only sports facts. No family, address, social accounts or photos are read.

## Install

```bash
pip install git+https://github.com/AxelSportsAI/athlete-radar
```
Pure Python, no dependency.

## Use

```bash
athlete-radar trending                     # athletes trending on Google now (10 countries)
athlete-radar trending --countries US,GB   # in these countries
athlete-radar top tennis -n 20             # the 20 best-known adult tennis players
athlete-radar sports                       # the 61 sports it knows
athlete-radar top football -n 50 --json    # machine-readable
```

```python
from athlete_radar import trending_athletes, top_athletes, fact_sheets

for a in trending_athletes(["US", "GB"]):
    print(a["name"], a["sport"], a["search"], a["trending_in"])

qids = [q for q, sitelinks in top_athletes("basketball", 10)]
sheets = fact_sheets(qids)   # name, sport, born, country, teams (with years), positions, height, weight, awards, sources
```

Every fact sheet carries its sources (`wikidata` and `wikipedia` links), so you can show where each fact comes from.

## How notoriety is measured

`top_athletes` ranks people by **sitelinks**: the number of Wikipedia language editions with an article about them.
A simple, language-neutral signal: on 6 December 2026, Lionel Messi had 228 and Cristiano Ronaldo 215; a regional player has a handful. Each sport has a
minimum (see `athlete_radar/sports.py`) tuned on real pages.

## Good citizenship

- Wikidata and Google Trends are public. Be gentle: the code pauses between calls and sends a clear User-Agent.
- Wikidata's data is CC0. Wikipedia's text is not: this tool only links to it.

## Tests

```bash
pip install -e ".[test]" && pytest -q
```

## License

MIT © Tennis AI LLC (Axel Sports AI). Issues and pull requests welcome.
