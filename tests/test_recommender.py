from pathlib import Path
from app.catalog import load_catalog
from app.recommender import Recommender

eng = Recommender(load_catalog(Path(__file__).parent.parent / "data" / "products.json"))

def titles(occ): return [r["title"].lower() for r in eng.recommend(occ)["results"]]

def test_diwali_returns_festive_items():
    assert any("diwali" in t or "dry fruit" in t for t in titles("Diwali"))

def test_valentine_returns_romantic_items():
    assert any(w in " ".join(titles("Valentine's Day")) for w in ("flower", "chocolate", "rose"))

def test_typo_is_understood():
    assert eng.recommend("birtday")["matched_occasion"] == "birthday"

def test_gibberish_gives_empty_state():
    assert eng.recommend("zzzxqv")["results"] == []

def test_results_have_required_fields():
    for r in eng.recommend("Birthday")["results"]:
        assert r["title"] and r["category"] and "description" in r and "image" in r
