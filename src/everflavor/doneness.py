"""Safe cooking temperatures: which meat, fish or shellfish a recipe holds, and the FDA's safe minimum for it.

Team decision (med27-coder, 2026-12-03, review item 44): the dish page shows how hot the inside must get, from the
FDA's Safe Food Handling table (data/reference/safe_temperatures.csv, a US government work, credited):

- Poultry is always cooked through: 165 F (74 C), so salmonella and other bacteria are killed.
- Ground meat (a burger, meatballs) is always cooked through: 160 F (71 C).
- A whole cut where the meat is the dish (a steak, chops, a roast of beef, lamb, veal or game): cooked to the
  diner's liking, with the FDA's minimum (145 F, 63 C, then a 3-minute rest) shown beside it.
- Red meat in anything else (a soup, a stew, a pie, a curry): cooked through, at least 145 F and a 3-minute rest.
- Fish 145 F, or flesh opaque; shellfish by the FDA's signs. A raw dish (sushi, ceviche, tartare) gets the FDA's
  note on who is at higher risk instead of a temperature.

Like the flags, these only ever add cautions: nothing is hidden, filtered or ranked by them. Words are matched in
the ingredient lines and the dish name; broths, sauces, fats and cured or canned products are not raw meat.
"""
from __future__ import annotations

import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import cache
from pathlib import Path

TABLE = Path(__file__).resolve().parents[2] / "data" / "reference" / "safe_temperatures.csv"
FDA_URL = "https://www.fda.gov/food/buy-store-serve-safe-food/safe-food-handling"
THERMOMETER = ("Color and texture are unreliable signs of safety: a food thermometer in the thickest part is the "
               "only sure way (FDA).")
HIGHER_RISK = ("Some people are at a higher risk of foodborne illness: pregnant women, young children, older adults "
               "and people with weakened immune systems (FDA).")


def _words(*words: str) -> re.Pattern[str]:
    return re.compile(r"\b(?:" + "|".join(words) + r")\b", re.IGNORECASE)


POULTRY = _words("chicken", "turkey", "duck", "goose", "hens?", "quail", "pheasant", "poultry", "capon",
                 "guinea fowl", "drumsticks?", "wings?")
RED = _words("beef", "steaks?", "pork", "lamb", "veal", "mutton", "goat", "venison", "bison", "brisket",
             "sirloin", "tenderloin", "chuck", "oxtail", "short ribs?", "spare ?ribs?", "pork chops?")
PREFERENCE_MEAT = _words("beef", "steaks?", "lamb", "veal", "mutton", "venison", "bison", "sirloin", "tenderloin")
GROUND = _words("ground", "minced?", "hamburger", "burgers?", "meatballs?", "meat ?loaf", "patty", "patties", "kofta",
                "keema", "qeema")
FISH = _words("fish", "salmon", "tuna", "cod", "tilapia", "trout", "halibut", "haddock", "mackerel", "sardines?",
              "snapper", "catfish", "sea ?bass", "swordfish", "mahi[- ]mahi", "pollock", "sole", "flounder", "carp")
SHELLFISH = _words("shrimps?", "prawns?", "lobsters?", "crabs?", "crabmeat", "clams?", "oysters?", "mussels?",
                   "scallops?", "crayfish", "langoustines?")
NOT_RAW_MEAT = _words("broth", "stock", "bouillon", "base", "fat", "lard", "suet", "drippings", "gelatine?",
                      "sauce", "paste", "powder", "seasoning", "flavou?r(?:ing|ed)?", "canned", "tinned", "smoked",
                      "cured", "dried", "imitation", "sticks?", "jerky", "bacon", "ham", "salami", "pepperoni",
                      "prosciutto", "chorizo", "sausages?", "hot dogs?", "eggs?", "pepper",
                      "chickpeas?")
STEAK_DISH = _words("steaks?", "chops?", "tenderloin", "sirloin", "rib ?eye", "t-bone", "porterhouse",
                    "filet mignon", "prime rib", "rack of lamb", "chateaubriand", "picanha", "churrasco", "tagliata",
                    "roast beef", "roast lamb", "leg of lamb", "steak frites")
