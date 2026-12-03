"""Safe cooking temperatures (src/everflavor/doneness.py, review item 44 answer, 2026-12-03): poultry and ground
meat are always cooked through, a steak is cooked to the diner's liking with the FDA minimum beside it, red meat in
a soup or stew is cooked through, a raw dish gets the higher-risk note, and broths or sauces are not raw meat."""
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from everflavor.doneness import cautions, celsius, table


def kinds(name: str, ingredients: list[str]) -> list[str]:
    return [c.kind for c in cautions(name, ingredients)]


def test_values_come_from_the_fda_table() -> None:
    t = table()
    assert (t["poultry"]["min_f"], t["ground_meat"]["min_f"], t["whole_cut"]["min_f"]) == ("165", "160", "145")
    assert t["whole_cut"]["rest_minutes"] == "3" and urlparse(t["poultry"]["url"]).hostname == "www.fda.gov"
    assert (celsius(165), celsius(160), celsius(145)) == (74, 71, 63)


def test_poultry_and_ground_meat_are_cooked_through() -> None:
    chicken = cautions("Roast chicken", ["1 whole chicken, skin on"])[0]
    assert chicken.kind == "poultry" and "165 F (74 C)" in chicken.text and "salmonella" in chicken.text
    assert kinds("Cheeseburger", ["1 lb ground beef", "cheese"]) == ["ground_meat"]


def test_a_steak_is_cooked_to_taste_but_red_meat_in_a_soup_is_cooked_through() -> None:
    steak = cautions("Ribeye steak", ["2 ribeye steaks", "salt"])[0]
    assert "how you like it" in steak.text and "145 F (63 C)" in steak.text and "3-minute rest" in steak.text
    for name, ingredients in [("Beef stew", ["beef chuck", "carrots"]), ("Steak and kidney pie", ["beef steak"]),
                              ("Pork chops", ["pork chops"])]:
        (c,) = cautions(name, ingredients)
        assert "cook it through" in c.text, name


def test_raw_dishes_and_seafood() -> None:
    assert kinds("Ceviche", ["white fish", "lime"]) == ["raw"]
    assert "pregnant women" in cautions("Ceviche", ["white fish"])[0].text
    assert kinds("Grilled salmon", ["salmon fillets"]) == ["fish"]
    assert kinds("Pad thai", ["shrimp", "fish sauce"]) == ["shellfish"]


def test_no_caution_without_raw_meat() -> None:
    assert cautions("Vegetable soup", ["chicken broth", "carrots", "beef bouillon cube"]) == []
    assert cautions("Chickpea curry", ["chickpeas"]) == []
    assert cautions("Banana bread", ["eggs", "flour", "ground cinnamon"]) == []
    assert cautions(None, None) == []
