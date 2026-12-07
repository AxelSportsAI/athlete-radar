"""athlete-radar: athletes from Wikidata (CC0), and the ones the world is searching for right now."""
from .sports import SPORTS
from .trending import trending_athletes, trending_searches
from .wikidata import fact_sheets, top_athletes

__all__ = ["SPORTS", "fact_sheets", "top_athletes", "trending_athletes", "trending_searches"]
__version__ = "0.1.0"
