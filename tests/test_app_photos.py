"""A photo never repeats down a list of recipes (med27-coder, 2026-12-03).

Recipes without a photo of their own fall back to a photo of the dish in general or of their country's cuisine, so
a list of Chinese recipes showed the same picture again and again. In a list, a photo already shown gives way to
the no-photo picture; a recipe's own page still shows it.
"""
import html
from pathlib import Path
from urllib.parse import quote

import pandas as pd

SOURCE = (Path(__file__).resolve().parents[1] / "app" / "app.py").read_text(encoding="utf-8")
BLOCK = SOURCE[SOURCE.index("def photo_for("):SOURCE.index("def nutrition_tab(")]


class Place:
    def __init__(self) -> None:
        self.drawn: list[str] = []

    def image(self, url: str, **_: object) -> None:
        self.drawn.append(url)

    def caption(self, _: str) -> None:
        pass

    def markdown(self, text: str, **_: object) -> None:
        self.drawn.append("placeholder" if "no-photo" in text else text)


def functions() -> dict:
    names = {"pd": pd, "html": html, "quote": quote, "plain": str, "art": lambda _: "",
             "from_commons": lambda v: isinstance(v, str) and v.startswith("https://commons.wikimedia.org/")}
    exec(BLOCK, names)   # noqa: S102 - the app's own functions
    return names


def row(**values: object) -> pd.Series:
    return pd.Series({"image_url": None, "photo_ok": None, "url": None, "source": "x", "thumb_url": None,
                      "file_page": None, "origin_country": "China", **values})


DISH = {"thumb_url": "https://commons.wikimedia.org/thumb/Mapo.jpg", "dish_label": "Mapo tofu", "credit": "A",
        "file_page": "https://commons.wikimedia.org/wiki/File:Mapo.jpg"}


def test_a_recipe_without_a_confirmed_photo_shows_the_placeholder_not_its_countrys_cuisine():
    f, place = functions(), Place()
    f["recipe_photo"](place, row(), "Dish", set[str]())   # a Chinese recipe with no photo of its own or its dish
    assert place.drawn == ["placeholder"]


def test_a_repeated_photo_in_a_list_shows_the_placeholder():
    f, place, shown = functions(), Place(), set[str]()
    for _ in range(3):
        f["recipe_photo"](place, row(**DISH), "Dish", shown)   # three recipes of one dish share its photo
    assert place.drawn == ["https://commons.wikimedia.org/thumb/Mapo.jpg", "placeholder", "placeholder"]


def test_different_photos_all_show_and_a_page_alone_keeps_its_photo():
    f, place, shown = functions(), Place(), set[str]()
    f["recipe_photo"](place, row(image_url="https://a.example/1.jpg"), "Dish", shown)
    f["recipe_photo"](place, row(image_url="https://a.example/2.jpg"), "Dish", shown)
    assert place.drawn == ["https://a.example/1.jpg", "https://a.example/2.jpg"]
    page = Place()
    f["recipe_photo"](page, row(image_url="https://a.example/1.jpg"), "Dish")   # its own page: no list
    assert page.drawn == ["https://a.example/1.jpg"]


def test_the_results_list_passes_one_set_for_the_whole_list():
    loop = SOURCE.index("for number, (_, row) in enumerate(results.iterrows()):")
    assert SOURCE.rindex("shown_photos: set[str] = set()", 0, loop) < loop
    assert "recipe_photo(picture, row, dish, shown_photos)" in SOURCE[loop:]
