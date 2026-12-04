"""EverFlavor AI: the front end (Streamlit), "EverFlavor Kitchen".

How to run it (from the project folder):

    pip install -r config/requirements-app.txt
    streamlit run app/app.py

A browser tab opens at http://localhost:8501. Save this file and the page reloads.

How Streamlit works, in one sentence: the whole file runs top to bottom every time
someone clicks something, and each `st.something(...)` call draws one thing on the page.

The look: a pixel-art kitchen behind the page and a pixel chef who reads out the results.
The art is drawn by design/pixel-art/make_pixel_art.py (one kitchen per color theme); the
color themes are in app/themes.py. Settings (top right of the page) switch the theme.
"""
import ast
import base64
import hashlib
import html
import importlib
import json
import random
import re
import sys
import threading
import urllib.parse
from functools import cache
from pathlib import Path
from typing import Any, cast
from urllib.parse import quote

import pandas as pd
import pydeck as pdk
import streamlit as st

# Let Python find our package in src/ (same trick the notebooks use).
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
# Streamlit Cloud reruns this file after a deploy but keeps the modules it imported before, so new code in
# src/everflavor would fail to import ("cannot import name ..."). When any of those files changed since they were
# loaded, forget the old copies so they load fresh; otherwise nothing is reloaded.
# Several sessions run this file at once (two visitors, two tabs, a rerun during start-up). The check, the clean-up
# and the stamp happen once, under one lock kept on `sys` (this file's own names are new on every run), and the
# stamp is set before the imports below: a second session must never delete modules another one is still loading
# (on Python 3.14 that broke @dataclass in cooking_time.py: AttributeError on sys.modules.get(...).__dict__).
_SRC_STAMP = max((p.stat().st_mtime for p in (ROOT / "src" / "everflavor").rglob("*.py")), default=0.0)
with sys.__dict__.setdefault("_everflavor_import_lock", threading.Lock()):
    if sys.modules.get("everflavor") is not None and getattr(sys.modules["everflavor"], "_app_stamp", None) != _SRC_STAMP:
        for _name in [m for m in sys.modules if m == "everflavor" or m.startswith("everflavor.")]:
            del sys.modules[_name]
        # Python remembers each folder's file list: without this, a module added by the deploy (a new file in
        # src/everflavor) is not found (ModuleNotFoundError on the live site, 2026-12-03)
        importlib.invalidate_caches()
    import everflavor as _everflavor_package  # the package itself, so the stamp goes on this fresh copy

    vars(_everflavor_package)["_app_stamp"] = _SRC_STAMP   # these copies match the files on disk now
    # The same for the data: the caches below are keyed on their code, not on the files they read, so after a
    # deploy that changed only data the live site kept serving the old recipes (2026-12-03). When a data file
    # changed since the caches were filled, empty them once; they refill from the new files.
    _DATA_STAMP = tuple((str(p.relative_to(ROOT)), p.stat().st_size, p.stat().st_mtime)
                        for folder in ("data/demo", "data/knowledge") for p in sorted((ROOT / folder).glob("*"))
                        if p.is_file())
    if sys.__dict__.get("_everflavor_data_stamp") != _DATA_STAMP:   # none yet: caches may predate this check
        st.cache_data.clear()
        st.cache_resource.clear()
    sys.__dict__["_everflavor_data_stamp"] = _DATA_STAMP

from chef_lines import (  # app/chef_lines.py: what the chef says, with its sources
    greeting,
    line,
)
from dish_info import (  # app/dish_info.py: the dish page's nutrition
    UNITS,
    as_number,
    dish_story,
    nutrition_facts,
    nutrition_line,
)
from themes import (  # app/themes.py: each kitchen's page colors
    NIGHT_COLORS,
    THEMES,
    kitchen_countries,
)
from updates import UPDATES  # app/updates.py: the What's new notes

from everflavor import __version__, ingredient_check, saved_recipes, waiter
from everflavor.calories import nutrition_estimate, usda_portions
from everflavor.chat import ChatReply, suggested_questions
from everflavor.chat import chat as chef_chat
from everflavor.confidence import CONFIDENCE, Confidence, ProfileResponse
from everflavor.cuisine import ORIGIN_LABELS
from everflavor.data_check import RECIPES as RECIPE_FILES
from everflavor.data_check import data_status
from everflavor.diets import DIET_PROFILES
from everflavor.dish_names import clean_title
from everflavor.dish_steps import cookware, methods_of, split_minutes, step_breakdown
from everflavor.domain import (
    FoodGraph,
    FoodNode,
    GraphRecommendationService,
    dish_from_record,
)
from everflavor.domain.food_graph import is_wikipedia, load_families
from everflavor.doneness import FDA_URL, THERMOMETER, cautions
from everflavor.flags import FLAG_RULES
from everflavor.llm import MAX_QUESTION_CHARS, check_and_explain, choose_model
from everflavor.parsing import parse_list_string
from everflavor.places import (
    UNKNOWN_LABEL,
    cuisine_name,
    find_stores_for,
    load_place_evidence,
    load_specialty_ingredients,
    map_places,
    nearest_places,
    place_facts,
    specialty_in,
    zip_center,
)
from everflavor.preferences import (
    clean_names,
    common_ingredients,
    drop_skipped,
    simplest,
)
from everflavor.quality import WEIGHTS as QUALITY_WEIGHTS
from everflavor.quality import quality_score
from everflavor.recipe_check import extract_ingredients, review
from everflavor.recommend import (
    baseline_recommend,
    fit_checks,
    passes_safety_filter,
    what_blocks,
    why_it_fits,
    within_calories,
)
from everflavor.restrictions import (
    ALCOHOL_CHOICES,
    CATEGORIES,
    RULES,
    SEVERITIES,
    SEVERITY_NAMES,
    AlcoholSetting,
    assess,
    profile_for,
    rule_ids_from_profile,
    rules_in,
)
from everflavor.review_words import verdict
from everflavor.safety import UserProfile
from everflavor.stores import COUNTRY_CUISINES
from everflavor.taxonomy import WorldPlace, load_taxonomy, load_world_tree, world_picker

ART = ROOT / "design" / "pixel-art" / "assets"   # drawn by design/pixel-art/make_pixel_art.py

# Notebook 01's full data, else the small demo data in git (the live site); everflavor.data_check says which, and
# names every missing file with what it adds (shown in Settings > Data on this computer)
DATA_STATUS = data_status(ROOT / "data" / "processed", ROOT / "data" / "demo")
DATA = DATA_STATUS["folder"] or ROOT / "data" / "processed"

# Shown before the camera is turned on: why the ingredient check asks for it and the limits it keeps
CAMERA_NOTE = (
    "**About the camera.** The ingredient check can use your camera to take one photo of a food item, "
    "so it can judge how fresh the item looks. Your browser asks for permission only after you press "
    "\"Turn on the camera\", never before.\n\n"
    "- It is used only here, in the Ingredient check, and only while it is turned on.\n"
    "- Only the photo you take is used, and only for this check: it goes to this app to be checked, is kept "
    "in memory, and is not saved, recorded or shared. The camera does not film or stream.\n"
    "- You can turn it off at any time, or upload a photo instead without using the camera.\n"
    "- You can also block the camera in your browser's site settings.")

# The chef in kitchens without their own: the classic white-hat chef from the team's references
# (design/pixel-art/make_chefs.py)
DEFAULT_CHEF = "ref_classic_"
# With "Match the kitchen to the cuisine" on (Settings), searching a cuisine family opens its kitchen
# (each family opens the kitchen of its biggest country in the data: China leads Asian recipes after India, which
# has no kitchen yet; Morocco leads African; Italy, Mexico and Lebanon the others. Japanese is in Settings.)
# A country opens the kitchen of its region (docs/plans/CUISINE_REGIONS.md); countries without a fitting kitchen
# yet open Classic rather than a wrong one. The Middle Eastern kitchen's countries come from the place tree's food
# regions (themes.KITCHEN_REGIONS)
TAX = st.cache_resource(load_taxonomy)()
COUNTRY_KITCHENS = {
    **dict.fromkeys(["China", "Taiwan"], "Chinese"), "Japan": "Japanese", "Mexico": "Mexican",
    **dict.fromkeys(["Italy", "Greece", "Spain", "Portugal", "France"], "Mediterranean"),
    **kitchen_countries(TAX),
    **dict.fromkeys(["Morocco", "Algeria", "Tunisia", "Libya"], "Moroccan"),
}
MIN_COUNTRY_RECIPES = 50          # a country is in the Country list with at least this many recipes
# Every way of naming where a dish is from (labels, countries, regions; lowercase) -> (country, region or None)
PLACE_WORDS = {**{label: place for label, place in ORIGIN_LABELS.items() if ":" not in label},
               **{country.lower(): (country, None) for country, _ in ORIGIN_LABELS.values()},
               **{region.lower(): (country, region) for country, region in ORIGIN_LABELS.values() if region}}


def read_search(query: object) -> tuple[str | None, str | None, list[str]]:
    """What a search asks for: the country and region it names, if any ("korean", "Louisiana", "Japan"), and the
    words left for the dish's name ("korean bbq" -> South Korea, ["bbq"]). The longest place name wins."""
    text = str(query or "").lower().split(" (")[0].strip()
    for place in sorted(PLACE_WORDS, key=len, reverse=True):
        padded = f" {text} "
        if f" {place} " in padded:
            country, region = PLACE_WORDS[place]
            return country, region, padded.replace(f" {place} ", " ").split()
    return None, None, text.split()
CUISINE_KITCHENS = {"Asian": "Chinese", "African": "Moroccan", "European": "Mediterranean",
                    "Latin American": "Mexican", "Middle Eastern": "Middle Eastern"}


def nice(column: str) -> str:
    """'contains_tree_nut' -> 'Tree nut', 'halal_friendly' -> 'Halal'."""
    return column.removeprefix("contains_").removesuffix("_friendly").replace("_", " ").capitalize()


def nice_diet(diet: str) -> str:
    """A diet as people pick it: 'halal_friendly' -> 'Halal-friendly' (a screen of the ingredients, never the
    diet itself), 'pescatarian' -> 'Pescatarian'."""
    return f"{nice(diet)}-friendly" if diet.endswith("_friendly") else nice(diet)


QUALITY_HELP = (
    "How complete and source-backed this recipe is, out of 100: a checked photo "
    f"({QUALITY_WEIGHTS['image']}), ingredients, amounts, servings and times and steps "
    f"({QUALITY_WEIGHTS['completeness']}), its source and its own page ({QUALITY_WEIGHTS['provenance']}), the country "
    f"and cuisine its source gives ({QUALITY_WEIGHTS['mapping']}) and no conflicting labels "
    f"({QUALITY_WEIGHTS['conflict_free']}). Results are ordered by how well they match first (70%), then by this "
    "score (30%); it never hides a recipe or changes a safety check.")
PHOTO_CUTOFF = -0.03     # clip_score below this: the photo does not show the dish (a first cutoff; the team refines it)


@st.cache_resource   # load the data once and share it (read only), not a fresh copy on every click
def load_recipes() -> pd.DataFrame:
    parts = [DATA / f"recipes_{split}.parquet" for split in ("train", "val", "test")]
    df = pd.concat([pd.read_parquet(p) for p in parts], ignore_index=True)
    # The photos and estimated times made next to the data (scripts/recipe_extras.py), when they are there
    for extra_name in ("recipe_photos", "recipe_times", "foodcom_details"):   # foodcom_details: scripts/recipe_details.py
        path = DATA / f"{extra_name}.parquet"
        if path.exists() and "recipe_id" in df:
            side = pd.read_parquet(path)
            new = [c for c in side.columns if c == "recipe_id" or c not in df.columns]   # notebook 01 may have them
            if len(new) > 1:
                df = df.merge(side[new], on="recipe_id", how="left")
    # Food.com recipes' own photos (notebook 10, a CC0 dataset): only where a recipe has no photo yet, with the same
    # logo marks and, when it has run, the same image check (photo_check_foodcom.parquet)
    foodcom = DATA / "foodcom_photos.parquet"
    if foodcom.exists() and "recipe_id" in df:
        side = pd.read_parquet(foodcom, columns=["recipe_id", "image_url", "photo_ok"])
        side_check = DATA / "photo_check_foodcom.parquet"
        if side_check.exists():
            scores = pd.read_parquet(side_check, columns=["recipe_id", "clip_score"])
            side.loc[side["recipe_id"].isin(scores.loc[scores["clip_score"] < PHOTO_CUTOFF, "recipe_id"]),
                     "photo_ok"] = False
        side = side.rename(columns={"image_url": "foodcom_url", "photo_ok": "foodcom_ok"})
        df = df.merge(side, on="recipe_id", how="left")
        if "image_url" not in df:
            df["image_url"], df["photo_ok"] = None, pd.NA
        missing = df["image_url"].isna() & df["foodcom_url"].notna()
        df.loc[missing, "image_url"] = df.loc[missing, "foodcom_url"]
        df.loc[missing, "photo_ok"] = df.loc[missing, "foodcom_ok"]
        df = df.drop(columns=["foodcom_url", "foodcom_ok"])
    # A photo the image check says does not show the dish (scripts/recipe_photos/check_photos.py, CLIP; cutoff from
    # a hand-checked sample, RECIPE_PHOTOS.md step 5) is hidden like a logo
    check = DATA / "photo_check.parquet"
    if check.exists() and "photo_ok" in df:
        scores = pd.read_parquet(check, columns=["recipe_id", "clip_score"])
        doubtful = df["recipe_id"].isin(scores.loc[scores["clip_score"] < PHOTO_CUTOFF, "recipe_id"])
        df.loc[doubtful, "photo_ok"] = False
    # A recipe's own photo a person turned down (data/reference/recipe_photo_review.csv: e.g. it shows the bottle,
    # not the sauce): hidden too, so the card falls back to a photo of the dish in general or the no-photo skillet
    recipe_review = ROOT / "data" / "reference" / "recipe_photo_review.csv"
    if recipe_review.exists() and "photo_ok" in df and "recipe_id" in df:
        turned_down = (r := pd.read_csv(recipe_review, dtype=str))[r["keep"].map(verdict) == "no"]["recipe_id"]
        df.loc[df["recipe_id"].isin(turned_down), "photo_ok"] = False
    # Free photos of dishes in general (scripts/dish_photos/), only for recipes with no photo of their own and only
    # the dishes the review has not turned down (data/reference/dish_photo_review.csv)
    dish_photos, review = DATA / "dish_photos.parquet", ROOT / "data" / "reference" / "dish_photo_review.csv"
    if dish_photos.exists() and "recipe_id" in df:
        dish_rows = pd.read_parquet(dish_photos, columns=["recipe_id", "dish_qid", "dish_label", "thumb_url", "file_page",
                                                      "credit"])
        if review.exists():
            refused = (r := pd.read_csv(review, dtype=str))[r["keep"].map(verdict) == "no"]["dish_qid"]
            dish_rows = dish_rows[~dish_rows["dish_qid"].isin(refused)]
        df = df.merge(dish_rows, on="recipe_id", how="left")
    fixes = ROOT / "data" / "reference" / "link_fixes.csv"   # a gone page -> the Internet Archive's copy of it
    if fixes.exists() and "url" in df:
        moved = pd.read_csv(fixes, dtype=str).set_index("old_url")["new_url"]
        df["url"] = df["url"].map(lambda u: moved.get(u, u) if isinstance(u, str) else u)
    # The Recipe Quality Score (everflavor.quality; docs/architecture/recipe_ranking.md): shown on each card and used
    # as 30% of the order among recipes that match the search, never instead of the match or the safety checks
    sources = pd.read_csv(ROOT / "data" / "reference" / "recipe_sources.csv", dtype=str).fillna("")
    links = ROOT / "data" / "knowledge" / "recipe_geo_links.parquet"
    clean = None
    if links.exists():
        geo = pd.read_parquet(links, columns=["recipe_id", "conflict"])
        clean = set(geo.loc[geo["conflict"].fillna("") == "", "recipe_id"].astype(str))
    df["quality_score"] = quality_score(df, set(sources.loc[sources["recipe_tier"] != "", "source"]), clean)
    return df


@cache
def art(name: str) -> str:
    """A pixel-art PNG as a data URI, so the page needs no file server ('' if it is missing)."""
    path = ART / f"{name}.png"
    return f"data:image/png;base64,{base64.b64encode(path.read_bytes()).decode()}" if path.exists() else ""


