"""The World Explorer's tree (data/reference/world_tree.csv): UN M49 on top, the Food Taxonomy's food regions under it."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from everflavor.taxonomy import load_taxonomy, load_world_tree, world_picker

ROOT = Path(__file__).resolve().parents[1]
PLACES = load_world_tree()
BY_ISO = {p.iso: p for p in PLACES}


def test_every_taxonomy_country_is_placed_once() -> None:
    tax = load_taxonomy()
    countries = {n.slug for n in tax.nodes.values() if n.level == "country"}
    slugs = [p.slug for p in PLACES if p.slug]
    assert len(slugs) == len(set(slugs)) and set(slugs) == countries
    assert len({p.iso for p in PLACES}) == len(PLACES)


def test_names_match_the_m49_seed() -> None:
    seed = (ROOT / "database" / "seeds" / "001_m49_regions.sql").read_text(encoding="utf-8")
    levels = {name: int(level) for name, level in re.findall(r"\('\w+', '\d{3}', '([^']+)', (\d)", seed)}
    for p in PLACES:
        assert levels[p.region] == 1 and levels[p.subregion] == 2
        assert p.intermediate == "" or levels[p.intermediate] == 3


def test_the_merge_keeps_both_views() -> None:
    turkey, greenland, ghana = BY_ISO["TR"], BY_ISO["GL"], BY_ISO["GH"]
    assert (turkey.region, turkey.subregion, turkey.food_region) == ("Asia", "Western Asia", "Anatolia")
    assert (ghana.subregion, ghana.intermediate) == ("Sub-Saharan Africa", "Western Africa")
    assert greenland.food_region == "" and greenland.slug == ""      # kept, with no dishes yet
    assert "M49" in BY_ISO["XK"].note and BY_ISO["FR"].note == ""


def test_the_picker_nests_food_regions_under_m49() -> None:
    tree = world_picker(PLACES)
    assert sorted(tree) == ["Africa", "Americas", "Asia", "Europe", "Oceania"]
    levant = tree["Asia"]["Western Asia"][""]["Levant"]
    assert {p.name for p in levant} >= {"Lebanon", "Syria"}
    assert "Greenland" in {p.name for p in tree["Americas"]["Northern America"][""][""]}