MIXED_DISH = _words("soup", "stew", "pie", "curry", "casserole", "burgers?", "sandwich", "hash", "chil[ie]",
                    "pasta", "salad", "fajitas?", "tacos?", "stir[- ]?fry", "rice", "noodles?", "sauce", "pudding",
                    "kidney", "goulash", "ragu", "braised?")
RAW_DISH = _words("sushi", "sashimi", "ceviche", "cebiche", "tartare", "carpaccio", "crudo", "poke", "kitfo",
                  "yukhoe", "kibbeh nayyeh", "gravlax", "oysters on the half shell")


@dataclass(frozen=True)
class Caution:
    kind: str            # poultry, ground_meat, whole_cut, fish, shellfish, raw
    text: str
    min_f: int | None
    source: str
    url: str


@cache
def table() -> dict[str, dict[str, str]]:
    with TABLE.open(encoding="utf-8") as f:
        return {row["kind"]: row for row in csv.DictReader(f)}


def celsius(f: int) -> int:
    return round((f - 32) * 5 / 9)


def _meat_lines(ingredients: Iterable[object]) -> list[str]:
    """Ingredient lines that name raw meat, fish or shellfish (not a broth, sauce, fat or cured product)."""
    return [str(i) for i in ingredients if str(i).strip() and not NOT_RAW_MEAT.search(str(i))]


def _temp(kind: str) -> tuple[int, int]:
    row = table()[kind]
    return int(row["min_f"]), int(row["rest_minutes"] or 0)


def cautions(name: object, ingredients: Iterable[object] | None) -> list[Caution]:
    """The safe-temperature cautions for one recipe, most important first; [] when it holds no raw meat, fish or
    shellfish. Every value comes from data/reference/safe_temperatures.csv."""
    title = str(name or "")
    lines = _meat_lines(ingredients or [])
    text = " | ".join(lines)
    out: list[Caution] = []

    def add(kind: str, words: str) -> None:
        row = table()[kind if kind != "raw" else "fish"]
        f = int(row["min_f"]) if kind not in ("raw", "shellfish") and row["min_f"] else None
        out.append(Caution(kind, words, f, row["source"], row["url"]))

    has_poultry = bool(POULTRY.search(text))
    has_red = bool(RED.search(text)) or bool(STEAK_DISH.search(title) and not POULTRY.search(title))
    ground = [line for line in lines if GROUND.search(line) and RED.search(line)] or (
        [title] if has_red and _words("hamburger", "burgers?", "meatballs?", "meat ?loaf", "kofta", "keema").search(title)
        else [])
    has_fish, has_shellfish = bool(FISH.search(text)), bool(SHELLFISH.search(text))
    if RAW_DISH.search(title) and (has_poultry or has_red or has_fish or has_shellfish):
        add("raw", "Served raw or not fully cooked, as the dish is made. " + HIGHER_RISK)
        return out
    if has_poultry:
        f, _ = _temp("poultry")
        add("poultry", f"Poultry: cook it through, until a thermometer reads {f} F ({celsius(f)} C), so salmonella "
                       "and other bacteria are killed.")
    if ground:
        f, _ = _temp("ground_meat")
        add("ground_meat", f"Ground meat: cook it through, to {f} F ({celsius(f)} C), as for a burger or meatballs.")
    if has_red and not ground:
        f, rest = _temp("whole_cut")
        if STEAK_DISH.search(title) and not MIXED_DISH.search(title) and (
                PREFERENCE_MEAT.search(text) or PREFERENCE_MEAT.search(title)):
            add("whole_cut", f"Steak and other whole cuts: cook it to how you like it. The FDA's safe minimum is "
                             f"{f} F ({celsius(f)} C), then a {rest}-minute rest; rarer is a personal choice with "
                             "more risk.")
        else:
            add("whole_cut", f"Beef, pork, lamb or veal: cook it through, to at least {f} F ({celsius(f)} C), then "
                             f"let it rest {rest} minutes.")
    if has_fish:
        f, _ = _temp("fish")
        add("fish", f"Fish: {f} F ({celsius(f)} C), or until the {table()['fish']['sign_without_thermometer']}.")
    if has_shellfish:
        add("shellfish", f"Shellfish: cook until the {table()['shellfish']['sign_without_thermometer']}.")
    return out