def style(theme: dict) -> str:
    """The page's CSS for one theme: the kitchen behind everything, panels over it, pixel fonts."""
    scene = art(f"kitchen_{theme['scene']}")
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Jersey+10&family=VT323&display=swap');
:root {{
  --panel: {theme['panel']}; --sidebar: {theme['sidebar']}; --border: {theme['border']};
  --text: {theme['text']}; --heading: {theme['heading']}; --button: {theme['button']};
  --button-hover: {theme['button_hover']}; --shadow: {theme['shadow']}; --bubble: {theme['bubble']};
  --pixel-font: 'Jersey 10', 'Courier New', monospace;   /* titles, tabs, buttons, numbers */
  --pixel-text: 'VT323', 'Courier New', monospace;       /* the chef's lines, small labels */
  /* One scale each for space, text and shadows: every size below comes from these */
  --space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem; --space-4: 1rem; --space-5: 1.5rem;
  --fs-1: 1rem; --fs-2: 1.35rem; --fs-3: 1.6rem; --fs-4: 2rem; --fs-5: 3.4rem;
  --shadow-1: 4px 4px 0 var(--shadow); --shadow-2: 6px 6px 0 var(--shadow); --shadow-3: 8px 8px 0 var(--shadow);
}}
/* The kitchen fills the window; image-rendering keeps the pixels sharp when it is scaled up */
.stApp {{
  background: var(--sidebar) url('{scene}') center bottom / cover no-repeat fixed;
  image-rendering: pixelated;
  color: var(--text);
}}
[data-testid="stHeader"] {{ background: transparent; }}
/* The title, the chef and the tools stand in the kitchen; only the tools sit on a panel, so the kitchen shows */
.block-container {{ max-width: 1100px; padding: 2.5rem 1.5rem 4rem; image-rendering: auto; }}
/* The title hangs on a wooden sign */
.stApp h1 {{
  display: inline-block; background: var(--panel); border: 4px solid var(--border);
  box-shadow: var(--shadow-2); padding: 0.4rem 1.1rem !important;
}}
.tagline {{
  display: inline-block; background: var(--panel); color: var(--text); border: 2px solid var(--border);
  padding: var(--space-1) var(--space-3); margin: var(--space-2) 0 0; font-size: var(--fs-1);
}}
/* The tools: a recipe card pinned over the counter */
[data-testid="stTabs"] {{
  background: color-mix(in srgb, var(--panel) 96%, transparent); border: 4px solid var(--border);
  box-shadow: var(--shadow-3); padding: var(--space-3) var(--space-5) var(--space-5);
}}
[data-testid="stSidebar"] {{ background: var(--sidebar); border-right: 4px solid var(--border); }}
/* Every text color comes from the theme, so a computer in dark mode does not paint white text on cream */
.stApp, .stApp p, .stApp li, .stApp label, [data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"],
[data-testid="stMetricLabel"] p, [data-testid="stMetricValue"], [data-testid="stSidebar"] * {{ color: var(--text); }}
h1, h2, h3, [data-testid="stTab"] p {{
  color: var(--heading) !important; font-family: var(--pixel-font) !important; font-weight: 400 !important;
  letter-spacing: 0.02em;
}}
.stApp h1 {{ font-size: var(--fs-5) !important; line-height: 1.1 !important; }}
.stApp h3 {{ font-size: var(--fs-4) !important; }}
h1 {{ letter-spacing: 0.02em; }}
/* Inputs stay light with dark text in every theme, so they are always readable */
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea, div[data-baseweb="base-input"] {{
  background: #FFFDF8 !important; border: 2px solid var(--border) !important; border-radius: 0 !important;
}}
div[data-baseweb="input"] input, textarea, div[data-baseweb="select"] * {{ color: #2B1E1A !important; }}
[data-testid="stTextInputRootElement"], div[data-baseweb="input"] {{ border-radius: 0 !important; }}
/* Chosen items in "I can't eat" / "I follow": the theme's button color, so the dark text stays readable */
[data-testid="stMultiSelectTagsContainer"] [data-tag] {{
  background: var(--button) !important; color: #2B1E1A !important; border: 2px solid var(--border) !important;
  border-radius: 0 !important;
}}
[data-testid="stMultiSelectTagsContainer"] [data-tag] * {{ color: #2B1E1A !important; }}
/* Pixel buttons: square corners, a hard shadow that "presses" on click */
.stButton button, [data-testid="stDownloadButton"] button {{
  background: var(--button); color: #2B1E1A; border: 3px solid var(--border); border-radius: 0;
  font-family: var(--pixel-font); font-size: var(--fs-2); font-weight: 400; box-shadow: var(--shadow-1); min-height: 44px;
}}
.stButton button:hover, [data-testid="stDownloadButton"] button:hover {{ background: var(--button-hover); border-color: var(--border); color: #2B1E1A; }}
.stButton button:active, [data-testid="stDownloadButton"] button:active {{ transform: translate(3px, 3px); box-shadow: 1px 1px 0 var(--shadow); }}
/* The label inside a button takes the button's pixel font and size (Streamlit sets its own on the <p>) */
.stButton button p, [data-testid="stDownloadButton"] button p {{ font-family: var(--pixel-font) !important; font-size: var(--fs-2) !important; color: inherit; }}
.stButton button p {{ white-space: normal !important; overflow: visible !important; text-overflow: clip !important; line-height: 1.1; }}
/* The main action stands out; the others are quieter, on the panel's color */
.stButton button[kind="secondary"], [data-testid="stDownloadButton"] button {{ background: var(--panel); }}
/* Filter pills: square chips on the panel; a chosen one takes the button color */
[data-testid="stButtonGroup"] button {{ border-radius: 0 !important; border: 2px solid var(--border) !important;
  background: var(--panel) !important; color: var(--text) !important; min-height: 36px; }}
[data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[aria-checked="true"] {{
  background: var(--button) !important; color: #2B1E1A !important; font-weight: 600; }}
/* Small print at full strength: Streamlit fades captions, which lowers their contrast below AA */
[data-testid="stCaptionContainer"] {{ opacity: 1 !important; }}
/* Dialogs (the setup, About this dish) in the pixel style: square, outlined, a hard shadow */
[data-testid="stDialog"] > div {{ border-radius: 0 !important; border: 4px solid var(--border); box-shadow: var(--shadow-3);
  background: var(--panel) !important; }}
/* Recipe cards (each container has a key, recipe-card-<n>, which Streamlit turns into a class) */
.stApp [class*="st-key-recipe-card"] {{
  background: var(--panel); border: 3px solid var(--border) !important; border-radius: 0 !important;
  box-shadow: var(--shadow-2); padding: var(--space-4) var(--space-5);
}}
[data-testid="stImage"] img {{ border: 3px solid var(--border); width: 100%; aspect-ratio: 4 / 3;
  object-fit: contain; background: var(--panel); }}   /* the whole photo, never cropped or zoomed */
/* The team's banners in What's new keep their own shape and frame */
[data-testid="stPopoverBody"] [data-testid="stImage"] img {{ border: none; aspect-ratio: auto; background: none;
  image-rendering: pixelated; }}   /* pixel-art banners (design/pixel-art/pixel_banners.py): hard edges */
/* The chef and the speech bubble */
.chef-row {{ display: flex; gap: 1.25rem; align-items: flex-end; margin: 0.5rem 0 1.25rem; }}
.chef {{ width: 128px; height: 128px; flex: none; background: center / contain no-repeat; image-rendering: pixelated; }}
.bubble {{
  position: relative; flex: 1 1 auto; overflow-wrap: anywhere; background: var(--bubble); color: var(--text); border: 3px solid var(--border);
  padding: 0.6rem 1rem; font-family: var(--pixel-text); font-size: var(--fs-3); line-height: 1.15;
  box-shadow: var(--shadow-1); min-width: 0;
}}
.bubble::before {{
  content: ''; position: absolute; left: -12px; bottom: 14px; border: 6px solid transparent;
  border-right-color: var(--border);
}}
/* Pixel icons instead of emoji: on the tabs, the Settings knob, and the recipe stats */
[data-testid="stTab"] p::before, [data-testid="stPopover"] button p::before, .ico {{
  content: ''; display: inline-block; vertical-align: middle; background: center / contain no-repeat;
  image-rendering: pixelated;
}}
[data-testid="stTab"] p::before {{ width: 40px; height: 40px; margin-right: 0.5rem; }}
[data-testid="stTab"][data-key="0"] p::before {{ background-image: url('{art("icon_find")}'); }}
[data-testid="stTab"][data-key="1"] p::before {{ background-image: url('{art("icon_check")}'); }}
[data-testid="stTab"][data-key="2"] p::before {{ background-image: url('{art("icon_map")}'); }}
[data-testid="stTab"][data-key="3"] p::before {{ background-image: url('{art("icon_camera")}'); }}
[data-testid="stTab"] p {{ font-size: var(--fs-3); }}
/* The "I can't eat" tabs (Allergies, Foods I don't eat): plain and small, without the main tabs' icons and card */
[class*="st-key-food-tabs"] [data-testid="stTabs"], .st-key-dish-tabs [data-testid="stTabs"] {{ background: none; border: none; box-shadow: none; padding: 0; }}
[class*="st-key-food-tabs"] [data-testid="stTab"] p::before, .st-key-dish-tabs [data-testid="stTab"] p::before {{ display: none !important; }}
[class*="st-key-food-tabs"] [data-testid="stTab"] p, .st-key-dish-tabs [data-testid="stTab"] p {{ font-size: var(--fs-1) !important; }}
/* Top right: the What's new bell and Settings (the oven knob), pixel buttons */
[data-testid="stPopover"] {{ display: flex; justify-content: flex-end; }}
[data-testid="stPopover"] button {{
  background: var(--panel); border: 3px solid var(--border); border-radius: 0; box-shadow: var(--shadow-1);
}}
[data-testid="stPopover"] button p {{ font-family: var(--pixel-font); font-size: var(--fs-2); color: var(--text); }}
[data-testid="stPopover"] button p::before {{ width: 24px; height: 24px; margin-right: 0.4rem; }}
.st-key-settings [data-testid="stPopover"] button p::before {{ background-image: url('{art("icon_settings")}'); }}
.st-key-saved-list [data-testid="stPopover"] button p::before {{ background-image: url('{art("icon_cloche")}'); }}
.st-key-whats-new [data-testid="stPopover"] button p::before {{ background-image: url('{art("icon_bell")}'); }}
/* A red dot and a little ring until this browser has opened the newest notes (set by kitchen_scene.html) */
.st-key-whats-new button {{ position: relative; }}
/* A window (dialog) on screen hides any open panel (Settings, Saved, Walter's bubble) instead of overlapping it */
body:has([data-testid="stDialog"]) [data-testid="stPopoverBody"] {{ display: none !important; }}
/* Walter's own colours, from his banner: pale mint and dark green (his bubble, his face, his examples) */
.walter-face.waiter-half {{ max-width: 168px; aspect-ratio: 192 / 256; }}   /* head to waist, in the setup */
.walter-face {{ width: 100%; max-width: 96px; aspect-ratio: 128 / 144; background: center bottom / contain no-repeat;
  image-rendering: pixelated; }}
[data-testid="stPopoverBody"]:has(.walter-bubble) {{ background: #EEF6EA !important; border-color: #2F6B4F !important; }}
[data-testid="stPopoverBody"]:has(.walter-bubble) button {{ border-color: #2F6B4F !important; }}
[data-testid="stPopoverBody"]:has(.walter-bubble) [aria-checked="true"], [data-testid="stPopoverBody"]:has(.walter-bubble)
  button[kind="pillsActive"] {{ background: #CFE6C8 !important; }}
.walter-example {{ border: 3px solid #2F6B4F; background: #EEF6EA !important; padding: 0.6rem 0.8rem;
  margin: 0.4rem 0 0.2rem; }}
/* Walter waits in the bottom-right corner: a round button with his picture (the words stay for screen readers) */
.st-key-walter-corner {{ position: fixed; right: 1.25rem; bottom: 1.25rem; z-index: 990; width: auto !important; }}
.st-key-walter-corner [data-testid="stPopover"] button {{ width: 92px; height: 92px; border-radius: 50%; padding: 0;
  background: #EEF6EA url('{art(WAITER_ART + "_happy")}') center 80% / 96% no-repeat; border: 3px solid #2F6B4F;
  box-shadow: var(--shadow-2); image-rendering: pixelated; }}
.st-key-walter-corner [data-testid="stPopover"] button p, .st-key-walter-corner [data-testid="stPopover"] button svg {{
  font-size: 0; width: 0; height: 0; overflow: hidden; }}
.st-key-waiter-chat-ai {{ font-size: var(--fs-1); color: var(--muted, inherit); }}
@media (max-width: 640px) {{   /* smaller on a phone, so he covers less of the page */
  .st-key-walter-corner {{ right: 0.6rem; bottom: 0.6rem; }}
  .st-key-walter-corner [data-testid="stPopover"] button {{ width: 60px; height: 60px; }}
}}
html[data-ef-news="1"] .st-key-whats-new button::after {{
  content: ''; position: absolute; top: -7px; right: -7px; width: 12px; height: 12px;
  background: #D9483B; border: 2px solid var(--border);
}}
html[data-ef-news="1"] .st-key-whats-new button p::before {{ animation: ring 2.4s steps(2) infinite; }}
@keyframes ring {{ 0%, 80%, 100% {{ transform: none; }} 85% {{ transform: rotate(-14deg); }} 90% {{ transform: rotate(14deg); }} }}
[data-testid="stPopoverBody"] {{
  background: var(--panel) !important; border: 3px solid var(--border) !important; border-radius: 0 !important;
  box-shadow: var(--shadow-2) !important; color: var(--text);
}}
[data-testid="stPopoverBody"] p, [data-testid="stPopoverBody"] li {{ color: var(--text); }}
.no-photo {{
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0.5rem;
  aspect-ratio: 4 / 3; background: var(--sidebar); border: 3px dashed var(--border); color: var(--text);
  font-family: var(--pixel-text); font-size: var(--fs-2); text-align: center; padding: var(--space-2);
}}
.no-photo .ico {{ width: 128px; height: 128px; }}  /* 64 px art at exactly 2x */
.no-photo small {{ font-size: var(--fs-1); }}
.updates h5 {{ font-family: var(--pixel-font); font-weight: 400; font-size: var(--fs-2); margin: var(--space-2) 0 0; color: var(--heading); }}
.updates ul {{ margin: 0.2rem 0 0.6rem 1.1rem; padding: 0; }}
.stats {{ display: flex; flex-wrap: wrap; gap: 0.75rem 1.5rem; margin: 0.25rem 0 0.75rem; }}
.stat {{ display: flex; align-items: center; gap: var(--space-2); font-family: var(--pixel-font); font-size: var(--fs-3); }}
.stat .ico, .bubble .ico {{ width: 32px; height: 32px; }}
.bubble .ico {{ margin-right: 0.5rem; }}
.stat small {{ font-family: var(--pixel-text); font-size: var(--fs-2); }}
/* The concept layout: the kitchen open under the title, the chef standing in it above the tabs (on every screen;
   the sidebar copy is not shown) */
.kitchen-view {{ height: 12vh; }}
.st-key-chef-main {{ max-width: 760px; }}
.st-key-chef-main .chef {{ width: 150px; height: 150px; }}
.st-key-chef-side {{ margin-top: 0.5rem; }}
.st-key-chef-side .chef-row {{ flex-direction: column-reverse; align-items: center; gap: 0.9rem; }}
.st-key-chef-side .chef {{ width: 132px; height: 132px; }}
.st-key-chef-side .bubble {{ font-size: 1.15rem; line-height: 1.1; width: 100%; padding: 0.45rem 0.7rem; }}
.st-key-chef-side .bubble::before {{
  left: calc(50% - 6px); bottom: -12px; border-right-color: transparent; border-top-color: var(--border);
}}
.st-key-chef-side {{ display: none; }}
/* The button that opens the profile (allergies, diets) when the sidebar is closed: a real button in the theme's
   button colour, with its name, so people find where to start (contrast checked in tests/test_app_contrast.py) */
[data-testid="stExpandSidebarButton"] {{ background: var(--button); color: #2B1E1A; border: 3px solid var(--border);
  box-shadow: var(--shadow-1); border-radius: 0; padding: 0.2rem 0.6rem; width: auto; gap: 0.35rem; }}
[data-testid="stExpandSidebarButton"]::after {{ content: "Your profile"; font-weight: 700; font-size: var(--fs-1); }}
[data-testid="stExpandSidebarButton"]:hover {{ background: var(--button-hover); color: #2B1E1A; }}
[data-testid="stExpandSidebarButton"] svg {{ fill: #2B1E1A; color: #2B1E1A; }}
/* The phone's "Your profile" button (the sidebar is hidden on phones) */
.open-profile {{ display: none; }}
@media (max-width: 640px) {{
  .open-profile {{ display: block; width: 100%; min-height: 44px; text-align: left; cursor: pointer; font-weight: 700;
    background: var(--button); color: #2B1E1A; border: 3px solid var(--border); box-shadow: var(--shadow-1);
    padding: var(--space-2) var(--space-3); font-size: var(--fs-1); margin-bottom: var(--space-3); }}
}}
@media (max-width: 640px) {{
  .st-key-chef-main .chef {{ width: 80px; height: 80px; }}
  .kitchen-view {{ height: 16vh; }}
  .block-container {{ padding: 1.25rem 1rem 3rem; }} .chef {{ width: 80px; height: 80px; }}
  [data-testid="stTabs"] {{ padding: 0.5rem 0.9rem 1.25rem; }}
  [data-testid="stTab"] p::before {{ width: 28px; height: 28px; margin-right: 0.3rem; }}
  [data-testid="stTab"] p {{ font-size: 1.2rem; }}
  .stApp h1 {{ font-size: 2.4rem !important; }}
  .stats {{ gap: var(--space-2) var(--space-4); }} .stat {{ font-size: var(--fs-2); }} .stat .ico {{ width: 24px; height: 24px; }}
}}
/* Badges: an icon and the back end's words; the check a recipe passed, or a warning (never the icon alone) */
.badge {{ display: flex; align-items: center; gap: var(--space-2); background: var(--bubble); color: var(--text);
  border: 2px solid var(--border); padding: var(--space-1) var(--space-3); margin: var(--space-1) 0 var(--space-3);
  font-size: var(--fs-1); line-height: 1.35; }}
.badge .ico {{ width: 24px; height: 24px; flex: none; }}
img.sign {{ width: 24px; height: 24px; image-rendering: pixelated; vertical-align: middle; margin-right: 0.25rem; }}
.badge-warn {{ border-style: dashed; }}
.dish-story {{ margin: 0 0 var(--space-2); font-size: var(--fs-1); line-height: 1.45; }}
.dish-story a {{ font-size: 0.8em; white-space: nowrap; }}
.safe-ticks {{ list-style: none; display: flex; flex-wrap: wrap; gap: var(--space-1) var(--space-3); padding: 0; margin: 0 0 var(--space-2); font-weight: 600; }}
.safe-ticks li {{ margin: 0; }}
.safe-ticks li::before {{ content: "\\2713\\00a0"; font-weight: 700; }}
/* The landing's three promises, as quiet chips (no shadow: they are not buttons) */
.trust {{ display: flex; flex-wrap: wrap; gap: var(--space-2) var(--space-3); margin-top: var(--space-3); }}
.trust .chip {{ display: inline-flex; align-items: center; gap: var(--space-2); border: 2px solid var(--border);
  background: var(--bubble); padding: var(--space-1) var(--space-3); font-size: var(--fs-1); }}
.trust .chip .ico {{ width: 20px; height: 20px; }}
/* What the results were checked for, and the Check tab's single verdict */
.st-key-safety-summary {{ margin: var(--space-2) 0 var(--space-3); }}
.st-key-safety-summary .badge {{ margin: 0; font-size: var(--fs-1); }}
.st-key-verdict {{ background: var(--panel); border: 3px solid var(--border); box-shadow: var(--shadow-1);
  padding: var(--space-3) var(--space-4); margin-top: var(--space-3); }}
/* Footer: the disclaimer and the people behind the project, on a wooden board */
.site-footer {{
  margin-top: 2.5rem; background: var(--panel); color: var(--text); border: 4px solid var(--border);
  box-shadow: var(--shadow-2); padding: var(--space-4) var(--space-5); font-size: var(--fs-1); line-height: 1.5;
}}
.site-footer .footer-title {{ font-family: var(--pixel-font); font-weight: 400; font-size: var(--fs-3); color: var(--heading); margin: 0 0 var(--space-1); padding: 0; }}
.site-footer ul {{ margin: 0.25rem 0 0.75rem 1.1rem; padding: 0; }}
.site-footer a {{ color: var(--heading); font-weight: 600; }}
.site-footer .credits {{ display: flex; flex-wrap: wrap; gap: 0.5rem 1.25rem; margin: 0.25rem 0 0.75rem; }}
.site-footer small {{ font-size: var(--fs-1); }}
.chef {{ cursor: pointer; transition: transform 0.1s steps(2); }}
.chef:active {{ background-image: url('{art("chef_" + theme.get("chef", DEFAULT_CHEF) + "wink")}') !important; animation: hop 0.35s steps(3); }}
@keyframes hop {{ 50% {{ transform: translateY(-10px); }} }}
@keyframes wiggle {{ 25% {{ transform: rotate(-12deg); }} 75% {{ transform: rotate(12deg); }} }}
[data-testid="stTab"]:active p::before, .stat:hover .ico, .bubble:hover .ico {{ animation: wiggle 0.3s steps(2); }}
.st-key-settings [data-testid="stPopover"] button p::before {{ transition: transform 0.3s steps(3); }}
.st-key-settings [data-testid="stPopover"] button:hover p::before {{ transform: rotate(90deg); }}
/* The interactive kitchen: a layer behind the page (app/kitchen_scene.html). Taps on empty parts of the
   page fall through to it; buttons, fields, tabs, cards and the chef still get their own taps. */
.stApp {{ isolation: isolate; }}
[data-testid="stElementContainer"]:has(iframe[title="st.iframe"]) {{
  position: fixed !important; inset: 0; z-index: -1; width: 100vw !important; height: 100vh !important; margin: 0;
}}
[data-testid="stElementContainer"]:has(iframe[title="st.iframe"]) iframe {{
  width: 100vw !important; height: 100vh !important; border: 0;
}}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stAppViewContainer"] > div:has([data-testid="stMain"]),
[data-testid="stMain"], .block-container, .block-container * {{ pointer-events: none; }}
[data-testid="stSidebar"], [data-testid="stHeader"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] {{ pointer-events: auto; }}
.block-container :is(button, input, textarea, a, label, [role="tab"], [role="slider"], [data-baseweb="select"],
  [data-testid="stTabs"], [class*="st-key-recipe-card"], [data-testid="stPopover"], .chef, .bubble,
  .stat, h1, .tagline, .site-footer, iframe) {{ pointer-events: auto; }}
@media (prefers-reduced-motion: reduce) {{
  .stButton button:active, .chef:active {{ transform: none; animation: none; }}
  [data-testid="stTab"]:active p::before, .stat:hover .ico, .bubble:hover .ico {{ animation: none; }}
  [data-testid="stPopover"] button:hover p::before {{ transform: none; }}
  html[data-ef-news="1"] .st-key-whats-new button p::before {{ animation: none; }}
}}
</style>
"""


STATIC_SCENES = Path(__file__).with_name("static") / "scenes"   # served at app/static/scenes/ (git-ignored copies)


@cache
def scene_file(scene: str) -> str:
    """The scene's file as Streamlit serves it ("scenes/scene_v5_mexican.json?v=<hash>"), so the browser fetches a
    kitchen once and keeps it: a change of kitchen or hour then sends a small page, not 1-1.5 MB of pictures.
    "" when static serving is off or the copy cannot be written (the page then carries the scene itself)."""
    layers = ART / f"scene_{scene}.json"
    if not layers.exists() or not st.get_option("server.enableStaticServing"):
        return ""
    data = layers.read_bytes()
    target = STATIC_SCENES / layers.name
    try:
        if not target.exists() or target.read_bytes() != data:
            STATIC_SCENES.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    except OSError:
        return ""
    return f"scenes/{layers.name}?v={hashlib.sha256(data).hexdigest()[:12]}"


@cache
def scene_page(scene: str, hour: str = "afternoon") -> str:
    """The interactive kitchen for one theme: app/kitchen_scene.html with that theme's pieces filled in. hour:
    morning, afternoon, evening or night, or "auto" for the visitor's clock (read in their browser). The pieces
    come from the served scene file when there is one (`scene_file`), else they are written into the page."""
    layers = ART / f"scene_{scene}.json"
    template = Path(__file__).with_name("kitchen_scene.html")
    if not (layers.exists() and template.exists()):
        return ""
    served = scene_file(scene)
    pieces = (f"await fetch(new URL({json.dumps('app/static/' + served)}, parent.document.baseURI))"
              ".then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })"
              if served else layers.read_text(encoding="utf-8"))
    return (template.read_text(encoding="utf-8").replace("__SCENE__", pieces)
            .replace("__VERSION__", __version__).replace("__HOUR__", hour))


def kitchen_scene(scene: str, hour: str) -> None:
    """Put the interactive kitchen behind the page (the CSS makes it fill the window). Without the
    scene files the page keeps the still picture."""
    page = scene_page(scene, hour)
    if page:
        st.iframe(page, height=10)   # our own template only (never user input), like the deprecated components.html


def chef_says(place, mood: str, message: str, icon: str | None = None) -> None:
    """Draw the chef with a speech bubble. mood: 'happy', 'alert' or 'thinking'; icon: one of the
    result icons ('safe', 'alert', 'empty') shown at the start of the bubble.

    The chef only reads out what the back end decided; it never decides anything itself.
    """
    figure = f'<div class="chef" role="img" aria-label="The chef, {mood}" style="background-image: url({art("chef_" + CHEF + mood)})"></div>'
    badge = f'<span class="ico" style="background-image: url({art("icon_" + icon)})"></span>' if icon else ""
    for spot in place if isinstance(place, (list, tuple)) else [place]:   # the sidebar, and the page on phones
        spot.markdown(f'<div class="chef-row">{figure}<div class="bubble">{badge}{html.escape(message)}</div></div>',
                      unsafe_allow_html=True)


def cooking(message: str = "Cooking..."):
    """The "cooking in progress" screen: an egg frying in a pan over a fire (design/pixel-art/make_loading.py),
    shown while the app works. Returns the spot it is drawn in; call .empty() on it when done."""
    spot = st.empty()
    spot.markdown(f"""<style>@keyframes fry {{ to {{ background-position: -640px 0; }} }}
.cooking {{ display: flex; flex-direction: column; align-items: center; gap: 0.4rem; padding: 1rem; }}
.cooking .pan {{ width: 160px; height: 128px; image-rendering: pixelated; animation: fry 0.8s steps(4) infinite;
  background: url('{art("loading_eggs")}') 0 0 / 640px 128px no-repeat; }}
@media (prefers-reduced-motion: reduce) {{ .cooking .pan {{ animation: none; background-position: -480px 0; }} }}
</style><div class="cooking" role="status"><div class="pan"></div><p>{html.escape(message)}</p></div>""",
                  unsafe_allow_html=True)
    return spot


LANGUAGES = {"es": "Spanish", "it": "Italian", "el": "Greek", "fr": "French", "ja": "Japanese", "hi": "Hindi",
             "ar": "Arabic", "zh": "Mandarin", "ko": "Korean", "th": "Thai", "fa": "Persian", "tr": "Turkish"}


@cache
def pronunciations() -> pd.DataFrame:
    """How to say the most common foreign dish names (data/reference/dish_pronunciation.csv, from Wikidata and
    Lingua Libre, docs/plans/DISH_PRONUNCIATION.md), longest name first so "chile chipotle" wins over "chipotle"."""
    path = ROOT / "data" / "reference" / "dish_pronunciation.csv"
    if not path.exists():
        return pd.DataFrame(columns=["dish"])
    table = pd.read_csv(path, dtype=str).fillna("")   # all text: no number column filled with ""
    return table.iloc[table["dish"].str.len().sort_values(ascending=False).index]


def say_it(dish: str) -> dict | None:
    """The pronunciation row for the dish name the recipe's name contains (a whole word), or None."""
    words = f" {dish.lower()} "
    for row in pronunciations().to_dict("records"):
        if f" {row['dish']} " in words:
            return row
    return None


def say_it_line(entry: dict) -> str:
    """'Say it: PEH-stoh (pesto alla genovese, Italian name)': the respelling, and the dish's own name when the
    recipe's name differs from it."""
    native = str(entry["native_name"])
    language = LANGUAGES.get(str(entry["lang"]), str(entry["lang"]))
    own = f" ({plain(native)}, {plain(language)})" if native and native.lower() != str(entry["dish"]).lower() else ""
    return f"Say it: {plain(entry['respelling'])}{own}"


def from_commons(url: object) -> bool:
    """A link that really is Wikimedia Commons over https (the dish photos and their file pages), nothing else."""
    return isinstance(url, str) and re.match(r"https://(?:upload|thumb|commons)\.wikimedia\.org/", url) is not None


def plain(text: object) -> str:
    """Text from outside (a photo's author, a dish's name, what the user typed) shown as words only, in Markdown
    (st.caption, st.markdown without HTML): every Markdown and HTML sign gets a backslash, so it shows as itself and
    nothing becomes a link, a tag or a format. (HTML codes such as &amp; would show as codes there.) A list shows
    as its items."""
    if isinstance(text, list | tuple | set):
        text = ", ".join(map(str, text))
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&$-])", r"\\\1", str(text))   # $: two would start LaTeX


def video_search_link(dish: str, country: object) -> str:
    """A YouTube search for the dish (no API, no key, nothing plays by itself): the dish's own name and, when
    known, its country, so "bulgogi" finds Korean bulgogi."""
    words = f"{dish} {country if isinstance(country, str) and country != 'Unknown' else ''} recipe"
    return "https://www.youtube.com/results?search_query=" + "+".join(re.findall(r"[\w'-]+", words))


@st.cache_resource
def walter_notes() -> waiter.Knowledge | None:
    """Walter's knowledge notebook (data/knowledge/dishes.jsonl, sourced facts), loaded once; None if missing."""
    path = ROOT / "data" / "knowledge" / "dishes.jsonl"
    return waiter.Knowledge.load(path) if path.exists() else None


@st.cache_resource
def food_graph() -> FoodGraph | None:
    """The Food Graph (domain/food_graph.py): the knowledge notebook's dishes, notebook 15's Wikidata families and
    the Food Taxonomy, built once; None without the notebook."""
    notes = walter_notes()
    if notes is None:
        return None
    dishes = {}
    for record in notes.dishes:
        try:
            dish = dish_from_record(record)
        except ValueError:   # an entry without a name: not a dish
            continue
        dishes.setdefault(dish.dish_id, dish)
    return FoodGraph.build(dishes, TAX, load_families(ROOT / "data" / "knowledge" / "dish_families.json"))


def graph_link(node: FoodNode) -> str:
    """A dish's name, linked to its Wikipedia article when the source gives one (brackets in the address encoded)."""
    if is_wikipedia(node.url):
        return f"[{plain(node.name)}]({node.url.replace('(', '%28').replace(')', '%29')})"
    return plain(node.name)


@st.cache_resource
def article_versions() -> dict[str, dict]:
    """Review item 42 (med27-coder, 2026-11-30): a dish's versions in its own Wikipedia article's words
    (data/knowledge/dish_versions.json, scripts/knowledge/version_sources.py); {} when the file is not there."""
    path = ROOT / "data" / "knowledge" / "dish_versions.json"
    return json.loads(path.read_text(encoding="utf-8")).get("dishes", {}) if path.exists() else {}


def article_versions_note(qid: str) -> None:
    """The article's versions section, quoted with its credit, for a dish Wikidata gives no versions."""
    v = article_versions().get(qid)
    if v:
        st.markdown(f"**Versions:** {plain(v['text'])}")
        st.caption(f"From the \"{plain(v['heading'])}\" section of Wikipedia's article, in its own words: "
                   f"[{plain(v['credit'])}]({v['url']}), {plain(v['licence'])}.")


def dish_family(dish: str, where: object) -> None:
    """The dish's family, its versions and "more like this", only from the graph's edges (Wikidata's "subclass
    of" via notebook 15): no recommendation is made up, and a dish with no edges shows nothing. With no versions
    there, the versions section of the dish's own Wikipedia article, quoted (review item 42)."""
    graph, qid = food_graph(), graph_dish(dish, where)
    if graph is None or f"dish:{qid}" not in graph.nodes:
        if qid:
            article_versions_note(qid)
        return
    kinds = [*graph.variant_of(qid), *graph.families_of(qid)][:3]
    versions = graph.variants_of(qid)[:8]
    parent = graph.variant_of(qid)[:1]   # a version itself (Hyderabadi biryani): show the other versions of its dish
    siblings = [] if versions or not parent else [
        n for n in graph.variants_of(parent[0].id.removeprefix("dish:")) if n.id != f"dish:{qid}"][:8]
    related = graph.related(qid, 8)
    lines = []
    if kinds:
        lines.append("**Dish family:** a kind of " + ", ".join(graph_link(n) for n in kinds))
    for label, shown in (("Versions", versions), (f"Other versions of {plain(parent[0].name)}" if parent else "", siblings)):
        if shown:
            lines.append(f"**{label}:** " + " · ".join(graph_link(n) + ("" if n.in_everflavor else " (not in EverFlavor yet)")
                                                      for n in shown))
    if related:
        lines.append("**More like this:** " + " · ".join(graph_link(n) for n in related))
    if lines:
        st.markdown("  \n".join(lines))
        st.caption("From Wikidata's \"subclass of\" links (CC0), as Wikidata groups them; nothing here is guessed.")
    if not versions and not siblings:
        article_versions_note(qid)


def graph_dish(dish: str, where: object) -> str:
    """The Wikidata QID of a recipe's dish, found as Walter finds it; "" when the notebook does not know it."""
    notes = walter_notes()
    entry = notes.find(dish, where if isinstance(where, str) and where != "Unknown" else None) if notes else None
    return str(entry.get("qid") or "") if entry else ""


def graph_card_line(dish: str, where: object) -> str:
    """One short line for a search result, all from the Food Graph: what the dish is a kind of, its versions, and
    its food region ("A kind of rice dish · versions: Hyderabadi biryani, Sindhi biryani · South Asia")."""
    graph, qid = food_graph(), graph_dish(dish, where)
    if graph is None or f"dish:{qid}" not in graph.nodes:
        return ""
    parts = []
    kinds = [*graph.variant_of(qid), *graph.families_of(qid)][:2]
    if kinds:
        parts.append("A kind of " + " and ".join(plain(n.name) for n in kinds))
    versions = graph.variants_of(qid)
    if versions:
        parts.append("versions: " + ", ".join(plain(n.name) for n in versions[:3])
                     + (f" and {len(versions) - 3} more" if len(versions) > 3 else ""))
    for place in graph.places_of(qid)[:1]:
        region = next((n for n in [place, *graph.ancestors(place.id, ("part_of",))] if n.node_type == "region"), None)
        if region:
            parts.append(plain(region.name))
    return " · ".join(parts)


EXPLORE_DISHES = 60   # dishes listed per place in Explore (the most particular to the place first)


def walter_face(place, mood: str = "happy", who: str | None = None, half: bool = False) -> None:
    """Walter's picture, built into the page (a data URI like the chefs), so it never breaks when the app restarts
    the way a served st.image link does."""
    name = who or WAITER   # Walter or Nathalie (Settings > Your waiter)
    picture = art(f"{name.lower()}_half") if half else art(f"{name.lower()}_{mood}") or art(f"{name.lower()}_happy")
    place.markdown(f'<div class="walter-face{" waiter-half" if half else ""}" role="img" '
                   f'aria-label="{html.escape(name)}, your waiter, {"smiling" if half else html.escape(mood)}" '
                   f'style="background-image: url({picture})"></div>',
                   unsafe_allow_html=True)


def credit(sources: list[str]) -> str:
    """The small credit line under Walter's words: each source with its licence (Wikipedia text is CC BY-SA 4.0
    and needs the credit; Wikidata is CC0)."""
    parts = [f"{html.escape(s)} (Wikipedia contributors, CC BY-SA 4.0)" if s.startswith("Wikipedia")
             else f"{html.escape(s)} (CC0)" if s == "Wikidata" else html.escape(s) for s in sources]
    return f"<small>Source: {'; '.join(parts)}</small>"


def walter_panel(row: pd.Series, dish: str, country: object) -> None:
    """Walter, the AI waiter, in his corner bubble (about the dish last opened): one insight card (a sourced
    fact), "Tell me more", reading links by the user's style, and questions (chips or typed). He explains the
    back end's flags; he never decides safety."""
    notes = walter_notes()
    entry = notes.find(dish, country if isinstance(country, str) else None) if notes else None
    turns = st.session_state.setdefault("walter_turns", {})
    turn = turns.get(dish, 0)
    style_name = PREFS["walter"]
    # A typed "make it funny" switches the tone before the tone chips are drawn (once per new question)
    typed_now = str(st.session_state.get(f"walter_q_{dish}") or "")
    if typed_now and typed_now != st.session_state.get("walter_tone_seen"):
        st.session_state["walter_tone_seen"] = typed_now
        asked = waiter.split_tone(waiter.screen_question(typed_now)[0])[0]
        if asked:
            PREFS["tone"] = asked
            st.query_params["tone"] = asked   # the address is written before this dialog runs
            st.session_state["tone_picked"] = True
    tone = waiter.TONES[PREFS["tone"]]
    card = waiter.insight(entry, style_name, turn, tone.label)
    face, words = st.columns([1, 9], vertical_alignment="center")
    walter_face(face, waiter.face_for(card, tone.label) if card else "happy")
    if card:
        lead = f"{html.escape(card.lead)} " if card.lead else ""
        words.markdown(f"**{WAITER}, your waiter:** {lead}{html.escape(card.text)}<br>{credit(card.sources)}",
                       unsafe_allow_html=True)
    else:
        words.markdown(f"**{WAITER}, your waiter:** {html.escape(waiter.greeting(WAITER))}")
    # How he tells it: the same setting as Settings > How Walter tells his stories, kept in the page address
    if st.session_state.get("walter_tone") != PREFS["tone"]:
        st.session_state["walter_tone"] = PREFS["tone"]
    st.pills("How should I tell it?", list(waiter.TONES), key="walter_tone", on_change=pick_tone,
             help=" ".join(f"{t.label}: {t.blurb}" for t in waiter.TONES.values()))
    if not st.session_state.get("tone_picked") and "tone" not in st.session_state.get("tone_from_url", ()):
        st.caption("New here? Pick how I tell my facts, or just ask (\"keep it simple\", \"make it funny\"). "
                   "I'll remember it; it's also in Settings.")
    if entry and (entry.get("more_fun_facts") or entry.get("learn_more")):
        with st.expander("Tell me more"):
            for fact in waiter.facts_for(entry, preset=waiter.PRESETS[style_name], tone=tone)[:6]:
                st.markdown(f"- *{fact['topic']}*: {html.escape(fact['text'])}", unsafe_allow_html=True)
            links = [link for link in entry.get("learn_more", []) if link["level"] in waiter.PRESETS[style_name].links]
            if links:
                st.markdown("Read more: " + " · ".join(f"[{link['title']}]({link['url']})" for link in links))
    chip = st.pills(f"Ask {WAITER}", [s.label for s in waiter.SKILLS], key=f"walter_chip_{dish}")
    typed = st.text_input("Or type a question", key=f"walter_q_{dish}", max_chars=waiter.MAX_QUESTION,
                          placeholder="What inspired it? Where is it from?")
    if not (chip or typed):
        return
    limiter = st.session_state.setdefault("walter_limit", waiter.RateLimiter())
    log = st.session_state.setdefault("walter_log", waiter.SecurityLog())
    flags = [nice(rule) for rule in FLAG_RULES if bool(row.get(rule, False)) is True]
    avoid = [nice(rule) for rule in st.session_state.get("avoid", [])]
    listed = row.get("ingredient_list")   # a numpy array in the data: no "or []" on it (ambiguous truth value)
    ingredients = [str(item) for item in listed] if listed is not None else []
    ctx = waiter.Context(dish=entry, dish_name=dish, ingredients=ingredients,
                         flags=flags, avoid=avoid, knowledge=notes, turn=turn)
    skill = next((s.name for s in waiter.SKILLS if s.label == chip), None) if chip and not typed else None
    last = st.session_state.setdefault("walter_last", {})
    thinking = st.empty()   # the waiter's thinking face while the answer is worked out
    walter_face(thinking, "thinking")
    with st.spinner(waiter.waiting_line(turn)):
        reply = waiter.ask(typed, ctx, style_name, limiter, log, skill=skill, tone_name=tone.label,
                           last_skill=last.get(dish))
        suggested = reply.dishes   # the dishes stay cards even when the local AI retells the words
        if PREFS["retell"] and ai["kind"] == "ollama":   # opt-in; story answers only, checked, else the sources' words
            reply = waiter.reword(reply, ai["model"], profile, style_name, dish_name=dish,
                                  tone_name=reply.tone or tone.label, waiter_name=WAITER)
    thinking.empty()
    turns[dish] = turn + 1
    if reply.skill != "refused":
        last[dish] = reply.skill
    face, words = st.columns([1, 9], vertical_alignment="center")
    walter_face(face, waiter.face_for(reply, reply.tone or tone.label))
    if reply.tone:
        words.caption(f"Okay: {reply.tone.lower()} from now on (Settings > How {WAITER} tells stories).")
    said = "  \n".join(md_text(line) for line in reply.text.split("\n"))   # one point per line (Key points)
    lead = f"*{md_text(reply.lead)}*  \n" if reply.lead and not reply.reworded else ""
    words.markdown(lead + said)   # plain text: a model's words never become links or markup
    if reply.sources:
        note = " Retold by the local AI from this source." if reply.reworded else ""
        words.markdown(credit(reply.sources) + f"<small>{note}</small>", unsafe_allow_html=True)
    if reply.links:
        words.markdown(" · ".join(f"[{link['title']}]({link['url']})" for link in reply.links))
    if suggested:
        walter_cards(suggested, key=f"{dish}-{turn}")


def best_recipe_for(dish: dict) -> pd.Series | None:
    """The dish's best recipe for this profile: one of its recipes (recipes_by_dish) that passes the same safety
    check as every result (and leaves out the foods the user skips), the highest Recipe Quality Score first. None
    when it has no recipe or none fits: Walter then offers the country, never an unchecked recipe."""
    country = dish.get("country")
    if not isinstance(country, str) or not dish.get("qid"):
        return None
    ids = recipes_by_dish(country, ((str(dish["qid"]), str(dish["name"])),)).get(str(dish["qid"]), [])
    if not ids:
        return None
    table = load_recipes()
    rows = drop_skipped(table[table["recipe_id"].astype(str).isin(ids)], profile.skip)
    fits = rows[rows.apply(lambda r: passes_safety_filter(r, profile.avoid, profile.vegetarian, profile.vegan,
                                                          profile.diets), axis=1).astype(bool)] if len(rows) else rows
    if fits.empty:
        return None
    return fits.sort_values("quality_score", ascending=False, kind="stable").iloc[0]         if "quality_score" in fits else fits.iloc[0]


def open_from_walter(recipe_id: str, dish: str) -> None:
    st.session_state["walter_open"] = (recipe_id, dish)   # the recipe page opens on the next run, outside the popover


def walter_cards(dishes: list[dict], key: str) -> None:
    """Walter's suggestions as cards, each one click from its recipe, its country and its cuisine (med27-coder,
    2026-12-03: no new search for a dish he already named). The recipe is the dish's best one that passes the
    profile's checks; the country and its food region open in Find recipes."""
    for number, dish in enumerate(dishes[:3]):
        country = dish.get("country") if isinstance(dish.get("country"), str) else None
        node = TAX.node_for(country) if country else None
        path = TAX.path(node) if node else []
        region = path[-2] if len(path) > 2 else None   # the food region the country sits in (West Africa)
        best = best_recipe_for(dish)
        with st.container(border=True, key=f"walter-card-{key}-{number}"):
            st.markdown(f"**{md_text(str(dish['name']))}**")
            facts = [country or "", region.name if region else ""]
            if best is not None:
                minutes = best.get("minutes")
                servings = best.get("servings")
                facts += [f"{int(minutes)} min" if minutes is not None and pd.notna(minutes) else "",
                          f"serves {servings:g}" if isinstance(servings, int | float) and pd.notna(servings) else "",
                          f"recipe quality {int(best['quality_score'])}/100" if pd.notna(best.get("quality_score"))
                          else ""]
            st.caption(" · ".join(f for f in facts if f) or "Where it is from is not known yet")
            view, save, place, cuisine = st.columns(4)
            if best is not None:
                recipe_id = str(best.get("recipe_id", best["recipe_name"]))
                view.button("View recipe", key=f"walter-view-{key}-{number}", width="stretch", type="primary",
                            on_click=open_from_walter, args=(recipe_id, str(dish["name"])))
                saved = recipe_id in st.session_state.get("saved", {})
                entry = {"name": str(dish["name"]), "lines": [f"From {country}" if country else "From Walter",
                                                              *([str(best["url"])] if isinstance(best.get("url"), str)
                                                                else [])]}
                save.button("Saved" if saved else "Save", key=f"walter-save-{key}-{number}", width="stretch",
                            on_click=toggle_saved, args=(recipe_id, entry),
                            help="Kept in this browser. Favorites and collections come with accounts.")
            else:
                view.caption("No recipe that fits your profile yet")
            if node:
                place.button(f"Explore {country}", key=f"walter-country-{key}-{number}", width="stretch",
                             on_click=go_to_place, args=(node,))
            if region:
                cuisine.button(f"Explore {region.name}", key=f"walter-cuisine-{key}-{number}", width="stretch",
                               on_click=go_to_place, args=(region.slug,), help="The food region's dishes and recipes")


def photo_for(row: pd.Series, dish: str) -> tuple[str, str, str] | None:
    """(image, alt text, credit line) for a recipe: its own checked photo, else the reviewed photo of its dish; None
    when there is none. A country's cuisine photo is no longer used for a recipe: it put one picture on every
    recipe of that country (China's, 2026-12-03); only photos confirmed for the recipe or its dish are shown."""
    photo, link, site = row.get("image_url"), row.get("url"), row.get("source")
    ok = row.get("photo_ok")             # False: a logo, an icon or not the dish; missing: no check
    if ok is not None and not pd.isna(ok) and not bool(ok):
        photo = None
    if isinstance(photo, str) and photo.startswith("https://"):
        # The photo comes with the recipe from its website; the credit links there, so anyone can check
        credit = (f"Photo: [{html.escape(str(site or 'the recipe page'))}]({link})"
                  if isinstance(link, str) and link.startswith("http") else "")
        return photo, f"Photo of {dish} from the recipe's page", credit
    if from_commons(row.get("thumb_url")) and from_commons(row.get("file_page")):
        # No photo of its own: a free photo of the dish in general (Wikimedia Commons), said so plainly
        return (row["thumb_url"], f"A photo of {row['dish_label']} in general, not this recipe",
                (f"A photo of {plain(row['dish_label'])} in general, not this recipe. "
                f"[{plain(row['credit'])}]({row['file_page']})"))
    return None


def recipe_photo(place, row: pd.Series, dish: str, shown: set[str] | None = None) -> None:
    """The recipe's photo with its credit, the same on its card and its page. In a list (`shown`: the photos
    already on it), a photo that is already there gives way to the no-photo picture, so one photo (a country's
    cuisine, a dish in general) never repeats down the list (med27-coder, 2026-12-03)."""
    found = photo_for(row, dish)
    if found is not None and shown is not None:
        found = None if found[0] in shown else found
        if found is not None:
            shown.add(found[0])
    if found is not None:
        image, alt, credit = found
        place.image(image, width="stretch", alt=alt)
        if credit:
            place.caption(credit)
    else:
        # No photo at all (or one already shown above): the kitchen's own picture, which says plainly that it is
        # not the dish
        place.markdown(f'<div class="no-photo" role="img" aria-label="No photo of this dish yet">'
                       f'<span class="ico" style="background-image: url({art("no_photo_skillet")})"></span>'
                       'Cooking up a picture...<small>No photo of this dish yet</small></div>', unsafe_allow_html=True)


def nutrition_tab(info: dict) -> None:
    """The Nutrition tab: a table per serving, said plainly when it is an estimate. Facts only, not advice."""
    rows = [(label, f"{value:.0f} {UNITS[label]}") for label, value in info["facts"].items() if value is not None]
    if not rows:
        st.info("This recipe has no nutrition facts in our data.")
        return
    st.markdown("| Per serving | Amount |\n|---|---|\n" + "\n".join(f"| {a} | {b} |" for a, b in rows))
    if info["servings"]:
        st.caption(f"The recipe serves {info['servings']}.")
    if info["listed"]:
        st.caption("From the recipe's own data.")
    else:
        spread = info["range"]
        st.caption("Estimated from the ingredients' names (the recipe gives no amounts), so it is a rough guide"
                   + (f": between about {spread[0]:.0f} and {spread[1]:.0f} kcal." if spread else "."))
    st.caption("General information, not medical or diet advice.")


@st.dialog("About this dish", width="large")
def dish_page(row: pd.Series, dish: str) -> None:
    """The dish on its own page: where it is from, how its time divides, and each step with its time, the pan or
    pot it uses, the method and what goes in (dish_steps.py, from the recipe's own words)."""
    st.subheader(dish.title())
    named = clean_title(row["recipe_name"])
    if named["name_gloss"]:
        st.caption(f"Also called {named['name_gloss']}")
    if str(named["dish_name"]).lower() != str(row["recipe_name"]).lower():   # the checks read the posted title
        st.caption(f"Posted as \"{plain(row['recipe_name'])}\"")
    spoken = say_it(dish)
    if spoken:
        st.caption(say_it_line(spoken) + (f" · {plain(spoken['note'])}" if spoken["note"] else ""))
        if spoken["audio_file"]:   # a recording of a native speaker: plays only when tapped, with its credit
            name = str(spoken["audio_file"]).replace(" ", "_")
            st.audio(f"https://commons.wikimedia.org/wiki/Special:FilePath/{quote(name)}")
            st.caption(f"Recording: {plain(spoken['audio_author'] or 'a Wikimedia Commons contributor')}, "
                       f"{plain(spoken['audio_license'])}, via [Wikimedia Commons]"
                       f"(https://commons.wikimedia.org/wiki/File:{quote(name)})")
    where = row.get("origin_country")
    node = TAX.node_for(where, row.get("origin_region")) if isinstance(where, str) and where != "Unknown" else None
    if node:   # where it sits in the Food Taxonomy, and the branches next to it ("More from Sichuan · Hunan")
        st.caption("From " + " › ".join(n.name for n in TAX.path(node)[1:]))
        nearby = [TAX.nodes[node], *TAX.related(node)][:4]
        for spot, place in zip(st.columns(len(nearby)), nearby):
            spot.button(f"More from {place.name}", key=f"more-from-{place.slug}", width="stretch",
                        on_click=go_to_place, args=(place.slug,))
    elif isinstance(where, str) and where != "Unknown":
        st.caption(f"From {where}")
    dish_family(dish, where)
    st.session_state["walter_dish"] = (row, dish, where)   # Walter, in the page's corner, talks about this dish
    steps = step_breakdown(row.get("instructions"), row.get("ingredient_list"))
    minutes = row.get("minutes")
    total = float(minutes) if minutes is not None and pd.notna(minutes) else None
    split = split_minutes(steps, total)
    prep, cook = as_number(row.get("prep_minutes")), as_number(row.get("cook_minutes"))
    if prep is not None and cook is not None:   # the recipe's own split (Food.com, CC0 Kaggle set): shown as listed
        times = [("Total", split["total"]), ("Prep", prep), ("Cook", cook)]
    else:   # else the split from the times written in its steps
        times = [("Total", split["total"]), ("On the heat", split["on_heat"]), ("Preparation and waiting", split["rest"])]
    known = [(label, value) for label, value in times if value is not None]
    if known:   # only the times the recipe gives; no empty boxes
        st.markdown(" · ".join(f"**{label}:** {value:.0f} min" for label, value in known))
    else:
        st.caption("This recipe doesn't say how long it takes.")
    link = row.get("url")
    own_page = f"[its own page]({link})" if isinstance(link, str) and link.startswith("http") else ""
    info = nutrition_facts(row)
    recipe_tab, food_tab, buy_tab = st.container(key="dish-tabs").tabs(["Recipe", "Nutrition", "Where to buy"])
    with buy_tab:
        where_to_buy(row.get("ingredient_list"), where if isinstance(where, str) else None)
    with recipe_tab:
        picture, _ = st.columns([2, 3])
        recipe_photo(picture, row, dish)
        summary = nutrition_line(info)
        if summary:
            st.caption(summary + " · more in the Nutrition tab")
        ingredients = [i for i in parse_list_string(row.get("ingredient_list")) if str(i).strip()]
        # (a list stored as text, "['a', 'b']", must not be read letter by letter)
        if ingredients:
            st.markdown("**Ingredients**")
            st.markdown("\n".join(f"- {html.escape(str(item))}" for item in ingredients))
            # Amounts are shown only when the recipe's own source gives them; never guessed (DISH_PAGE_PLAN)
            face, note = st.columns([1, 9], vertical_alignment="center")
            walter_face(face, "thinking")
            note.markdown(("**Exact amounts:** on " + own_page + ". " if own_page else
                           "**Exact amounts:** in the recipe's own source. ")
                          + "We show what goes in and never guess how much, so nothing here is made up.")
        st.markdown(f"[Watch it made on YouTube]({video_search_link(dish, where)})")
        methods = methods_of(row.get("instructions"))
        if methods:
            st.write("**Cooking methods:** " + ", ".join(methods))
        tools = cookware(row.get("instructions"))   # named in the recipe's own steps, in order
        if tools:
            st.write("**You'll need:** " + ", ".join(tools))
        if not steps:
            st.info("This recipe has no steps in our data" + (f": {own_page} has them." if own_page else "."))
        for i, step in enumerate(steps, 1):
            details = [str(step["vessel"]).capitalize()] if step["vessel"] else []
            details += [f"{float(str(step['minutes'])):.0f} min"] if step["minutes"] else []
            details += ["on the heat"] if step["on_heat"] else []
            goes_in = ", ".join(str(item) for item in list(step["ingredients"]))  # type: ignore[call-overload]
            st.markdown(f"**{i}.** {html.escape(str(step['text']))}"
                        + (f"  \n<small>{html.escape(' · '.join(details))}{' · in: ' + html.escape(goes_in) if goes_in else ''}</small>"
                           if details or goes_in else ""), unsafe_allow_html=True)
        if steps:
            st.caption("Times are the ones written in the steps; a step without one is not counted.")
        safe = cautions(row.get("recipe_name"), ingredients)   # the back end's words (doneness.py), shown as given
        if safe:
            with st.container(border=True, key="cooking-safely"):
                st.markdown("**Cooking safely**")
                st.markdown("\n".join(f"- {html.escape(c.text)}" for c in safe))
                st.caption(f"{THERMOMETER} Source: [FDA, Safe Food Handling]({FDA_URL}).")
    with food_tab:
        nutrition_tab(info)


def stats(place, calories: float, protein: float, minutes: float | None, estimate: float | None = None) -> None:
    """A recipe's calories, protein and time, each with its pixel icon. Without its own time, the estimate from
    similar recipes (cooking_time.py) shows as "about ... min, estimated"; with neither, no time chip."""
    chips = [("icon_flame", f"{calories:.0f}", "kcal"), ("icon_protein", f"{protein:.0f} g", "protein")]
    if minutes is not None and pd.notna(minutes):
        chips.append(("icon_timer", f"{minutes:.0f}", "minutes"))
    elif estimate is not None and pd.notna(estimate):          # over 4 hours an estimate is no better than this
        chips.append(("icon_timer", "several", "hours, estimated") if estimate > 240
                     else ("icon_timer", f"about {estimate:.0f}", "min, estimated"))
    place.markdown('<div class="stats">' + "".join(
        f'<div class="stat"><span class="ico" style="background-image: url({art(icon)})"></span>'
        f'{value} <small>{label}</small></div>' for icon, value, label in chips) + "</div>", unsafe_allow_html=True)


def badge(place, icon: str, text: str, kind: str = "safe") -> None:
    """A small pixel badge: an icon and the back end's words (never the icon alone: the words carry the meaning)."""
    place.markdown(f'<div class="badge badge-{kind}"><span class="ico" style="background-image: url({art(icon)})">'
                   f'</span><span>{html.escape(text)}</span></div>', unsafe_allow_html=True)


def pref_text(value: object) -> str:
    """A kitchen setting as the page address keeps it: True/False as "1"/"0", anything else as its text."""
    return ("1" if value else "0") if isinstance(value, bool) else str(value)


def sign(severity: str) -> str:
    """A severity's pixel sign (stop sign, warning diamond, caution triangle, information circle, green circle),
    inline in Markdown shown with unsafe_allow_html; its words go in alt and title, and always next to it."""
    words = (f"{SEVERITY_NAMES[severity]}: {SEVERITIES[severity][1]}" if severity in SEVERITIES
             else "No issue found")
    return f'<img class="sign" src="{art("sign_" + severity)}" alt="{html.escape(words)}" title="{html.escape(words)}">'


def rule_label(rule_id: str) -> str:
    """A profile rule as the sidebar lists it: its name, and what it checks when that is not obvious."""
    rule = RULES[rule_id]
    return f"{rule.label} ({rule.note})" if rule.note else rule.label


CHECK_EXAMPLE = """Ingredients
- 2 chicken breasts
- 2 tbsp satay sauce
- 1 tbsp teriyaki sauce
- 2 cloves garlic
- 1 cup jasmine rice

Instructions
Cook the rice. Grill the chicken with the sauces and serve on the rice."""   # Check my recipe's example: one conflict for peanuts, one label to check


# ---------- The Food Taxonomy: one tree of where food comes from (everflavor.taxonomy), for search, map and Walter ----------
# (TAX is loaded with the kitchens, above)
def go_to_place(slug: str) -> None:
    """A "More from ..." button: open that branch of the Food Taxonomy in the search (the place pickers are cleared,
    so only one place is asked for)."""
    world_reset(*WORLD_KEYS)
    st.session_state["explore"] = None if slug == "world" else slug
    country = TAX.ancestor(slug, "country")
    node = TAX.nodes[slug]
    if node.level == "country":
        st.session_state["search"] = node.name
    elif country and node.name in data_regions():
        st.session_state["search"] = f"{node.name} ({country.name})"
    else:
        st.session_state["search"] = None
    st.session_state["explore-from-search"] = st.session_state["search"] is not None


@st.cache_data(show_spinner=False)
def data_regions() -> set[str]:
    return set(load_recipes()["origin_region"].dropna().unique())


# ---------- The Food Discovery Map's data (everflavor.places decides every claim and its words; the page shows them) ----------
MAP_CREDIT = "© OpenStreetMap contributors (ODbL), map © OpenFreeMap."
LEVEL_MARKS = {"verified": "✓ Verified", "likely": "◐ Likely", "unknown": "? Unknown"}   # a sign and a word, not colour alone


@st.cache_data(show_spinner=False)
def map_data() -> pd.DataFrame:
    """The places from notebook 03 (OpenStreetMap rows only), or an empty table when the file is not there."""
    for path in (DATA / "places.parquet", ROOT / "data" / "processed" / "places.parquet"):
        if path.exists():
            places = pd.read_parquet(path)
            places = places[places["source"].eq("osm")] if "source" in places else places
            for column in ("osm_kind", "address", "phone", "postcode", "website", "opening_hours", "name_hint"):
                if column not in places:   # a table from before the Greater Houston update
                    places[column] = ""
            if "cuisine" not in places:
                places["cuisine"] = [[] for _ in range(len(places))]
            return places.reset_index(drop=True)
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def stores_for(ingredients: tuple[str, ...], country: str | None) -> dict:
    """find_stores_for, kept between reruns of the same dish page."""
    return find_stores_for(ingredients, country, map_data(), specialty_table(), n=6)


@st.cache_data(show_spinner=False)
def specialty_table() -> pd.DataFrame:
    return load_specialty_ingredients()


@st.cache_data(show_spinner=False)
def place_evidence() -> dict:
    return load_place_evidence()


MAP_KINDS = {"Grocers": "grocery", "Restaurants": "restaurant", "Butchers": "butcher", "Seafood": "seafood",
             "Bakeries": "bakery", "Spice shops": "spices", "Markets": "marketplace",
             "Convenience stores": "convenience"}
MAP_COLORS = {"grocery": [69, 117, 54], "restaurant": [217, 72, 59], "butcher": [139, 69, 19],
              "seafood": [30, 110, 170], "bakery": [214, 150, 40], "spices": [150, 60, 140],
              "marketplace": [20, 140, 120], "convenience": [130, 130, 130]}


@st.cache_data(show_spinner=False)
def map_cuisines() -> list[str]:
    """The cuisines the places name (OpenStreetMap tags and name hints), the app's own countries' words first."""
    places = map_data()
    words = places["cuisine"].explode().dropna().astype(str).map(cuisine_name).str.lower()
    counts = pd.concat([words, places["name_hint"].replace("", pd.NA).dropna()]).value_counts()
    ours = [w for w in COUNTRY_CUISINES.values() if w in counts.index]
    rest = [w for w in counts.index if w not in ours and counts[w] >= 3 and ";" not in w]
    return ours + sorted(rest)


@st.cache_data(show_spinner=False)
def map_rows(kinds: tuple[str, ...], cuisine: str | None, diet: str | None, level: str) -> pd.DataFrame:
    """The places to draw, with their words decided in the back end (everflavor.places.map_places)."""
    return map_places(map_data(), kinds, cuisine=cuisine, diet=diet, level=level, evidence=place_evidence())


def website_url(url: object) -> str:
    """A place's own website, only when it is a plain http(s) address (OpenStreetMap text); else ""."""
    if isinstance(url, str) and re.fullmatch(r"https?://[^\s()<>\[\]]+", url.strip()):
        return url.strip()
    return ""


def site_link(place: dict) -> str:
    """ · [Website](...) for a store or restaurant row with a plain http(s) site (opens their own page); else ""."""
    url = website_url(place.get("website"))
    return f" · [Website]({url})" if url else ""


def place_card(place, facts: dict) -> None:
    """One place's card: what it is, its food focus and its diets, each claim with its level and reason."""
    place.markdown(f"**{plain(facts['name'])}** · {plain(str(facts['kind']).capitalize())}")
    for item in facts["indicators"]:
        place.markdown(f"- {plain(item['text'])} *({plain(item['source'])})*")
    if facts["diet"]:
        for item in facts["diet"]:
            place.markdown(f"- **{LEVEL_MARKS[item['level']]}:** {item['label']}. {plain(item['reason'])}.")
    else:
        place.markdown(f"- **{LEVEL_MARKS['unknown']}:** {UNKNOWN_LABEL}.")
    place.caption(" · ".join([plain(facts["hours"])] + ([plain(facts["phone"])] if facts["phone"] else [])))
    if facts["address"]:   # in a code box: its copy button puts the address on the clipboard for any maps app
        place.caption("Address (use the copy button, then paste it into your maps app)")
        place.code(str(facts["address"]), language=None, wrap_lines=True)
    if facts.get("map_url"):   # the place's pin on OpenStreetMap, with directions there (opens in a new tab)
        place.link_button("Open in maps", str(facts["map_url"]), icon=":material/map:",
                          help="OpenStreetMap, with a pin on this place. Only the place's location is in the link.")
    url = website_url(facts.get("website"))
    if url:   # their own site, to check menus, hours and certificates for yourself (opens in a new tab)
        place.link_button("Visit their website", url, icon=":material/open_in_new:",
                          help="From OpenStreetMap; we have not checked this site.")
    report = f" [Report a mistake]({facts['osm_url']}) (OpenStreetMap)." if facts.get("osm_url") else ""
    place.caption(facts["note"] + report)


def where_to_buy(ingredient_list: object, country: str | None) -> None:
    """The dish page's "Where to buy": the specialty ingredients to look for (sourced notes), then the stores whose
    own cuisine or name says they likely carry that food, and where to eat it. The back end picks and words them."""
    places = map_data()
    found = stores_for(tuple(map(str, parse_list_string(ingredient_list))), country)
    if found["look_for"]:
        st.markdown("**Look for**")
        for item in found["look_for"]:
            pending = "" if item["reviewed"] else " *(note awaiting the team's review)*"
            st.markdown(f"- **{item['ingredient']}**: {item['note']} [Source]({item['source']}), "
                        f"{item['licence']}.{pending}")
    else:
        st.caption("Nothing on our list of specialty ingredients: a large supermarket may carry what this dish needs.")
    if places.empty:
        st.info("The store list needs the places from notebook 03 (data/processed/places.parquet).")
        return
    st.markdown("**Stores in Greater Houston**")
    if not found["stores"]:
        st.caption("No store in our data says it focuses on this food. Try a large supermarket.")
    for store in found["stores"]:
        where = f" · {plain(store['address'])}" if store["address"] else ""
        st.markdown(f"- **{plain(store['name'])}**: {store['why']}{where}{site_link(store)}")
    if found["eat"]:
        st.markdown("**Where to eat it**")
        for spot in found["eat"]:
            st.markdown(f"- **{plain(spot['name'])}**: {spot['why']}{site_link(spot)}")
    st.caption(f"{found['note']} The Map tab shows them all. {MAP_CREDIT}")


# ---------- The profile: the sidebar's fields, the first-visit setup and the summary above the results ----------
PROFILE_DEFAULTS = {"avoid": [], "skip": [], "diets": [], "vegetarian": False, "vegan": False, "calories": 600}
ALLERGY_HELP = ("Allergies and what your body can't take. Checked for hidden sources too (Worcestershire sauce has "
                "fish), with a warning that says why.")
SKIP_HELP = ("Anything else you don't eat, for any reason. Matched by its name in the ingredients (mushroom also "
             "finds mushrooms); not a safety check: for an allergy, use Allergies.")


@st.cache_data(show_spinner=False)
def food_choices() -> list[str]:
    """Every ingredient the recipes use, most common first: the choices for "Foods I don't eat"
    (everflavor.preferences, the back end; anything else can be typed in)."""
    return common_ingredients(load_recipes())


def tidy_foods(key: str) -> None:
    """Typing "mushroom" and pressing Enter picks every mushroom choice; "mushroom" alone already covers them."""
    st.session_state[key] = list(simplest(st.session_state.get(key) or []))


def food_tabs(avoid_key: str, skip_key: str, avoid_default: list | None = None,
              skip_default: list | None = None) -> None:
    """"I can't eat" in two tabs: allergies (the safety check) and foods the user simply doesn't eat."""
    allergies, foods = st.container(key=f"food-tabs-{avoid_key}").tabs(["Allergies", "Foods I don't eat"])
    allergy_pick(allergies, avoid_key, avoid_default)
    skip_pick(foods, skip_key, skip_default)


def allergy_pick(place: Any, key: str, default: list | None = None) -> None:
    """The allergy list (the safety check). default=None is Streamlit's own default, so a list set earlier in
    session state is kept."""
    place.multiselect("Allergies", sorted(FLAG_RULES), default=default, format_func=nice, key=key,
                      help=ALLERGY_HELP, label_visibility="collapsed", placeholder="Peanuts, shellfish, pork...")
    place.caption("A safety check: hidden sources too (Worcestershire sauce has fish).")


def skip_pick(place: Any, key: str, default: list | None = None) -> None:
    """Foods the person just doesn't eat: matched by name, never part of the safety verdict."""
    place.multiselect("Foods I don't eat", food_choices(), default=default, key=key, help=SKIP_HELP,
                      accept_new_options=True, on_change=tidy_foods, args=(key,),
                      label_visibility="collapsed", placeholder="Mushrooms, olives, cilantro... (type any food)",
                      max_selections=200)
    place.caption("Left out by name only, not a safety check. For an allergy, use Allergies.")
EATING = ["I eat meat", "Vegetarian", "Vegan"]


def save_setup() -> None:
    """The setup's answers become the sidebar's profile (a callback: it runs before the page draws its fields)."""
    eating = st.session_state["setup-eating"]
    st.session_state.update(avoid=st.session_state["setup-avoid"], skip=st.session_state["setup-skip"],
                            diets=st.session_state["setup-diets"],
                            vegetarian=eating == "Vegetarian", vegan=eating == "Vegan",
                            calories=st.session_state["setup-calories"], onboarded=True)
    st.session_state["profile-resplit"] = True   # the sidebar's seven groups refill from these answers


# Each diet's rule and the profile group it shows in (everflavor.restrictions): religious and ethical diets are picked
# as diets; a medical or personal one is picked as a rule of its group, so nothing is offered twice
DIET_RULES = {diet: next(((rid, rule.category) for rid, rule in RULES.items()
                          if rule.kind == "diet" and rule.targets == (diet,)), (None, "religious"))
              for diet in DIET_PROFILES}
DIETS_BY_CATEGORY = {category: sorted(d for d, (_rid, cat) in DIET_RULES.items() if cat == category)
                     for category in ("religious", "ethical")}


def profile_groups() -> None:
    """Fill the seven groups from the diet list (the first-visit setup or an older profile wrote "diets")."""
    if not st.session_state.pop("profile-resplit", False) and "diets-religious" in st.session_state:
        return
    diets = list(st.session_state.get("diets", []))
    for category, offered in DIETS_BY_CATEGORY.items():
        st.session_state[f"diets-{category}"] = [d for d in diets if d in offered]
    for diet in diets:
        rid, category = DIET_RULES.get(diet, (None, ""))
        if rid and category not in DIETS_BY_CATEGORY:
            picked = list(st.session_state.get(f"rules-{category}", []))
            st.session_state[f"rules-{category}"] = picked + [rid] * (rid not in picked)


def skip_setup() -> None:
    st.session_state["onboarded"] = True


@st.dialog("Set up your profile", width="large", on_dismiss=skip_setup)
def setup_profile() -> None:
    """Three questions on the first visit (and from "Edit profile"), so every result is checked from the start.
    They fill the same profile as the sidebar; nothing is saved after the page closes."""
    st.markdown("Three quick questions, and every recipe is checked for you. Change them any time under "
                "**Your profile**.")
    state = st.session_state
    st.markdown("**1. What can't you eat?**")
    food_tabs("setup-avoid", "setup-skip", list(state.get("avoid", [])), list(state.get("skip", [])))
    st.markdown("**2. Do you follow a diet?**")
    st.multiselect("I follow", sorted(DIET_PROFILES), default=state.get("diets", []), format_func=nice_diet,
                   key="setup-diets", label_visibility="collapsed", placeholder="Halal-friendly, kosher-friendly... (optional)")
    st.radio("Meat", EATING, horizontal=True, key="setup-eating", label_visibility="collapsed",
             index=2 if state.get("vegan") else 1 if state.get("vegetarian") else 0)
    st.markdown("**3. About how many calories per meal?**")
    st.slider("Calories per meal", 200, 1500, int(state.get("calories", 600)), 50, key="setup-calories",
              label_visibility="collapsed")
    save, skip = st.columns(2)
    if save.button("Save and find recipes", type="primary", on_click=save_setup, width="stretch"):
        st.rerun()
    if skip.button("Skip for now", on_click=skip_setup, width="stretch", type="secondary"):
        st.rerun()
    st.caption("Not medical advice: the checks read ingredient names. Nothing you enter is sent to us.")


# ---------- Walter's setup: how he tells his stories, with an example of each (first visit and Settings) ----------
WALTER_STYLES = {
    "Balanced": "A bit of everything, one fact at a time.",
    "Fun Food Explorer": "Leads with stories and fun facts, two at a time.",
    "Chef Expert": "Leads with history, three facts, and the deep reading links.",
    "Ingredient Guide": "Leads with what's in the dish.",
    "Personal Concierge": "Leads with what to try next.",
    "Food Enthusiast": "Stories and history, three facts, and the deep reading links.",
}
EXAMPLE_DISH = ("Taco", "Mexico")   # every example comes from Walter's real, sourced notes on this dish


def walter_example(tone: str, style: str) -> str:
    """How Walter would answer "tell me a fun fact" about the example dish, in this tone and style (HTML-safe)."""
    notes = walter_notes()
    entry = notes.find(*EXAMPLE_DISH) if notes else None
    if not entry:
        return ""
    reply = waiter.ask("", waiter.Context(dish=entry, dish_name=EXAMPLE_DISH[0]), style, skill="fun_fact",
                       tone_name=tone)
    lines = [line if len(line) < 240 else line[:236].rsplit(" ", 1)[0] + "..." for line in reply.text.splitlines()]
    words = "<br>".join(html.escape(line) for line in lines[:3])
    return (f"<i>{html.escape(reply.lead)}</i> " if reply.lead else "") + words


def save_walter() -> None:
    """The setup's picks become Walter's settings (the same ones as in Settings and on his panel)."""
    state = st.session_state
    state["prefs"]["tone"] = state["set_tone"] = state["walter_tone"] = state["walter-setup-tone"]
    state["prefs"]["walter"] = state["set_walter"] = state["walter-setup-style"]
    state["prefs"]["waiter"] = state["set_waiter"] = state["walter-setup-waiter"]
    state.update(tone_picked=True, walter_onboarded=True)


def skip_walter() -> None:
    st.session_state["walter_onboarded"] = True


@st.dialog("Meet your waiter", width="large", on_dismiss=skip_walter)
def setup_walter() -> None:
    """After the profile on the first visit (and from Settings or his bubble): how Walter tells his stories, with a
    live example of each choice from his real notes."""
    st.markdown("**1. Who would you like as your waiter?**")
    who = st.radio("Your waiter", list(waiter.WAITERS), index=list(waiter.WAITERS).index(WAITER), horizontal=True,
                   key="walter-setup-waiter", label_visibility="collapsed")
    face, words = st.columns([1, 3], vertical_alignment="center")
    walter_face(face, who=str(who), half=True)
    words.markdown(f"**Hi, I'm {who}, your waiter.** Open a dish, then tap me in the corner, and I'll tell you "
                   "where it comes from and the story behind it. How should I tell it? You can change this any "
                   "time in **Settings**.")
    st.markdown("**2. How should I tell my stories?**")
    tones = list(waiter.TONES)
    tone = st.radio("How your waiter tells stories", tones, index=tones.index(PREFS["tone"]), key="walter-setup-tone",
                    captions=[waiter.TONES[t].blurb for t in tones], label_visibility="collapsed")
    st.markdown("**3. What should I talk about first?**")
    styles = list(waiter.PRESETS)
    style = st.radio("What your waiter leads with", styles, index=styles.index(PREFS["walter"]), key="walter-setup-style",
                     captions=[WALTER_STYLES.get(s, "") for s in styles], label_visibility="collapsed")
    example = walter_example(str(tone), str(style))
    if example:
        st.markdown(f'<div class="walter-example"><b>How that sounds, about tacos:</b><br>{example}</div>',
                    unsafe_allow_html=True)
        st.caption(f"{who}'s facts always come from the sources (Wikipedia and Wikidata); the tone changes which "
                   "ones are picked and how they are laid out.")
    save, skip = st.columns(2)
    if save.button("Save", type="primary", on_click=save_walter, width="stretch"):
        st.rerun()
    if skip.button("Keep the defaults", on_click=skip_walter, width="stretch", type="secondary"):
        st.rerun()


# ---------- Finding: the filters, the order and how many ideas at a time ----------
QUICK_LABELS = {"time": "Under 30 min", "protein": "High protein (25 g+)"}
QUICK_FILTERS = list(QUICK_LABELS.values())
SORTS = {"Closest to my calories": "calories", "Quickest": "quickest", "Most protein": "protein"}
PAGE, MAX_IDEAS = 5, 30   # ideas per "Find" and per "Show more"; at most this many in all


def drop_filter(kind: str) -> None:
    st.session_state["filters"] = [f for f in st.session_state.get("filters") or [] if f != QUICK_LABELS[kind]]


def choice_label(block: dict) -> str:
    """One of the profile's choices in plain words (diets as "...-friendly ingredients", never the diet itself)."""
    kind, choice = block["kind"], str(block["choice"])
    if kind == "avoid":
        return "Vegan" if choice == "vegan" else f"No {nice(choice).lower()}"
    if kind == "diet":
        return f"{nice(choice)}-friendly ingredients" if choice.endswith("_friendly") else nice(choice)
    return kind.capitalize()


# ---------- The Check tab's words: the back end's report in plain language (no rule names or codes) ----------
def where_found(line_: str) -> str:
    """'3 tbsp satay sauce' -> '**3 tbsp satay sauce**'; '(dish name) Thai peanut bowl' -> 'The dish's name, ...'."""
    if line_.startswith("(dish name) "):
        return f"The dish's name, **{plain(line_.removeprefix('(dish name) '))}**,"
    if line_.startswith("(steps) "):
        return f"The steps, \"{plain(line_.removeprefix('(steps) '))}\","
    if line_.startswith("(how it's made) "):
        what = line_.removeprefix("(how it's made) ").capitalize()
        return f"**{plain(what)}**:"
    return f"**{plain(line_)}**"


@st.cache_resource
def usda_data() -> tuple[pd.DataFrame, dict] | None:
    """Notebook 01's USDA table and household weights, for the pasted recipe's estimate (None when not here)."""
    table, folder = DATA / "usda_ingredient_nutrition.csv", ROOT / "data" / "raw" / "usda_fdc"
    saved = DATA / "usda_portions.json"   # the demo data's copy of the household weights (scripts/demo_extras.py)
    if not table.exists():
        return None
    # The saved copy first: parsing the SR Legacy zip costs about 830 MB of memory for a 1 MB table (hosting
    # measurement, 2026-11-30); SR Legacy is a frozen 2018 release, so the copy, made once, never goes stale
    if not saved.exists() and any(folder.glob("*sr_legacy*")):
        weights = usda_portions(folder)
        saved.write_text(json.dumps({str(k): v for k, v in weights.items()}), encoding="utf-8")
        return pd.read_csv(table), weights
    if saved.exists():
        weights = json.loads(saved.read_text(encoding="utf-8"))
        return pd.read_csv(table), {int(fdc): dict(units) for fdc, units in weights.items()}
    return None


def pasted_nutrition(lines: list[str], servings: int) -> dict | None:
    """Calories, carbs, protein and sodium of pasted lines (calories.nutrition_estimate), or None."""
    data = usda_data()
    return nutrition_estimate(lines, servings or None, data[0], data[1]) if data else None


def main_finding(levels: dict) -> str:
    """Walter's one sentence on the check: the most serious finding, the surest first, in the back end's words
    ("1 tbsp satay sauce (Peanuts): its main ingredient is ground roasted peanuts.")."""
    order = [c.value for c in Confidence]
    rows = [(row, conf) for conf, group in levels["by_confidence"].items() for row in group]
    rows += [(row, "verified") for row in levels["preparation"]]
    if not rows:
        return ""
    row, _ = min(rows, key=lambda pair: (list(SEVERITIES).index(pair[0]["severity"]), order.index(pair[1])))
    what = re.sub(r"^\((dish name|steps|how it's made)\) ", "", row["line"])
    note = next((n for n in row["notes"] if n), "")
    return f"{what} ({', '.join(row['rules'])})" + (f": {note}." if note else ".")


def rule_words(rule: str) -> str:
    """A rule the line breaks: 'contains_peanut' -> 'has peanut', 'vegan' -> 'is not vegan',
    'halal_friendly' -> 'is not halal-friendly'."""
    if rule.startswith("contains_"):
        return f"has {nice(rule).lower()}"
    if rule in ("vegan", "vegetarian"):
        return f"is not {rule}"
    return f"is not {nice_diet(rule).lower()}"


def because(line_: str, matched: object) -> str:
    """The word that broke the rule, only when it is not plain to see in the line (a hidden or translated
    ingredient): ' (we found "anchovy")'; '' when the line already shows it."""
    words = [str(w) for w in (matched if isinstance(matched, list | tuple | set) else [matched])]
    hidden = [w for w in words if w.lower() not in line_.lower()]
    return f" (we found \"{plain(hidden)}\")" if hidden else ""


def checked_words(rule: str) -> str:
    """What was checked: 'contains_peanut' -> 'peanut', 'halal_friendly' -> 'halal-friendly ingredients'."""
    if rule.startswith("contains_"):
        return nice(rule).lower()
    return f"{nice_diet(rule).lower()} ingredients" if rule.endswith("_friendly") else nice_diet(rule).lower()


# ---------- My Cookbook (saved recipes): kept in this browser (beta), with a file to keep or move them ----------
# A tiny custom component reads and writes one "everflavor" key in the browser's local storage. Nothing is sent to
# us; what comes back is checked by everflavor.saved_recipes.decode (anyone can edit their own storage).
STORE_KEY = "browser-store"
_BROWSER_STORE = st.components.v2.component(
    "everflavor_browser_store",
    html="<span></span>",
    js="""
export default function (component) {
  const { data, setStateValue } = component
  let store = null
  try { store = window.localStorage } catch (e) { store = null }
  const action = data ? data.action : "read"
  if (action === "read") {
    let text = ""
    try { text = (store && store.getItem("everflavor")) || "" } catch (e) { text = "" }
    setStateValue("stored", text)
  } else if (store && action === "write") {
    try { store.setItem("everflavor", data.text) } catch (e) { /* full or blocked: nothing kept */ }
  } else if (store && action === "clear") {
    try { store.removeItem("everflavor") } catch (e) { /* blocked */ }
  }
}
""",
)


def browser_store(action: str, text: str = "") -> None:
    """Read the saved recipes from this browser ("read"), keep them ("write") or forget them ("clear")."""
    _BROWSER_STORE(key=STORE_KEY, data={"action": action, "text": text}, default={"stored": None},
                   on_stored_change=lambda: None, height=0)


def md_text(text: str) -> str:
    """Text shown literally in st.markdown: every Markdown and Streamlit markup character backslash-escaped, so
    "[Click](http://...)", "**", ":red[...]" or "$x$" from an untrusted backup stay plain text."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!<>|~:$&])", r"\\\1", text)


def toggle_saved(recipe_id: str, entry: dict) -> None:
    saved = st.session_state.setdefault("saved", {})
    if recipe_id in saved:
        del saved[recipe_id]
    else:
        saved[recipe_id] = entry


def saved_text(saved: dict) -> str:
    """The saved recipes as a plain text file: name, where from, the numbers, the ingredients and the link."""
    parts = ["My EverFlavor recipes (checked for the profile I had when I saved them; not medical advice)\n"]
    for entry in saved.values():
        parts.append(f"\n{entry['name']}\n" + "\n".join(f"  {line_}" for line_ in entry["lines"]))
    return "\n".join(parts) + "\n"


# ---------- Page setup ----------
CHEF_ICON = ART / "chef_happy.png"
st.set_page_config(page_title="EverFlavor Kitchen (beta)", page_icon=str(CHEF_ICON) if CHEF_ICON.exists() else None,
                   layout="wide")
HOURS = ["Morning", "Afternoon", "Evening", "Night"]
# The kitchen settings survive a refresh: they live in the page address (?theme=Mexican&hour=Night), never on a
# server. They are kept in st.session_state["prefs"], not in the widgets' own state: Streamlit can drop or reset a
# widget's state between reruns (the time of day once jumped back to Morning), the prefs never change by themselves.
SETTING_CHOICES = {"theme": list(THEMES), "hour": HOURS, "cook": ["Man", "Woman"], "walter": list(waiter.PRESETS),
                   "tone": list(waiter.TONES), "waiter": list(waiter.WAITERS)}
SETTING_DEFAULTS = {"theme": "Classic", "hour": "Afternoon", "cook": "Man", "use_clock": False, "follow_cuisine": True,
                    "walter": "Balanced", "tone": waiter.DEFAULT_TONE, "retell": False,
                    "waiter": waiter.DEFAULT_WAITER}
if "prefs" not in st.session_state:
    prefs = dict(SETTING_DEFAULTS)
    st.session_state["tone_from_url"] = tuple(st.query_params)   # a returning visitor already picked a tone
    for name, value in st.query_params.items():
        if name in SETTING_CHOICES and value in SETTING_CHOICES[name]:
            prefs[name] = value
        elif name in ("use_clock", "follow_cuisine") and value in ("0", "1"):
            prefs[name] = value == "1"
    st.session_state["prefs"] = prefs
PREFS = st.session_state["prefs"]
for _name, _value in SETTING_DEFAULTS.items():   # a setting added since this session began
    PREFS.setdefault(_name, _value)
WAITER = PREFS["waiter"]            # Walter or Nathalie (Settings > Your waiter): name and pictures
WAITER_ART = WAITER.lower()         # design/pixel-art/assets/<walter|nathalie>_<mood>.png


def keep_pref(name: str) -> None:
    """A Settings widget changed: keep its value in the prefs (picking a kitchen also stops following the cuisine,
    which otherwise silently kept the cuisine's kitchen on screen: the "it fights me" bug, 2026-10-29)."""
    PREFS[name] = st.session_state[f"set_{name}"]
    if name == "theme":
        PREFS["follow_cuisine"] = False
    if name == "tone":
        st.session_state["tone_picked"] = True


def pick_tone() -> None:
    """Walter's tone chips changed: the same setting as Settings (a click on the picked chip keeps it)."""
    if st.session_state.get("walter_tone"):
        PREFS["tone"] = st.session_state["walter_tone"]
    st.session_state["tone_picked"] = True


theme_name = PREFS["theme"]
if PREFS["follow_cuisine"]:
    searched_country = read_search(st.session_state.get("search"))[0]
    if searched_country:
        theme_name = COUNTRY_KITCHENS.get(searched_country, "Classic")
    elif st.session_state.get("cuisine") in CUISINE_KITCHENS:
        theme_name = CUISINE_KITCHENS[st.session_state["cuisine"]]
CHEF = THEMES[theme_name].get("chef", DEFAULT_CHEF)   # which chef stands in this kitchen (chef_says)
if PREFS["cook"] == "Woman" and CHEF.startswith("ref_"):   # the regions with a woman cook
    CHEF += "woman_"
# The kitchen's time of day: the visitor's clock only once they allow it (Settings), otherwise the hour they pick
hour = "auto" if PREFS["use_clock"] else PREFS["hour"].lower()
page_colors = dict(THEMES[theme_name], chef=CHEF)
if theme_name == "Classic" and hour == "night":       # (with the clock, the page keeps its day colors)
    page_colors.update(NIGHT_COLORS)
st.markdown(style(page_colors), unsafe_allow_html=True)
kitchen_scene(THEMES[theme_name]["scene"], hour)
heading, corner = st.columns([3, 2], vertical_alignment="center")
heading.title("EverFlavor Kitchen :orange-badge[Beta]")
TRUST = [("icon_check", "Free, no sign-up"), ("icon_safe", "Nothing you enter is sent to us"),
         ("icon_alert", "Not medical advice")]


@st.cache_data(show_spinner=False)
def dishes_in_app() -> int:
    """How many dishes the app works with now: the dish entries of the knowledge notebook that Walter and the Food
    Graph load (foods and drinks left out). Counted from the file, so it follows every data run."""
    path = ROOT / "data" / "knowledge" / "dishes.jsonl"
    if not path.exists():
        return 0
    with path.open(encoding="utf-8") as f:
        return sum(1 for line in f if '"kind": "dish"' in line)



@st.cache_data(show_spinner=False)
def world_coverage() -> dict:
    """Breadth and depth of the atlas (review item 21, med27-coder, 2026-11-25): UN member states with a dish (the
    headline), and world culinary coverage, the weighted depth score over the countries and territories counted
    (100,000 people or more). Read from the coverage report, so it follows every data run; {} when it is missing."""
    path = ROOT / "data" / "knowledge" / "atlas" / "culinary_coverage.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    un, world = data.get("un_states", {}), data.get("world", {})
    if not un.get("members") or "coverage" not in world:
        return {}
    return {"members": un["members"], "with_a_dish": un["members_with_a_dish"], "depth": world["coverage"],
            "places": world["countries"], "places_with_a_dish": world["with_a_dish"]}


@st.cache_data(show_spinner=False)
def recipes_in_app() -> tuple[int, int]:
    """(recipes, countries) in the recipe data this app runs on (DATA: the full data or the shared data in git), plus
    the Wikibooks recipes. Counted from the files, so it follows every data run; (0, 0) when nothing is there."""
    import pyarrow.parquet as pq
    recipes, countries = 0, set()
    for name in RECIPE_FILES:
        path = DATA / name
        if path.exists():
            recipes += pq.ParquetFile(path).metadata.num_rows
            if "origin_country" in pq.read_schema(path).names:
                countries |= set(pd.read_parquet(path, columns=["origin_country"])["origin_country"].dropna())
    wikibooks = ROOT / "data" / "knowledge" / "wikibooks_recipes.jsonl"
    if wikibooks.exists():
        with wikibooks.open(encoding="utf-8") as f:
            recipes += sum(1 for line in f if line.strip())
    return recipes, len(countries - {"Unknown"})


ACCOUNT_PERKS = ("Your saved recipes on every device, not only this browser", "Favorites and your own recipe collections",
                 "Your profile (foods to avoid, diet, calories) loaded when you sign in", "Recipe history and sharing")
GUEST_CAN = ("Browse and search every recipe, checked against your profile", "Explore countries and their dishes",
             "Check your own recipe line by line", "Ask Walter about a dish",
             "Save recipes in this browser (they stay on this device)")


@st.dialog("Accounts are coming after the beta")
def accounts_soon(action: str) -> None:
    """Sign In and Sign Up on the landing: guest-first for the beta (med27-coder, 2026-12-03). No account system
    exists yet, so nothing is asked for or stored; this says what accounts will unlock and lets the visitor go on."""
    st.markdown(f"**{action} is not open yet.** EverFlavor is in beta, and accounts come later, so nothing you "
                "enter is stored by us. You can use everything below right now as a guest, no account needed.")
    st.markdown("**As a guest you can:**\n" + "".join(f"\n- {item}" for item in GUEST_CAN))
    st.markdown("**An account will add:**\n" + "".join(f"\n- {item}" for item in ACCOUNT_PERKS))
    if st.button("Continue as guest", type="primary", key=f"guest-from-{action}"):
        st.session_state["started"] = True
        st.rerun()


def landing() -> None:
    """What people see first (docs/plans/LANDING_PAGE.md, option A): the promise, one button into the app, how it
    works and how we check, drawn before the recipes load. The chef's "catch" is a fixed, reviewed fact from the
    hidden-allergen review, not a safety verdict; the app's rules make every decision."""
    st.markdown('<p class="tagline">Allergies, religious and ethical diets, calorie goals: tell the chef once, and '
                'every recipe is checked for you.</p>', unsafe_allow_html=True)
    with st.container(key="landing-start"):
        # Three ways in, guest first: people explore before any account is asked for (guest-first, 2026-12-03)
        st.markdown("**Welcome to EverFlavor.** Explore the world's recipes, dishes and food history, checked for "
                    "what you can eat. No account needed.")
        guest, sign_in, sign_up = st.columns([2, 1, 1])
        guest.button("Continue as guest", type="primary", key="start", on_click=st.session_state.update,
                     kwargs={"started": True}, width="stretch")
        if sign_in.button("Sign in", key="sign-in", width="stretch"):
            accounts_soon("Sign in")
        if sign_up.button("Sign up", key="sign-up", width="stretch"):
            accounts_soon("Sign up")
        st.markdown('<div class="trust">' + "".join(
            f'<span class="chip"><span class="ico" style="background-image: url({art(icon)})"></span>{text}</span>'
            for icon, text in TRUST) + "</div>", unsafe_allow_html=True)
    chef_says(st.container(), "happy", f"{greeting(theme_name)} Did you know satay sauce is usually made with "
                                        "peanuts? Paste any recipe and I'll check it.")
    # On the app's cream panel, like the tabs, so the text never sits on the busy kitchen
    st.markdown('<style>.st-key-landing-panel, .st-key-landing-start { background: var(--panel); border: 3px solid var(--border);'
                ' box-shadow: var(--shadow-1); padding: var(--space-4) var(--space-5); } .st-key-landing-panel * { pointer-events: auto; }</style>',
                unsafe_allow_html=True)
    with st.container(key="landing-panel"):
        st.subheader("How it works")
        for col, (title, text) in zip(st.columns(3), [
            ("1. Tell the chef", ("Pick what you can't eat, the diet you follow and your calories per meal. It takes a "
                                 "few taps.")),
            ("2. We check every ingredient", ("Each recipe is checked for allergens, hidden ones too (Worcestershire "
                                             "sauce has fish), and for your diet's rules.")),
            ("3. Cook with confidence", ("You see only recipes that pass, with why each one fits you. Or paste your own "
                                        "recipe and we check it line by line.")),
        ], strict=True):
            col.markdown(f"**{title}**  \n{text}")
        if count := dishes_in_app():
            st.markdown(f"**Right now the app works with {count:,} dishes** from around the world, each with its "
                        "sources, so the chef can tell you what a dish is and where it comes from.")
        recipes, countries = recipes_in_app()
        if recipes:
            shared = ((" Every one comes from a source we may publish, credited in [our sources list]"
                       "(https://github.com/Chloe-Tu2/The-EverFlavor-AI/blob/main/docs/sources.md).")
                      if DATA_STATUS["edition"] == "demo" else "")
            st.markdown(f"**{recipes:,} recipes from {countries} countries** are checked for you, ingredient by "
                        f"ingredient.{shared}")
        if cov := world_coverage():
            st.markdown(f"**{cov['with_a_dish']} of {cov['members']} UN member states** have a dish in the app, with "
                        f"{cov['places_with_a_dish']} of the {cov['places']} countries and territories we count. "
                        f"**Coverage depth: {cov['depth']}%**",
                        help=("Coverage depth measures how completely each place is represented: three dishes, a dish "
                              "family, a cuisine description and a food history, then regional styles and more."))
        with st.expander("How we check"):
            st.markdown(
                f"- **What we check:** {recipes_in_app()[0]:,} recipes from open "
                + ("" if DATA_STATUS["edition"] == "demo" else "and research ") + "datasets, each checked ingredient "
                "by ingredient against allergen lists from the US, the EU and UK, Canada, Australia and New Zealand, "
                "Japan and South Korea.\n"
                "- **Safety is decided in the code, not by the AI.** The rules decide what is safe; the AI chef only "
                "explains.\n"
                "- **Not medical advice.** The checks read ingredient names and can miss things: a brand's recipe, "
                "cross-contact in a factory, an unusual spelling. With a serious allergy or a health condition, read "
                "the label and ask your doctor or dietitian.\n"
                "- **Diet labels:** \"halal-friendly ingredients\" means nothing in the ingredients is forbidden. It is "
                "not a certification.\n"
                "- **Your data:** nothing you enter is sent to us. Recipes you save stay in this browser (beta). "
                "No accounts, no cookies, no tracking.\n"
                "- **Beta:** EverFlavor is a student project in beta. Features change from version to version, "
                "and some things may not work yet.")
        st.caption("Made by Team EverGlow, a student capstone project (ITAI 2277): "
                   + ", ".join(f"[@{name}](https://github.com/{name})" for name in ("Chloe-Tu2", "Evaabou20", "med27-coder")))


# The landing comes first, before the data loads; ?start=1 (and the button) go straight to the app
if not st.session_state.get("started") and st.query_params.get("start") != "1":
    landing()
    st.stop()
heading.markdown('<p class="tagline">Recipes that fit what you can eat, checked ingredient by ingredient.</p>',
                 unsafe_allow_html=True)
news_spot, saved_spot, settings_spot = corner.columns(3)
saved = st.session_state.setdefault("saved", {})
# The first runs read what this browser kept; afterwards the page's list is written back on every run
if not st.session_state.get("store_loaded"):
    stored = (st.session_state.get(STORE_KEY) or {}).get("stored")
    if stored is not None:
        saved = st.session_state["saved"] = saved_recipes.merge(saved, saved_recipes.decode(stored))
        st.session_state["store_loaded"] = True
remember = st.session_state.setdefault("remember_saved", True)
BETA_SAVE = ("Beta: your cookbook is kept only in this browser on this device. Clearing your browser data "
             "erases them; download a backup to keep a copy.")
with saved_spot.container(key="saved-list"), st.popover(f"My Cookbook ({len(saved)})"):
    if not saved:
        st.markdown("Your cookbook is empty. Tap **Save** on a dish you'd like to cook and it lands here.")
    for recipe_id, entry in list(saved.items()):
        name_col, remove_col = st.columns([4, 1], vertical_alignment="center")
        # Names can come from a backup file someone shared: shown as plain text (no links, HTML or markup)
        name_col.markdown(f"**{md_text(entry['name'])}**")
        name_col.caption(md_text(entry["lines"][0]))
        remove_col.button("Remove", key=f"unsave-{recipe_id}", on_click=toggle_saved, args=(recipe_id, entry))
    if saved:
        st.download_button("Download my recipes", saved_text(saved), file_name="everflavor_recipes.txt",
                           mime="text/plain", on_click="ignore", width="stretch", help="A text file to read or print")
        st.download_button("Download a backup", saved_recipes.encode(saved), file_name="everflavor_backup.json",
                           mime="application/json", on_click="ignore", width="stretch",
                           help="Load it below on another device or browser")
    backup = st.file_uploader("Load recipes from a backup", type=["json"], key="load_backup")
    done = st.session_state.setdefault("loaded_backups", set())   # each file once, so Remove still works after
    if backup is not None and backup.file_id not in done and backup.size <= saved_recipes.MAX_BYTES:
        done.add(backup.file_id)
        loaded = saved_recipes.decode(backup.getvalue())
        if loaded:
            saved = st.session_state["saved"] = saved_recipes.merge(saved, loaded)
            st.caption(f"Loaded {len(loaded)} recipe(s) from the backup.")
        else:
            st.caption("That file isn't an EverFlavor backup.")
    st.caption(BETA_SAVE if remember else "Remembering is off (Settings): your cookbook lasts only while this page "
               "is open. Download them to keep them.")
with news_spot.container(key="whats-new"), st.popover("What's new"):
    # The team's banners as pixel art (design/pixel-art/pixel_banners.py): "App Update" on top, then each release's own
    if (ART / "banner_app_update.png").exists():
        st.image(str(ART / "banner_app_update.png"), width="stretch")
    for update in UPDATES:
        st.markdown(f'<div class="updates"><h5>{update["version"]} · {update["date"]}</h5></div>',
                    unsafe_allow_html=True)
        for banner in update.get("banners", []):
            if (ART / f"banner_{banner}.png").exists():
                st.image(str(ART / f"banner_{banner}.png"), width="stretch")
        st.markdown('<div class="updates"><ul>' + "".join(f"<li>{html.escape(note)}</li>"
                                                         for note in update["notes"]) + "</ul></div>",
                    unsafe_allow_html=True)
    st.caption(f"EverFlavor {__version__} (beta). Every change: "
               "[the changelog](https://github.com/Chloe-Tu2/The-EverFlavor-AI/blob/main/CHANGELOG.md).")
# Where users report bugs and ideas: GitHub issue forms, the version filled in (needs a free GitHub account)
FEEDBACK = {kind: "https://github.com/Chloe-Tu2/The-EverFlavor-AI/issues/new?"
                  + urllib.parse.urlencode({"template": template, "version": __version__})
            for kind, template in (("bug", "bug_report.yml"), ("idea", "feature_request.yml"))}
with settings_spot.container(key="settings"), st.popover("Settings"):
    # Each widget shows the kept pref (index/value from PREFS) and writes it back on change (keep_pref)
    st.markdown("**Your kitchen**")
    st.selectbox("Kitchen theme", list(THEMES), index=list(THEMES).index(PREFS["theme"]), key="set_theme",
                 on_change=keep_pref, args=("theme",),
                 help="Classic is the team's original kitchen. The time of day below sets its light. Picking a "
                      "kitchen here turns off \"Travel the world through food\".")
    if theme_name != PREFS["theme"]:
        st.caption(f"Showing the {theme_name} kitchen to match your search. Pick a kitchen above to keep yours.")
    st.radio("Your chef", SETTING_CHOICES["cook"], index=SETTING_CHOICES["cook"].index(PREFS["cook"]), key="set_cook",
             horizontal=True, on_change=keep_pref, args=("cook",),
             help="The cook who reads out your results, dressed for the kitchen's region.")
    st.toggle("Use my clock for the kitchen's light", value=PREFS["use_clock"], key="set_use_clock",
              on_change=keep_pref, args=("use_clock",),
              help="With your permission, the kitchen follows your device's time: morning, afternoon, evening or "
                   "night light. Your time stays in your browser; nothing is sent or saved.")
    st.radio("Time of day", HOURS, index=HOURS.index(PREFS["hour"]), key="set_hour", horizontal=True,
             disabled=PREFS["use_clock"], on_change=keep_pref, args=("hour",),
             help="Pick the kitchen's light yourself (used while the clock is off).")
    st.toggle("Travel the world through food", value=PREFS["follow_cuisine"], key="set_follow_cuisine",
              on_change=keep_pref, args=("follow_cuisine",),
              help="The kitchen changes as you explore: search a cuisine and you cook in its region's kitchen, "
                   "with its own chef: Asian (Chinese), African (Moroccan), European (Mediterranean), "
                   "Latin American (Mexican), Middle Eastern.")
    st.markdown(f"**{WAITER}, your food storyteller**")
    st.radio("Your waiter", SETTING_CHOICES["waiter"], index=SETTING_CHOICES["waiter"].index(PREFS["waiter"]),
             key="set_waiter", horizontal=True, on_change=keep_pref, args=("waiter",),
             help="Walter or Nathalie: the same stories, sources and safety rules, a different waiter.")
    st.selectbox(f"What {WAITER} tells you about", SETTING_CHOICES["walter"],
                 index=SETTING_CHOICES["walter"].index(PREFS["walter"]), key="set_walter",
                 on_change=keep_pref, args=("walter",),
                 help="What your waiter talks about first: Fun Food Explorer leads with stories, Chef Expert with history "
                      "and the deep reading links, Ingredient Guide with what's in it, Personal Concierge with what "
                      "to try next.")
    st.selectbox(f"How {WAITER} tells stories", SETTING_CHOICES["tone"], index=SETTING_CHOICES["tone"].index(PREFS["tone"]),
                 key="set_tone", on_change=keep_pref, args=("tone",),
                 help=" ".join(f"{t.label}: {t.blurb}" for t in waiter.TONES.values()) + " You can also pick it on "
                      "the waiter's panel, or just ask (\"keep it simple\", \"just the facts\").")
    st.button(f"Set up {WAITER}, with examples", key="open-walter-setup", width="stretch",
              on_click=st.session_state.update, kwargs={"walter_setup_open": True},
              help="Hear how each tone and style sounds before you pick.")
    st.markdown("**My Cookbook**")
    st.toggle("Remember my cookbook on this device", key="remember_saved",
              help="Your cookbook stays in this browser's storage, on your device only; nothing is sent to us. "
                   "Turning this off forgets them here when the page closes.")
    if st.button("Clear my cookbook", width="stretch", disabled=not saved):
        saved = st.session_state["saved"] = {}
        st.rerun()
    st.toggle("Let the local AI retell the waiter's stories (experimental)", value=PREFS["retell"], key="set_retell",
              on_change=keep_pref, args=("retell",),
              help="Needs Ollama on this computer. the waiter's story answers are retold in their voice; a retelling that "
                   "adds a name, number, food or link is thrown away and the source's words are shown. Safety and "
                   "ingredient answers, and the \"Just the facts\" tone, are never retold. Small models can still bend a fact, so it is off by default.")
    # Feedback goes to the project's GitHub issue forms (.github/ISSUE_TEMPLATE); only the version is filled in,
    # never the user's profile
    st.divider()
    st.caption("Help us improve (beta): found a problem or have an idea?")
    bug_col, idea_col = st.columns(2)
    bug_col.link_button("Report a bug", FEEDBACK["bug"], width="stretch")
    idea_col.link_button("Suggest a feature", FEEDBACK["idea"], width="stretch")
    with st.expander("Data on this computer"):
        edition = {"full": "the full recipe data (notebook 01)",
                   "demo": "the shared recipe data (the recipes we may publish, as on the live site)"}.get(DATA_STATUS["edition"], "none")
        st.caption(f"Running on {edition}.")
        for name, adds, how in DATA_STATUS["missing"]:
            st.caption(f"Missing `{name}`: no {adds} ({how}).")
        if not DATA_STATUS["missing"]:
            st.caption("Every optional file is here.")
# Read the browser's saved recipes once, then keep the page's list there (or forget it when remembering is off)
if not st.session_state.get("store_loaded"):
    browser_store("read")
elif st.session_state["remember_saved"]:
    browser_store("write", saved_recipes.encode(saved))
else:
    browser_store("clear")
st.html("<style>.st-key-" + STORE_KEY + "{display:none}</style>")
# Keep the kitchen settings in the page address, so a refresh brings them back (no server keeps them)
for name, value in PREFS.items():
    st.query_params[name] = pref_text(value)
st.markdown('<div class="kitchen-view"></div>', unsafe_allow_html=True)   # leave the kitchen in view
# The chef's line, filled in below once we know what happened: in the page on phones (the sidebar is hidden there),
# and at the bottom of the sidebar on wider screens (added after the profile, below)
chef = [st.container(key="chef-main").empty()]

if DATA_STATUS["edition"] == "none":
    chef_says(chef, "thinking", "My pantry is empty! Run notebook 01 to build the recipe data, or get the demo data "
                                "(data/demo/ in the project) or a data pack (scripts/data_pack.py).")
    st.stop()

recipes = load_recipes()


@st.cache_data(ttl=300)   # ask Ollama at most every 5 minutes (when it is off, asking takes about 4 s)
def local_ai() -> dict:
    return choose_model()   # {"kind": "ollama" or "rules", "model", "reason"}


ai = local_ai()

# ---------- Sidebar: the user's profile, then settings ----------
# The first visit opens the three-question setup; the sidebar holds the same profile afterwards
for field, default in PROFILE_DEFAULTS.items():
    st.session_state.setdefault(field, default)
if not st.session_state.get("onboarded"):
    setup_profile()
elif not st.session_state.get("walter_onboarded") or st.session_state.pop("walter_setup_open", False):
    setup_walter()   # right after the profile on the first visit; later from Settings or Walter's bubble
with st.sidebar:
    st.header("Your profile")
    # Seven groups (the roadmap's profile categories), from what keeps you safe to what you'd like, each with its
    # severity sign. Each rule is picked in one place only: religious and ethical diets stay diets; a medical or
    # personal diet from the first-visit setup or an older profile moves to its group's rule list (profile_groups)
    extra_rules: list[str] = []
    profile_groups()

    def rule_pick(category: str, label: str | None = None, leave_out: tuple[str, ...] = ()) -> list[str]:
        """One profile group's choices (medical conditions, sensitivities, personal rules, goals, cooking)."""
        name = label or CATEGORIES[category][0]
        options = [r for r in rules_in(category) if r not in leave_out]
        return st.multiselect(name, options, format_func=rule_label, key=f"rules-{category}")

    def diet_pick(category: str, label: str) -> list[str]:
        return st.multiselect(label, DIETS_BY_CATEGORY[category], format_func=nice_diet, key=f"diets-{category}")

    st.markdown(f"{sign('critical')} **Allergies**", unsafe_allow_html=True)
    allergy_pick(st, "avoid")
    avoid = list(st.session_state["avoid"])

    st.markdown(f"{sign('critical')} **Medical conditions**", unsafe_allow_html=True)
    extra_rules += rule_pick("medical", "Conditions")
    extra_rules += rule_pick("sensitivities")
    st.caption("Medical screens read ingredient names and nutrition per serving. They are not medical advice: "
               "ask your doctor or dietitian.")

    st.markdown(f"{sign('major')} **Religious requirements**", unsafe_allow_html=True)
    diets = diet_pick("religious", "I follow")

    st.markdown(f"{sign('major')} **Ethical preferences**", unsafe_allow_html=True)
    vegetarian = st.checkbox("Vegetarian", key="vegetarian")
    vegan = st.checkbox("Vegan", key="vegan")
    diets += diet_pick("ethical", "Also")
    st.session_state["diets"] = diets   # the whole diet list, as the setup and the recommender know it

    st.markdown(f"{sign('major')} **Personal preferences**", unsafe_allow_html=True)
    skip_pick(st, "skip")
    skip = list(st.session_state["skip"])
    extra_rules += rule_pick("cultural", "Personal rules", leave_out=("no_alcohol",))   # alcohol has its own setting
    # Alcohol: one setting whatever the reason (faith, recovery, pregnancy, medicine); the reason only changes the
    # words. Halal-friendly, or alcohol on the allergy list, sets it to strict (everflavor.restrictions.AlcoholSetting)
    fixed_strict = "halal_friendly" in diets or "contains_alcohol" in avoid
    if fixed_strict:
        st.session_state["alcohol-level"] = ProfileResponse.STRICT.value
    alcohol_level = ProfileResponse(st.selectbox(
        "Alcohol", [r.value for r in ALCOHOL_CHOICES], format_func=lambda v: ALCOHOL_CHOICES[ProfileResponse(v)],
        key="alcohol-level", disabled=fixed_strict,
        help="Strictly avoid hides recipes with alcohol. Avoid when possible and Warn me only point it out."))
    if fixed_strict:
        st.caption("Set to Strictly avoid by halal-friendly or your allergy list.")
    cooked_ok = alcohol_level in (ProfileResponse.AVOID, ProfileResponse.WARN) and st.checkbox(
        "Alcohol cooked into a hot dish is OK", key="alcohol-cooked")
    extracts = alcohol_level is ProfileResponse.IGNORE or st.checkbox(
        "Count flavour extracts too (vanilla extract...)", value=True, key="alcohol-extracts")
    alcohol_setting = AlcoholSetting(alcohol_level, cooked_ok, extracts)

    st.markdown(f"{sign('moderate')} **Goals**", unsafe_allow_html=True)
    extra_rules += rule_pick("goals", "Nutrition goals")
    calories = st.slider("Calories per meal", min_value=200, max_value=1500, step=50, key="calories")

    st.markdown(f"{sign('major')} **Cooking preferences**", unsafe_allow_html=True)
    extra_rules += rule_pick("preparation", "How it's cooked")
    st.divider()
    if ai["kind"] == "ollama":
        use_ai = st.checkbox(f"Explain problems with local AI ({ai['model']})", value=True)
    else:
        use_ai = False
        st.caption("Local AI: off. The rules still check everything.", help=ai["reason"])
    chef.append(st.container(key="chef-side").empty())

rule_ids = rule_ids_from_profile(avoid, diets, vegetarian, vegan) + extra_rules   # the whole profile, in levels
blocking = profile_for(extra_rules)   # the medical screens chosen above join the safety gate's profile
strict_alcohol = (["contains_alcohol"] + (["contains_alcohol_extract"] if extracts else [])
                  if alcohol_level is ProfileResponse.STRICT else [])   # strict alcohol hides recipes, like an allergy
profile = UserProfile(avoid=tuple(dict.fromkeys([*avoid, *blocking.avoid, *strict_alcohol])),
                      diets=tuple(dict.fromkeys([*diets, *blocking.diets])), vegetarian=vegetarian,
                      vegan=vegan, calories_per_meal=calories, skip=clean_names(skip))
# The chef's welcome: hello in the kitchen's own language, then one tip, dish fact or chef's quote, the same one
# for the whole visit (a seed per visit, so reruns do not change it)
visit = st.session_state.setdefault("chef_seed", random.randrange(1_000_000))
said = line(theme_name, visit)
said += "" if said.endswith((".", "!", "?")) else "."          # a quote ends with its source: close the sentence
chef_says(chef, "happy", f"{greeting(theme_name)} {said} Find a recipe below, or check one of yours.")

# ---------- World Explorer: the UN's M49 regions, then a country, its dishes and their recipes ----------
# The tree is data/reference/world_tree.csv (M49 on top, the Food Taxonomy's food regions under it). Every place is
# listed, those without dishes too; every recipe shown went through the same back-end check as Find recipes.
@st.cache_resource(show_spinner=False)
def world_tree() -> dict:
    return world_picker(load_world_tree())


@st.cache_data(show_spinner=False)
def world_numbers() -> dict[str, dict]:
    """ISO code -> the coverage audit's dishes and recipes for that country (empty when the file is missing)."""
    path = ROOT / "data" / "knowledge" / "coverage" / "country_coverage.json"
    if not path.exists():
        return {}
    return {c["iso"]: c for c in json.loads(path.read_text(encoding="utf-8"))["countries"] if c.get("iso")}


@st.cache_data(show_spinner=False)
def recipes_by_dish(country: str, dishes: tuple[tuple[str, str], ...]) -> dict[str, list[str]]:
    """The country's recipes for each dish shown (QID, name): those whose dish name, or else whose title, holds the
    dish's name as whole words ("Jollof rice" finds "Nigerian Jollof Rice"). Only the dishes on screen are looked for,
    so a big country stays quick."""
    table = load_recipes()
    if "origin_country" not in table:
        return {}
    pool = table[table["origin_country"] == country]
    titles = pool["dish_name"].fillna(pool["recipe_name"]) if "dish_name" in pool else pool["recipe_name"]
    titles = " " + titles.astype(str).str.lower().str.replace(r"[^\w]+", " ", regex=True) + " "
    out: dict[str, list[str]] = {}
    for qid, name in dishes:
        words = " " + re.sub(r"[^\w]+", " ", re.sub(r"\s*\(.*?\)", "", name).lower()).strip() + " "
        if words.strip():
            hit = pool.loc[titles.str.contains(words, regex=False), "recipe_id"]
            if len(hit):
                out[qid] = list(map(str, hit))
    return out


def plural(count: int, word: str) -> str:
    return f"{count:,} {word}" + ("" if count == 1 else "es" if word.endswith("sh") else "s")


def world_reset(*keys: str) -> None:
    for key in keys:
        st.session_state[key] = None


WORLD_KEYS = ("we-region", "we-sub", "we-area", "we-country", "we-dish")


def world_picked(*below: str) -> None:
    """A place picker changed: the pickers under it start over, and the typed search gives way to it."""
    world_reset(*below)
    st.session_state["search"] = None


def world_names(branch: dict | list) -> list[str]:
    """Every place name under a branch of the world tree."""
    if isinstance(branch, list):
        return [p.name for p in branch]
    return [name for sub in branch.values() for name in world_names(sub)]


def world_search() -> tuple[list[str] | None, list[str] | None, str]:
    """The place pickers of Find recipes: region, sub-region, M49 area and country (columns on a computer, one under
    another on a phone), then one of the country's dishes. Returns the countries the pick covers (None: nothing
    picked), the picked dish's recipe ids (None: no dish picked) and the pick in words."""
    tree = world_tree()
    numbers = world_numbers()
    cols = st.columns(4)
    region = cols[0].selectbox("Region", sorted(tree), index=None, key="we-region", placeholder="Any region",
                               on_change=world_picked, args=WORLD_KEYS[1:])
    subs = tree.get(region, {}) if region else {}
    sub = cols[1].selectbox("Sub-region", sorted(subs), index=None, key="we-sub", disabled=not subs,
                            placeholder="Any sub-region" if subs else "Pick a region first",
                            on_change=world_picked, args=WORLD_KEYS[2:])
    areas = subs.get(sub, {}) if sub else {}
    named = sorted(a for a in areas if a)
    if named:
        area = cols[2].selectbox("Area", named, index=None, key="we-area", placeholder="Any area",
                                 on_change=world_picked, args=WORLD_KEYS[3:])
    else:
        area = ""
        cols[2].selectbox("Area", ["No smaller area in M49"] if sub else [], index=None, key="we-area-muted",
                          disabled=True, placeholder="No smaller area in M49" if sub else "Pick a sub-region first")
    groups = areas.get(area, {}) if sub and (area or not named) else {}
    in_area = sorted((p for ps in groups.values() for p in ps), key=lambda p: (p.food_region == "", p.food_region,
                                                                                p.name))
    by_iso = {p.iso: p for p in in_area}

    def country_label(iso: str) -> str:
        p, n = by_iso[iso], numbers.get(iso, {})
        return f"{p.name} · {p.food_region or 'no food region yet'} · {plural(n.get('dishes', 0), 'dish')}"

    iso = cols[3].selectbox("Country or territory", list(by_iso), index=None, key="we-country",
                            format_func=country_label, disabled=not by_iso, on_change=world_picked,
                            args=WORLD_KEYS[4:], placeholder="Any country" if by_iso else "Pick an area first")
    if iso and iso in by_iso:
        place = by_iso[iso]
        dish_ids, dish = world_country(place)
        return [place.name], dish_ids, " › ".join([place.name, *([dish] if dish else [])])
    picked = [p for p in (region, sub, area) if p]
    if not picked:
        return None, None, ""
    branch = groups if area else subs[sub] if sub else tree[region]
    return world_names(branch), None, " › ".join(picked)


def world_country(place: WorldPlace) -> tuple[list[str] | None, str]:
    """The country picked: where it sits in both trees, and its dishes by family to pick one. Returns the picked
    dish's recipe ids (None: no dish picked) and its name."""
    path = [place.region, place.subregion, place.intermediate, place.name]
    st.caption(" › ".join(p for p in path if p) + (f" · food region: {place.food_region} ({place.food_zone})"
                                                   if place.food_region else "")
               + (f" · {place.note}." if place.note else ""))
    graph = food_graph()
    groups = GraphRecommendationService(graph).dishes_at(f"place:{place.slug}", EXPLORE_DISHES) \
        if graph is not None and place.slug and f"place:{place.slug}" in graph.nodes else {}
    if not groups:
        st.info(f"No dishes from {place.name} yet. It is listed so the map is whole; dishes come only from sourced "
                "entries (Wikidata, Wikipedia), never invented.")
        return None, ""
    family_of = {n.id.removeprefix("dish:"): family for family, ns in groups.items() for n in ns}
    names = {n.id.removeprefix("dish:"): n.name for ns in groups.values() for n in ns}
    linked = recipes_by_dish(place.name, tuple(sorted(names.items())))
    qid = st.selectbox(
        "Dish", sorted(names, key=lambda q: (q not in linked, names[q].lower())), index=None, key="we-dish",
        placeholder=f"Any dish from {place.name} ({len(names):,} shown, {sum(1 for q in names if q in linked):,} "
                    "with a recipe)",   # a selectbox shows plain text: no escaping
        format_func=lambda q: f"{names[q]} · {family_of[q]} · " + (
            plural(len(linked[q]), "recipe") if q in linked else "no recipe yet"))
    if not qid:
        return None, ""
    pages = wikibooks_recipes().get(qid, [])
    for page in pages:   # review item 44: Wikibooks recipes, as written, with their credit
        with st.expander(f"Recipe from Wikibooks: {page['name']}", expanded=qid not in linked):
            wikibooks_recipe(page)
    if qid not in linked and not pages:
        st.info(f"No recipe for {plain(names[qid])} yet. It waits for a sourced recipe (the recipe completion "
                "campaign).")
    return linked.get(qid, []), names[qid]


@st.cache_data(show_spinner=False)
def wikibooks_recipes() -> dict[str, list[dict]]:
    """Atlas dish QID -> its Wikibooks recipes (scripts/knowledge/wikibooks_cookbook.py)."""
    path = ROOT / "data" / "knowledge" / "wikibooks_recipes.jsonl"
    out: dict[str, list[dict]] = {}
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for page in map(json.loads, f):
                for qid in page["qids"]:
                    out.setdefault(qid, []).append(page)
    return out


def wikibooks_recipe(page: dict) -> None:
    """One Wikibooks recipe exactly as the page writes it (amounts, servings, times, each step's times and
    temperatures), checked by the safety gate against the profile first, with the safe-temperature cautions and
    its credit. Nothing missing is filled in."""
    lines = [str(i) for i in page["ingredients"]]
    report = check_and_explain(lines, page["name"], profile, model=None)   # the back end decides
    level = review(report, lines, watching=bool(rule_ids))
    if level["level"] == "conflict":
        badge(st, "sign_critical", "Conflicts with your profile: " + "; ".join(level["conflict_lines"]) + ".", "warn")
    elif level["level"] == "review":
        badge(st, "sign_moderate", "No rule broken, but check the label of: "
              + ", ".join(t["word"] for t in level["to_check"]) + ".", "warn")
    else:
        badge(st, "sign_clear", "No conflicts found in these ingredient names.")
    written = page["time_written"]
    facts = [f"**{label}:** {plain(written[key])}" for label, key in (("Total", "total"), ("Prep", "prep"),
                                                                      ("Cook", "cook")) if written[key]]
    facts += [f"**Serves:** {plain(page['servings'])}"] if page["servings"] else []
    facts += [f"**Makes:** {plain(page['yield'])}"] if page.get("yield") else []
    st.markdown(" · ".join(facts) if facts else "The page gives no time or servings.")
    if written["total"] and not (written["prep"] or written["cook"]):
        st.caption("The page gives one total time; it does not say how much is preparation and how much is cooking.")
    if page["conflicts"]:
        st.caption("The page contradicts itself (" + "; ".join(plain(c) for c in page["conflicts"])
                   + "), so that value is not shown.")
    # Community text: plain() shows every Markdown and HTML sign as itself, so nothing becomes a link or an image
    st.markdown("**Ingredients**\n\n" + "\n".join(f"- {plain(line)}" for line in lines))
    st.markdown("**Steps**")
    for i, (step, details) in enumerate(zip(page["steps"], page["step_details"], strict=True), 1):
        notes = [*details["times"], *details["temperatures"]]
        st.markdown(f"**{i}.** {plain(step)}"
                    + (f"  \n<small>{html.escape(' · '.join(notes))}</small>" if notes else ""),
                    unsafe_allow_html=True)
    safe = cautions(page["name"], lines)
    if safe:
        with st.container(border=True):
            st.markdown("**Cooking safely**\n\n" + "\n".join(f"- {html.escape(c.text)}" for c in safe))
            st.caption(f"{THERMOMETER} Source: [FDA, Safe Food Handling]({FDA_URL}).")
    st.caption(f"Recipe: [{plain(page['title'])}]({page['url']}), by Wikibooks contributors, {page['licence']}. "
               "Shown as the page writes it; nothing is added or worked out.")


# ---------- Two tabs ----------
# On a phone the sidebar is hidden: a button above the tabs says what the profile holds and opens it (the click is
# passed to Streamlit's own sidebar button by app/kitchen_scene.html)
set_profile = [*map(nice, avoid), *map(nice_diet, diets), *(["vegetarian"] if vegetarian else []), *(["vegan"] if vegan else [])]
st.markdown(f'<button class="open-profile" type="button">Your profile: '
            f'{html.escape(", ".join(set_profile)) if set_profile else "nothing set yet"} · edit</button>',
            unsafe_allow_html=True)
find_tab, check_tab, map_tab, fresh_tab = st.tabs(["Find recipes", "Check my recipe", "Map: Houston", "Ingredient check"])

with find_tab:
    pool: pd.DataFrame = recipes
    cuisine: str | None = "All"
    if "origin_country" in recipes:
        # One search box (a dish, a country or a region, with suggestions as you type) and, for those who would
        # rather not type, the place pickers under it: region, sub-region, area, country (UN M49, with our food
        # regions), then one of the country's dishes. Typing clears the pickers and picking clears the box.
        counts = recipes["origin_country"].value_counts()
        counts = cast(pd.Series, counts[(counts >= MIN_COUNTRY_RECIPES) & (counts.index != "Unknown")])
        regions = recipes.dropna(subset=["origin_region"]).groupby("origin_region")["origin_country"].first()
        suggestions = [*counts.index, *(f"{r} ({c})" for r, c in regions.items())]

        def pick_place(key: str) -> None:
            st.session_state["search"] = st.session_state[key]
            st.session_state[key] = None

        query = st.selectbox(
            "What would you like to eat?", suggestions, index=None, key="search", accept_new_options=True,
            placeholder="Type a dish or where it's from: ramen, Korean, Louisiana, tacos... or pick a place below",
            help="Type a dish, a country or a region. The kitchen follows the country when Settings says so.",
            on_change=world_reset, args=WORLD_KEYS)
        places, dish_ids, picked = world_search()
        country, region, dish_words = read_search(query)
        if country:   # a typed or picked place moves the explorer there too
            st.session_state["explore"] = TAX.node_for(country, region) or st.session_state.get("explore")
            st.session_state["explore-from-search"] = True
        elif st.session_state.get("explore-from-search"):   # the search was cleared: so is the place it set
            st.session_state["explore"], st.session_state["explore-from-search"] = None, False
        explore = st.session_state.get("explore")
        if country:
            pool = pool[pool["origin_country"] == country]
        if region:
            pool = pool[TAX.mask(pool, explore)] if explore and TAX.nodes[explore].name == region \
                else pool[pool["origin_region"] == region]
        if not country and explore and explore != "world":   # a zone, a food region or a West Coast: its branch
            pool = pool[TAX.mask(pool, explore)]
        if places is not None:   # a picked region, area or country: its countries' recipes
            pool = pool[pool["origin_country"].isin(places)]
        if dish_ids is not None:   # a picked dish: its recipes (none yet is an empty pool)
            pool = pool[pool["recipe_id"].astype(str).isin(dish_ids)]
        for word in dish_words:
            pool = pool[pool["recipe_name"].str.contains(word, case=False, regex=False)]
        if dish_words:   # how well the name matches: the ranking rule puts a better match first, always
            wanted = " ".join(dish_words).lower()
            names = pool["recipe_name"].astype(str).str.lower().str.strip()
            dish_names = pool["dish_name"].astype(str).str.lower().str.strip() if "dish_name" in pool else names
            pool = pool.assign(name_match=(dish_names.eq(wanted) | names.eq(wanted)).astype(int) * 2
                               + ((names.str.startswith(wanted)) & ~(dish_names.eq(wanted) | names.eq(wanted))).astype(int))
        if query or picked or (explore and explore != "world"):   # what the search is doing, above the results
            where = picked or (" › ".join(n.name for n in TAX.path(explore)[1:]) if explore else country)
            looking_for = [f"dishes from {where}"] if where else []
            looking_for += ['"' + " ".join(dish_words) + '" in the name'] if dish_words else []
            st.caption("Looking for " + ", ".join(looking_for) + f" · {len(pool):,} recipes")
    else:                                           # the demo data has no countries: the cuisine families only
        cuisine = st.selectbox("Cuisine", ["All"] + sorted(recipes["cuisine_family"].dropna().unique()), key="cuisine")
    # Filters, one tap each, and the order; the back end applies them, and every result still passes its checks
    filter_spot, sort_spot = st.columns([3, 2], vertical_alignment="bottom")
    quick = filter_spot.pills("Narrow it down", list(QUICK_FILTERS), selection_mode="multi", key="filters") or []
    sort_label = sort_spot.selectbox("Sort by", list(SORTS), key="sort")
    max_minutes = 30.0 if "Under 30 min" in quick else None
    min_protein = 25.0 if "High protein (25 g+)" in quick else None

    # The results stay on the page between clicks (so "About this dish" can open), but only for the exact choices
    # they were found with: change the profile, the search or a filter and they are cleared, with a note saying so
    asked = (tuple(avoid), tuple(skip), tuple(diets), vegetarian, vegan, calories, cuisine, str(st.session_state.get("search")),
             tuple(quick), sort_label,
             tuple(st.session_state.get(k) for k in WORLD_KEYS))

    def find(count: int) -> None:
        loading = cooking("Cooking up ideas...")
        st.session_state["found"] = (asked, count, baseline_recommend(
            pool, cuisine_family=None if cuisine == "All" else cuisine, calorie_target=calories,
            # the whole blocking profile: allergies plus the medical screens and strict alcohol chosen in levels
            vegetarian_only=vegetarian, vegan_only=vegan, avoid=list(profile.avoid), diets=list(profile.diets),
            top_n=count, skip=profile.skip,
            max_minutes=max_minutes, min_protein_g=min_protein, sort_by=SORTS[sort_label]))
        loading.empty()

    if st.button("Find recipes", type="primary"):
        find(PAGE)
    found = st.session_state.get("found")
    if found and found[0] != asked:
        st.info("Your choices changed, so the earlier ideas were cleared (they were checked for the old ones). "
                "Press **Find recipes** for new ones.")
    fits = why_it_fits(avoid, diets, vegetarian, vegan)   # the back end's checks, restated in plain words
    checks = fit_checks(avoid, diets, vegetarian, vegan)   # the same checks, one tick each on the cards
    notes = walter_notes()
    if found and found[0] == asked:
        results = found[2]
        # What every result below was checked for, with a way to change it
        with st.container(key="safety-summary"):
            said_col, edit_col = st.columns([5, 1], vertical_alignment="center")
            badge(said_col, "icon_safe" if fits else "icon_alert",
                  f"{fits or 'No profile set: these ideas are not checked for allergies or diets'}. "
                  f"About {calories} kcal per meal" + (f"; {', '.join(quick).lower()}." if quick else "."),
                  "safe" if fits else "warn")
            edit_col.button("Edit", key="edit-profile", on_click=st.session_state.update, kwargs={"onboarded": False},
                            width="stretch")
        if results.empty:
            chef_says(chef, "thinking", "Hmm, nothing fits all your choices together. Here is what is holding it back.",
                      "empty")
            blocks = [b for b in what_blocks(pool, avoid, diets, vegetarian, vegan, max_minutes, min_protein)
                      if b["recipes"]]
            # One tap only for the filters and the search; an allergy or a diet is never offered as one tap to drop
            for b in [b for b in blocks if b["kind"] in ("time", "protein")]:
                st.button(f"Drop \"{QUICK_LABELS[str(b['kind'])]}\": about {b['recipes']:,} recipes",
                          key=f"loosen-{b['kind']}", on_click=drop_filter, args=(str(b["kind"]),))
            if st.session_state.get("search"):
                st.button("Clear the search", key="loosen-search", on_click=st.session_state.update,
                          kwargs={"search": None})
            strict = [b for b in blocks if b["kind"] not in ("time", "protein")][:3]
            if strict:
                st.markdown("Your profile's strictest choices, and the recipes each one holds back (change them only "
                            "if they do not apply to you):\n\n" + "\n".join(
                                f"- **{choice_label(b)}**: about {b['recipes']:,} recipes without it" for b in strict))
        else:
            chef_says(chef, "happy", f"Here {'is' if len(results) == 1 else 'are'} {len(results)} "
                                     f"{'idea' if len(results) == 1 else 'ideas'} close to {calories} calories. "
                                     "Every one passed the safety check for your profile.", "safe")
        shown_photos: set[str] = set()   # each photo once per list; a repeat shows the no-photo picture
        for number, (_, row) in enumerate(results.iterrows()):
            with st.container(border=True, key=f"recipe-card-{number}"):
                named = clean_title(row["recipe_name"])
                dish = str(named["dish_name"]).title()
                picture, info = st.columns([1, 2])
                recipe_photo(picture, row, dish, shown_photos)
                link = row.get("url")
                # A short card: the dish's own name and where it is from, the numbers, and the check it passed as
                # its badge; the other names, how to say it, the ingredients, steps and video are on its own page
                info.subheader(dish)
                where = row.get("origin_country")
                if isinstance(where, str) and where != "Unknown":
                    region = row.get("origin_region")
                    info.caption(f"From {region + ', ' if isinstance(region, str) else ''}{where}")
                # Dish, its story, why it is safe for you, then the numbers (the team's UX brief: food first)
                story = dish_story(notes.find(dish, where if isinstance(where, str) else None) if notes else None)
                if story:
                    info.markdown(f'<p class="dish-story">{html.escape(story[0])} '
                                  f'<a href="{html.escape(story[1])}" target="_blank" rel="noopener">Wikipedia, '
                                  'CC BY-SA 4.0</a></p>', unsafe_allow_html=True)
                known = graph_card_line(dish, where)   # its family, versions and food region, from the Food Graph
                if known:
                    info.caption(known)
                if pd.notna(row.get("quality_score")):   # the Recipe Quality Score, shown so the order is never hidden
                    info.caption(f"Recipe quality {int(row['quality_score'])}/100", help=QUALITY_HELP)
                ticks = checks + (["within your calorie target"]
                                  if within_calories(row["calories_per_serving"], calories) else [])
                if checks:
                    first_ticks = ticks[:4] + ([f"{len(ticks) - 4} more checks"] if len(ticks) > 4 else [])
                    info.markdown('<ul class="safe-ticks" aria-label="Checked for you">' + "".join(
                        f"<li>{html.escape(t[:1].upper() + t[1:])}</li>" for t in first_ticks) + "</ul>",
                        unsafe_allow_html=True)
                else:
                    badge(info, "icon_alert", "Not checked: add what you can't eat under Your profile", "warn")
                stats(info, row["calories_per_serving"], row["protein_g"], row.get("minutes"), row.get("minutes_estimate"))
                ingredients = row["ingredient_list"]
                if isinstance(ingredients, str):
                    try:
                        ingredients = ast.literal_eval(ingredients)
                    except (ValueError, SyntaxError):
                        ingredients = [ingredients]
                about_col, save_col = info.columns([3, 1])
                if about_col.button(f"About this dish: {len(ingredients)} ingredients, steps, video",
                                    key=f"about-{number}", width="stretch"):
                    dish_page(row, str(named["dish_name"]))
                recipe_id = str(row.get("recipe_id", row["recipe_name"]))
                entry = {"name": dish, "lines": [
                    f"{row['calories_per_serving']:.0f} kcal, {row['protein_g']:.0f} g protein"
                    + (f", from {where}" if isinstance(where, str) and where != "Unknown" else ""),
                    fits or "Not checked against a profile",
                    "Ingredients: " + ", ".join(map(str, ingredients)),
                    *([f"Recipe: {link}"] if isinstance(link, str) and link.startswith("http") else [])]}
                save_col.button("Saved" if recipe_id in saved else "Save", key=f"save-{number}", width="stretch",
                                on_click=toggle_saved, args=(recipe_id, entry),
                                help="Keep it in My Cookbook (top right); it stays in this browser")
        more = not results.empty and len(results) == found[1] and found[1] < MAX_IDEAS
        if more and st.button(f"Show {PAGE} more", key="more"):
            find(found[1] + PAGE)
            st.rerun()

with check_tab:
    # Check my recipe: paste anything, see what was read, get one of three
    # levels. everflavor.recipe_check reads the paste and decides the level from the safety gate's rules.
    st.markdown("**What are you cooking today?**")
    st.caption("Paste an ingredient list or a whole recipe (from a website, a family card or a chat). We find the "
               "ingredients, check each one against your profile and show what we read.")
    name_col, servings_col = st.columns([3, 1])
    name = name_col.text_input("Dish name (optional)", placeholder="Thai peanut bowl", key="check-name")
    servings = servings_col.number_input("Servings (optional)", min_value=0, max_value=50, value=0, step=1,
                                         key="check-servings", help="For calories, carbs, protein and sodium per serving")
    lines = st.text_area("Your recipe or ingredients", key="check-text", height=180,
                         placeholder="Ingredients\n2 chicken breasts\n1 tbsp soy sauce\n1 tsp sesame oil\n"
                                     "2 cloves garlic\n\nInstructions\nMarinate the chicken...")
    go, example = st.columns([1, 1])
    example.button("Try an example", key="check-example", width="stretch", on_click=st.session_state.update,
                   kwargs={"check-name": "Peanut chicken bowl", "check-text": CHECK_EXAMPLE})
    if go.button("Check it", type="primary", width="stretch"):
        read = extract_ingredients(lines)
        ingredients = read["ingredients"]
        if not ingredients:
            st.warning("No ingredient lines found. Paste the ingredients, one per line, or a recipe with an "
                       "Ingredients heading.")
        else:
            # The safety gate decides; the local AI (if on) only explains a failure, and its words are
            # replaced by a plain sentence when they do not match the gate's answer.
            dish_name = name.strip() or "Your recipe"
            loading = cooking("Checking every ingredient...")
            report = check_and_explain(ingredients, dish_name, profile, model=ai["model"] if use_ai else None)
            level = review(report, ingredients, watching=bool(rule_ids))
            # The profile level by level (everflavor.restrictions): the gate's answer sorted by category and
            # severity, plus cautions, the cooking methods read from the steps, and what could not be checked
            estimate = pasted_nutrition(ingredients, int(servings))   # USDA per-100 g values: an estimate
            per_serving = (estimate or {}).get("per_serving") or {}
            levels = assess(ingredients, dish_name, rule_ids, skip=clean_names(skip),
                            instructions="\n".join(read["ignored"]) or None, alcohol=alcohol_setting,
                            responses={"no_alcohol": ProfileResponse.STRICT} if fixed_strict else None,
                            nutrition={k: per_serving.get(k) for k in ("sodium_mg", "carbs_g", "protein_g")})
            loading.empty()
            with st.container(key="verdict"):
                problems = report["problems"]
                worst = levels["overall"]
                if worst in ("critical", "major") or level["level"] == "conflict":
                    worst = "critical" if worst == "critical" or level["level"] == "conflict" and worst != "major" \
                        else "major"
                    words = SEVERITIES[worst][1]
                    chef_says(chef, "alert", f"Watch out! {dish_name}: {words.lower()}. {main_finding(levels)}",
                              "alert")
                    badge(st, f"sign_{worst}", f"{SEVERITY_NAMES[worst]}: {words}.", "warn")
                elif worst == "moderate" or level["level"] == "review":
                    chef_says(chef, "thinking", f"{dish_name} breaks none of your rules, but have a look below.")
                    badge(st, "sign_moderate", "Review: no rule broken, but some things need a look: a label to check, "
                                               "a sensitivity or a goal.", "warn")
                else:
                    chef_says(chef, "happy", f"{dish_name} fits your profile. Happy cooking!", "safe")
                    badge(st, "sign_clear", "No conflicts found in these ingredient names.")
                read_col, rules_col = st.columns([3, 2])
                with read_col:   # what was read, line by line, so the answer can be trusted
                    marks = {row["line"]: f"{CONFIDENCE[Confidence(conf)][0]} {CONFIDENCE[Confidence(conf)][1].lower()}"
                             for conf, rows in levels["by_confidence"].items() for row in rows}
                    st.markdown(f"**Detected ingredients · {len(ingredients)} checked**")
                    st.markdown("\n".join(f"- {'✓' if i not in marks else ''} {where_found(i)}"
                                          + (f" · {marks[i]}" if i in marks else "") for i in ingredients))
                    if read["sections"]:
                        st.caption("Parts of the recipe: " + ", ".join(plain(s) for s in read["sections"]))
                    if read["ignored"]:
                        with st.expander(f"{len(read['ignored'])} lines not checked (steps, headings, notes)"):
                            st.markdown("\n".join(f"- {plain(line)}" for line in read["ignored"]))
                with rules_col:   # the profile, level by level: what matched, what is fine, what was not checked
                    st.markdown("**Your profile, level by level**")
                    if not rule_ids:
                        st.markdown("Nothing in your profile yet: add allergies, diets or more in the sidebar.")
                    found_by = {f["rule"]: f for f in levels["findings"]}
                    for category, (category_label, _sev) in CATEGORIES.items():
                        mine = [r for r in rule_ids if RULES[r].category == category]
                        if not mine:
                            continue
                        rule_rows = []
                        for rid in mine:
                            hit = found_by.get(rid)
                            rule_rows.append(f"- {sign(RULES[rid].level)} {RULES[rid].label}: "
                                             + ", ".join(plain(w) for w in hit["why"]) if hit
                                             else f"- {sign('clear')} {RULES[rid].label}")
                        st.markdown(f"*{category_label}*\n" + "\n".join(rule_rows), unsafe_allow_html=True)
                    st.caption("Checked against: " + "; ".join(levels["checked"]) + ".")
                    if levels["not_checked"]:
                        st.caption("Not checked: " + "; ".join(levels["not_checked"]) + ".")
                # What we found, by how sure we are (everflavor.confidence): listed outright, usually or sometimes
                # made with it (sourced), or a product whose contents we can't see. Severity is the sign in front.
                by_line: dict[str, list[dict]] = {}
                for problem in problems:              # the gate's words for a line, with every rule it breaks
                    by_line.setdefault(str(problem["line"]), []).append(problem)
                found_rows = []
                for conf, (_mark, group_title) in CONFIDENCE.items():
                    rows = levels["by_confidence"][conf.value]
                    if not rows:
                        continue
                    found_rows.append(f"**{group_title}**")
                    for row in rows:
                        if conf is Confidence.VERIFIED and row["line"] in by_line:
                            said = "; ".join(rule_words(p["rule"]) + because(row["line"], p["matched"])
                                             for p in by_line[row["line"]])
                        else:
                            said = f"{', '.join(row['rules'])}: " + "; ".join(plain(n) for n in row["notes"])
                        links = " ".join(f"[source]({s})" for s in row["sources"])
                        found_rows.append(f"- {sign(row['severity'])} {where_found(row['line'])} {said}. {links}".rstrip())
                if found_rows:   # user text goes through plain() (every HTML sign escaped), so only the signs are HTML
                    st.markdown("**What we found, and how sure we are**\n\n" + "\n".join(found_rows),
                                unsafe_allow_html=True)
                if levels["preparation"]:   # how the dish is made: cooking methods, raw or fermented, what the steps add
                    st.markdown("**How it's made**\n\n" + "\n".join(
                        f"- {sign(row['severity'])} {where_found(row['line'])} {', '.join(row['rules'])}: "
                        + "; ".join(plain(n) for n in row["notes"] if n) + "." for row in levels["preparation"]),
                        unsafe_allow_html=True)
                if estimate:   # good to know: the estimate, how much of the recipe it counts, and the meal goal
                    amounts = estimate["per_serving"] or estimate["total"]
                    unit = "per serving" if estimate["per_serving"] else "in the whole recipe (add servings for per serving)"
                    goal = (f" Your goal: about {int(calories)} calories a meal."
                            if estimate["per_serving"] and amounts["calories"] > calories else "")
                    st.markdown(f"{sign('info')} **Nutrition, estimated** {unit}: about {amounts['calories']:.0f} "
                                f"calories, {amounts['carbs_g']:.0f} g carbs, {amounts['protein_g']:.0f} g protein, "
                                f"{amounts['sodium_mg']:.0f} mg sodium (from {estimate['counted']} of "
                                f"{estimate['lines']} lines, USDA values).{goal}", unsafe_allow_html=True)
                if levels["no_issue"] and rule_ids:
                    st.markdown(f"{sign('clear')} **No issue found** against your profile: "
                                + ", ".join(plain(line) for line in levels["no_issue"]) + ".", unsafe_allow_html=True)
                if problems and report["explained_by"] != "rules":   # the local AI's words, kept only when they match
                    st.markdown(plain(report["text"]))
                skipped = report.get("skipped", [])
                if skipped:   # foods the user doesn't eat: a note, never part of the safety verdict
                    st.markdown("**Foods you don't eat in this recipe:**\n" + "\n".join(
                        f"- {where_found(str(s['line']))} has {', '.join(plain(f) for f in s['foods'])}." for s in skipped))
                ingredient_notes = specialty_in(ingredients, specialty_table())
                if ingredient_notes:   # Walter's notes: sourced facts about the ingredients, never part of the verdict
                    st.markdown(f"**{WAITER}'s notes**\n" + "\n".join(
                        f"- **{n['ingredient']}**: {n['note']} [Source]({n['source']})" for n in ingredient_notes))
                    st.caption("The Map tab's stores can help you find these.")
                if name.strip() and graph_dish(name.strip(), None):   # 0.8.0: related dishes, from the graph only
                    with st.expander(f"Dishes related to {plain(name.strip())}"):
                        dish_family(name.strip(), None)
                        st.caption("Not checked against your profile: search a dish in Find recipes to check it. "
                                   "Nothing you pasted is saved.")
                st.caption("The app's rules made this decision"
                           + (f"; the local AI ({report['explained_by']}) only explained it." if report["explained_by"] != "rules"
                              else ".") + " Not medical advice: the check reads ingredient names, not labels.")

with map_tab:
    # The Food Discovery Map (docs/plans/MAP.md): OpenStreetMap places from notebook 03 on a free OpenFreeMap street
    # map. Every claim on it comes from everflavor.places with its evidence level and reason; the page only shows
    # them. The map never asks where the visitor is.
    st.write("Grocers, markets, butchers and restaurants in Greater Houston, Texas, for now. More cities may follow.")
    places = map_data()
    if places.empty:
        st.info("The map needs the places from notebook 03 (data/processed/places.parquet).")
    else:
        present = set(places["category"])
        map_kinds = {label: kind for label, kind in MAP_KINDS.items() if kind in present}
        kinds_picked = st.pills("Show", list(map_kinds), selection_mode="multi", key="map-kinds",
                                default=[k for k in map_kinds if k != "Convenience stores"]) or []
        cuisine_spot, diet_spot, level_spot = st.columns(3)
        searched = read_search(st.session_state.get("search"))[0]
        cuisine_options = map_cuisines()
        wanted = COUNTRY_CUISINES.get(searched or "")
        if st.session_state.get("map-last-search", "") != (searched or ""):   # a new search: the map follows it
            st.session_state["map-last-search"] = searched or ""
            st.session_state["map-cuisine"] = wanted if wanted in cuisine_options else "Any cuisine"
        map_cuisine = cuisine_spot.selectbox(
            "Cuisine", ["Any cuisine", *cuisine_options], key="map-cuisine",
            format_func=lambda c: c if c == "Any cuisine" else c.title(),
            help="From the place's OpenStreetMap cuisine tag or, when it has none, its name.")
        map_diet = diet_spot.selectbox("Diet", ["Any", "Halal", "Kosher", "Vegetarian", "Vegan"], key="map-diet",
                                       help="Only places with evidence for this diet. Unknown is not a no.")
        map_level = level_spot.radio("Evidence", ["Likely or verified", "Verified only"], key="map-level",
                                     disabled=map_diet == "Any", horizontal=True,
                                     help="Verified: a certifier's list or the business's own site, checked by "
                                          "the team. Likely: OpenStreetMap's tags or the business's name.")
        rows = map_rows(tuple(map_kinds[k] for k in kinds_picked),
                        None if map_cuisine == "Any cuisine" else map_cuisine,
                        None if map_diet == "Any" else map_diet.lower(),
                        "verified" if map_level == "Verified only" else "likely")
        # 0.8.0 store locator (docs/plans/MAP.md): a ZIP's centre from the local Census table, nearest places first
        zip_spot, miles_spot = st.columns([2, 1])
        typed_zip = zip_spot.text_input("Near a ZIP code", key="map-zip", max_chars=5, placeholder="77036",
                                        help="Greater Houston ZIP codes. The ZIP stays on this page; it is not saved "
                                             "or sent anywhere.")
        miles = miles_spot.selectbox("Within", [2, 5, 10, 25], index=2, key="map-miles",
                                     format_func=lambda m: f"{m} miles")
        center = zip_center(typed_zip) if typed_zip.strip() else None
        if typed_zip.strip() and center is None:
            st.warning("ZIP not found in the Greater Houston area (the Census's ZIP areas, which can differ a little "
                       "from postal ZIPs).")
        if center:
            rows = nearest_places(rows, center[0], center[1], within_miles=miles)
            if st.session_state.get("map-near") != (typed_zip, miles):   # a new search starts at the first 10
                st.session_state.update({"map-near": (typed_zip, miles), "map-show": 10})
        st.caption(f"{len(rows):,} places from OpenStreetMap{f' within {miles} miles of {typed_zip}' if center else ''}. "
                   f"Unverified unless marked verified: check with the business before you go. {MAP_CREDIT}")
        if center:
            named = rows[~rows["label"].str.startswith("Unnamed ")]
            shown = named.head(st.session_state.get("map-show", 10))
            if named.empty:
                st.info(f"No places like that within {miles} miles. Try a wider distance or another kind of place.")
            for _, near in shown.iterrows():
                line, open_spot = st.columns([5, 1])
                line.markdown(f"**{plain(near['label'])}** · {plain(str(near['category']).capitalize())}"
                              f"{(' · ' + plain(near['cuisine_text'])) if near.get('cuisine_text') else ''} · "
                              f"about {near['distance_mi']:.1f} mi")
                open_spot.button("Open", key=f"map-open-{near['osm_id']}", on_click=st.session_state.update,
                                 kwargs={"map-card": near["osm_id"]})
            if len(named) > len(shown):
                st.button(f"Show more ({len(named) - len(shown):,} left)", key="map-more", on_click=st.session_state.update,
                          kwargs={"map-show": len(shown) + 10})
            st.caption("Straight-line distance; the place card's map link gives directions. OpenStreetMap misses some "
                       "shops, especially small family-run grocers.")
        drawn = rows.assign(color=rows["category"].map(MAP_COLORS),
                            kind_text=rows["category"].str.capitalize())[
            ["osm_id", "lng", "lat", "color", "label", "kind_text", "cuisine_text", "diet_text"]]
        event = st.pydeck_chart(pdk.Deck(
            map_style="https://tiles.openfreemap.org/styles/liberty",
            initial_view_state=pdk.ViewState(latitude=center[0] if center else 29.76,
                                             longitude=center[1] if center else -95.37, zoom=12 if center else 9.5),
            layers=[pdk.Layer("ScatterplotLayer", drawn, id="places", get_position="[lng, lat]",
                              get_fill_color="color", get_radius=110, radius_min_pixels=3, pickable=True)],
            tooltip={"text": "{label}\n{kind_text} {cuisine_text}\n{diet_text}"}),
            height=480, on_select="rerun", selection_mode="single-object", key="map-deck")
        # The place card: the pin picked on the map, or one picked from the list (the keyboard's way in)
        picked_pins = event.selection.get("objects", {}).get("places", []) if event and event.selection else []
        named_rows = rows[~rows["label"].str.startswith("Unnamed ")].sort_values("label")
        choices = dict(zip(named_rows["osm_id"], named_rows["label"]))
        st.selectbox("Open a place card", list(choices), format_func=lambda i: choices[i], index=None, key="map-pick",
                     placeholder=f"Choose one of {len(choices):,} places (or click a pin on the map)",
                     on_change=lambda: st.session_state.update({"map-card": st.session_state.get("map-pick")}))
        pin_id = picked_pins[0].get("osm_id") if picked_pins else None
        if pin_id != st.session_state.get("map-last-pin"):   # the newest choice wins, a pin or the list
            st.session_state["map-last-pin"] = pin_id
            if pin_id:
                st.session_state["map-card"] = pin_id
        picked_id = st.session_state.get("map-card")
        if picked_id:
            row = rows[rows["osm_id"] == picked_id]
            if not row.empty:
                with st.container(border=True, key="place-card"):
                    place_card(st, place_facts(row.iloc[0], place_evidence().get(str(picked_id), [])))
        hidden = len(rows) - len(named_rows)
        if hidden:
            st.caption(f"{hidden:,} places have no name in OpenStreetMap: they are on the map but not in the list.")

with fresh_tab:
    # Ingredient check (testing): a photo -> what it shows (CLIP, a suggestion) -> how fresh it looks (notebook 05's
    # models). everflavor.ingredient_check decides the verdict; the page only shows it. The photo stays in memory.
    st.markdown("**Is this ingredient good to use?**")
    st.warning("Testing phase: this check is still being tested. Its accuracy can vary and the AI can make mistakes. "
               "It only judges how the food looks in the photo, never whether it is safe to eat.")
    ok, why = ingredient_check.available()
    if not ok:
        st.info(f"The ingredient check is not available here: {why}. It runs on a computer with the full project.")
    else:
        st.caption("Take a photo or upload one: one item, close up, in good light. For fish, photograph its eye. "
                   "Checks for now: " + ", ".join(i for i in ingredient_check.ITEMS if i != "fish eye")
                   + " and fish. The photo is not saved or sent anywhere.")
        # The camera is opt-in: the browser asks for it only after the person presses the button here, never on
        # page load (Streamlit draws every tab at once, so an ungated camera_input asked on the landing page).
        shot = None
        if not st.session_state.get("fresh-camera-on"):
            st.markdown(CAMERA_NOTE)
            if st.button("Turn on the camera", key="fresh-camera-start"):
                st.session_state["fresh-camera-on"] = True
                st.rerun()
        else:
            shot = st.camera_input("Take a photo", key="fresh-camera")
            if st.button("Turn off the camera", key="fresh-camera-stop"):
                st.session_state["fresh-camera-on"] = False
                st.rerun()
        upload = st.file_uploader("Or upload a photo", type=["jpg", "jpeg", "png", "webp"], key="fresh-upload")
        photo = shot or upload
        if photo is not None:
            from PIL import Image, UnidentifiedImageError
            try:
                image = Image.open(photo)
                image.thumbnail((1024, 1024))   # enough for both models; a huge upload stays small in memory
            except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
                st.error("That file could not be read as a photo.")
                image = None
            if image is not None:
                picture, answer = st.columns([2, 3])
                picture.image(image, width="stretch")
                with answer:
                    with st.spinner("Looking at the photo..."):
                        guess = ingredient_check.guess_item(image)
                    names = list(ingredient_check.ITEMS)
                    first = guess[0][0] if guess else None
                    if guess:
                        st.caption("It looks like: " + ", ".join(f"{n} ({p:.0%})" for n, p in guess)
                                   + ". A guess by AI: correct it below if it is wrong.")
                    item = st.selectbox("What is it?", [*names, "something else"], key="fresh-item",
                                        index=names.index(first) if first in names else None,
                                        placeholder="Pick what is in the photo")
                    if item is None:
                        st.caption("Pick the ingredient above to check how fresh it looks.")
                    elif item == "something else":
                        st.info("The check knows only the fruits, vegetables and fish listed above for now; meat "
                                "and bread wait for their photo sets.")
                    else:
                        with st.spinner("Checking how fresh it looks..."):
                            seen = ingredient_check.look(image, ingredient_check.ITEMS[item])
                        severity = {"fresh": "clear", "aging": "moderate", "spoiled": "major", "unsure": "info"}
                        badge(st, f"sign_{severity[seen.verdict]}", f"{seen.title}.",
                              "safe" if seen.verdict == "fresh" else "warn")
                        st.markdown(seen.advice)
                        for state in ("fresh", "aging", "spoiled"):
                            st.progress(seen.shares[state], text=f"{state.capitalize()}: {seen.shares[state]:.0%}")
                        if not seen.seeds_agree:
                            st.caption("The three models behind this check disagree on this photo.")
                        st.caption(f"{seen.note} Tested on {seen.scores['photos']:,} {seen.group} photos from the "
                                   f"training sets: {seen.scores['macro_f1']:.0%} macro F1, "
                                   f"{seen.scores['spoiled_called_fresh']:.1%} of spoiled food called fresh. Your "
                                   "kitchen photos may score lower.")

# ---------- Chat with the chef (docs/plans/CHEF_CHAT.md step 2): a button above Walter's ----------
# The back end (everflavor.chat) decides everything: the page only draws its replies. The chat lives in this tab's
# session only: nothing is saved, and "Clear chat" or a reload empties it.
CHEF_AI_LINE = ("AI waiter: he can be wrong. Your profile and the safety check decide what is safe. "
                "Nothing you type is saved.")


@st.cache_resource(show_spinner=False)
def chef_tables() -> dict:
    """The small tables the chef's tools read (the recipes come from load_recipes, already in memory)."""
    tables: dict = {}
    usda = usda_data()
    if usda is not None:
        tables["usda"], tables["portions"] = usda
    for key, name in [("substitutions", "ingredient_substitutions"), ("products", "ingredient_products"),
                      ("places", "places")]:
        for folder in (DATA, ROOT / "data" / "processed"):
            if (folder / f"{name}.parquet").exists():
                tables[key] = pd.read_parquet(folder / f"{name}.parquet")
                break
    return tables


def chef_ask(question: str | None = None) -> None:
    """One message to the chef (a button's question, else the typing box's text): the user's words and the chef's
    reply join this tab's history. Runs as a widget callback, so the panel draws the answer on the same run."""
    question = question if question is not None else st.session_state.get("chef-chat-input")
    if not question or not str(question).strip():
        return
    history = st.session_state.setdefault("chef_chat", [])
    reply = chef_chat(str(question), profile, history=history, data={"recipes": recipes, **chef_tables()},
                      model=ai["model"] if ai["kind"] == "ollama" else None,
                      audit_log=ROOT / "logs" / "chef_chat_audit.jsonl")
    history += [{"role": "user", "content": str(question)}, reply]


def chef_reply(reply: ChatReply) -> None:
    """The chef's text, then the recipe cards (each checked again by the gate) and the store note."""
    st.markdown(html.escape(reply.text))
    for card in reply.cards:
        with st.container(border=True):
            st.markdown(f"**{html.escape(str(card['name']))}**  \n{html.escape(str(card.get('cuisine', '')))}"
                        f"{' · ' + html.escape(str(card['country'])) if card.get('country') else ''}"
                        f" · about {card.get('calories', '?')} kcal")
            st.caption("Checked for you: no ingredient breaks your rules.")
    for found in reply.stores:
        if not found.get("fits_user", {}).get("passed", True):
            st.warning(f"{found.get('ingredient', 'This ingredient')} does not fit your profile.")


@st.fragment
def chef_panel() -> None:
    """The chat panel: the AI line, the history, suggested questions until the first message, the typing box."""
    mode = f"Local AI ({ai['model']})" if ai["kind"] == "ollama" else "Rules only"
    st.markdown(f"**Chat with {WAITER}** · {mode}")
    with st.container(key="waiter-chat-ai"):
        st.caption(CHEF_AI_LINE)
    history = st.session_state.setdefault("chef_chat", [])
    if not history:
        st.markdown(html.escape(f"Hi, I'm {WAITER}, your waiter. I can find recipes that fit your profile, check a "
                                "recipe, suggest swaps and find stores. What would you like?"))
        families = set(recipes["cuisine_family"].dropna().unique())
        for k, question in enumerate(suggested_questions(
                profile, kitchen_cuisine=theme_name if theme_name in families else "")):
            st.button(question, key=f"chef-suggest-{k}", width="stretch", on_click=chef_ask, args=(question,))
    for turn in history:
        if isinstance(turn, ChatReply):
            with st.chat_message("assistant", avatar=art(WAITER_ART + "_happy") or None):
                chef_reply(turn)
        else:
            with st.chat_message("user"):
                st.markdown(html.escape(str(turn.get("content", ""))))
    st.chat_input(f"Ask {WAITER} (Shift+Enter for a new line)", key="chef-chat-input", max_chars=MAX_QUESTION_CHARS,
                  on_submit=chef_ask)
    if history:
        st.button("Clear chat", key="chef-chat-clear", width="stretch",
                  on_click=st.session_state.update, kwargs={"chef_chat": []})


# ---------- The waiter: one button in the page's corner (med27-coder, 2026-12-02: the waiter talks to the guest, so
# the chat is his; one bubble, not two). The story of the dish last opened sits above the chat ----------
with st.container(key="walter-corner"), st.popover(f"Ask {WAITER}, your waiter"):
    st.markdown('<span class="walter-bubble"></span>', unsafe_allow_html=True)   # gives the bubble his colours
    picked = st.session_state.get("walter_dish")
    if picked is None:
        walter_face(st)
    else:
        with st.expander(f"About {picked[1]}", expanded=True):
            walter_panel(*picked)
    chef_panel()
    st.button("Change how I tell my stories", key="walter-corner-setup", width="stretch",
              on_click=st.session_state.update, kwargs={"walter_setup_open": True})
opened = st.session_state.pop("walter_open", None)   # "View recipe" on one of Walter's cards
if opened:
    hit = load_recipes()[load_recipes()["recipe_id"].astype(str) == opened[0]]
    if len(hit):
        dish_page(hit.iloc[0], opened[1])

# ---------- Footer: disclaimer and contributors ----------
REPO = "https://github.com/Chloe-Tu2/The-EverFlavor-AI"
CONTRIBUTORS = ["Chloe-Tu2", "Evaabou20", "med27-coder"]   # GitHub accounts of the team (Team EverGlow)
st.markdown(f"""
<footer class="site-footer">
  <div class="footer-title">Please read</div>
  <ul>
    <li><b>Not medical advice.</b> The checks read ingredient names and can miss things: a brand's recipe,
        cross-contact in a factory, or an ingredient written in an unusual way. With a serious allergy or a
        health condition, always read the product label and ask your doctor or dietitian.</li>
    <li><b>Diet labels are not certifications.</b> "Halal", "kosher" and the other diets mean the ingredients
        contain nothing the diet forbids; they cannot show how food was produced or certified.</li>
    <li><b>Some numbers are estimates.</b> Calories and protein marked as estimated are approximate.</li>
    <li><b>Nothing you enter is sent to us.</b> Your choices last while this page is open; recipes you save stay
        in this browser on this device (beta).</li>
  </ul>
  <div class="footer-title">Made by Team EverGlow</div>
  <div class="credits">{"".join(f'<a href="https://github.com/{name}" target="_blank" rel="noopener">@{name}</a>' for name in CONTRIBUTORS)}</div>
  <small>Version {__version__} (beta) · ITAI 2277 Capstone · <a href="{REPO}" target="_blank" rel="noopener">Project on GitHub</a> ·
  <a href="{REPO}/blob/main/LICENSE" target="_blank" rel="noopener">MIT License</a> · Recipe photos belong to their sources.</small>
  <div class="feedback"><a href="{html.escape(FEEDBACK["bug"])}" target="_blank" rel="noopener">Report a bug</a> ·
  <a href="{html.escape(FEEDBACK["idea"])}" target="_blank" rel="noopener">Suggest a feature</a> (beta: we read every one)</div>
</footer>
""", unsafe_allow_html=True)
