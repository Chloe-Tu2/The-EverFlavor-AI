"""Wikibooks Cookbook audit (review item 44 evidence): what the official Wikibooks dump could add to our recipes.

The English Wikibooks Cookbook is CC BY-SA (credit: "Wikibooks contributors" and the page link). Its recipe pages
write amounts with units ("1 cup (240 ml) bulgur"), servings, a time and numbered steps, which is what our recipes
lack (no source we hold keeps measurements). This script reads the official dump (no scraping), parses each recipe
page and measures how complete it is, then matches page titles to our atlas dishes. **Audit only:** no recipe is
added to the app and no source is adopted; that is review item 44, the team's decision.

    python -I scripts/knowledge/wikibooks_cookbook.py data/raw/wikibooks/enwikibooks-<date>-pages-articles.xml.bz2

The dump is downloaded by hand from https://dumps.wikimedia.org/enwikibooks/ into data/raw/wikibooks/ (git-ignored).
Writes:
- data/raw/wikibooks/cookbook_recipes.jsonl (local only): one parsed recipe per line, with its credit.
- data/knowledge/quality/wikibooks_cookbook.json and docs/audits/wikibooks_cookbook.md: counts only, no recipe text.

Rules (recipe accuracy charter, 2026-12-02): values are read as written, never filled in. A page whose two recipe
templates give different servings or times is a conflict: both values are kept and listed for review, none is
picked. A page the Wikibooks editors tagged "Incomplete recipe" is counted apart.
"""
from __future__ import annotations

import bz2
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))

from quality_reports import save_md, table

KNOW = ROOT / "data" / "knowledge"
OUT_RAW = ROOT / "data" / "raw" / "wikibooks" / "cookbook_recipes.jsonl"
OUT_JSON = KNOW / "quality" / "wikibooks_cookbook.json"
MW = "{http://www.mediawiki.org/xml/export-0.11/}"
COOKBOOK_NS = "102"
LICENCE = "CC BY-SA 4.0 (Wikibooks contributors)"
MEASURED_SHARE = 0.75   # a recipe counts as measured when at least this share of its ingredient lines has an amount
MIN_INGREDIENTS = 3

UNITS = (r"cups?|c\.|tablespoons?|tbsps?|tbs|tsps?|teaspoons?|t\.|ml|millilit(?:er|re)s?|l|lit(?:er|re)s?|dl|cl|"
         r"g|grams?|kg|kilograms?|oz|ounces?|lbs?|pounds?|pinch(?:es)?|dash(?:es)?|cloves?|cans?|tins?|sticks?|"
         r"slices?|bunch(?:es)?|handfuls?|sprigs?|heads?|pieces?|pkgs?|packages?|qt|quarts?|pints?|pt|fl\.? ?oz")
NUMBER = r"(?:\d+(?:[.,]\d+)?(?:\s*[-–/]\s*\d+(?:[.,]\d+)?)?|[¼-¾⅐-⅞])"
AMOUNT = re.compile(rf"(?:^|\W){NUMBER}\s*(?:{UNITS})?(?:\W|$)", re.IGNORECASE)
TEMP = re.compile(r"(\d{2,3})\s*(?:°|\s?degrees?)\s*(F|C|Fahrenheit|Celsius)\b", re.IGNORECASE)
HEADING = re.compile(r"^(=+)\s*(.*?)\s*\1\s*$", re.MULTILINE)
STEP_SECTIONS = ("procedure", "directions", "method", "preparation", "instructions", "steps")
LINK = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]")
EXTERNAL = re.compile(r"\[https?://\S+\s+([^\]]*)\]")


def plain(text: str) -> str:
    """Wiki markup to plain words: links to their label, bold and italics dropped."""
    text = EXTERNAL.sub(r"\1", text)
    text = LINK.sub(r"\1", text)
    text = re.sub(r"\[\[https?://\S+\s+([^\]]*)\]\]", r"\1", text)
    return re.sub(r"'{2,}|<[^>]+>", "", text).strip()


def template(text: str, name: str) -> dict[str, str]:
    """The parameters of the first {{name ...}} template (case ignored), as written."""
    found = re.search(r"\{\{\s*" + name + r"\s*(\|.*?)\}\}", text, re.IGNORECASE | re.DOTALL)
    if not found:
        return {}
    params = {}
    for part in re.split(r"\n\s*\|", "\n" + found.group(1).lstrip("|")):
        key, _, value = part.partition("=")
        if _ and key.strip():
            params[key.strip().lower()] = value.strip()
    return params


def sections(text: str) -> dict[str, str]:
    """Heading (lower case) -> its text up to the next heading."""
    marks = list(HEADING.finditer(text))
    return {m.group(2).strip().lower(): text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
            for i, m in enumerate(marks)}


def ingredient_lines(section: str) -> list[str]:
    """Bulleted lines, or the rows of an ingredient table (name, count, volume, weight)."""
    lines = [plain(s[1:]) for s in section.splitlines() if s.startswith("*") and plain(s[1:])]
    if lines:
        return lines
    rows = []
    for row in re.split(r"\n\|-", section):
        cells = [plain(c) for c in re.split(r"\|\||\n\|", row) if c.strip() and not c.strip().startswith(("{|", "!", "|}"))]
        cells = [c.strip("| ") for c in cells if c.strip("| ") and c.strip("| ") not in ("—", "-")]
        if len(cells) > 1:
            rows.append(" ".join(cells[1:]) + " " + cells[0])
    return rows


def minutes(value: str) -> float | None:
    """Minutes from a written time ("1 hour 30 minutes", "1hr 30 minutes", "45 min"); None when it cannot be read."""
    text = value.lower()
    hours = re.search(r"(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hours?)\b", text)
    mins = re.search(r"(\d+)\s*(?:m|min|mins|minutes?)\b", text)
    if not hours and not mins:
        return None
    total = (float(hours.group(1)) * 60 if hours else 0) + (int(mins.group(1)) if mins else 0)
    return total or None


def servings(value: str) -> str | None:
    """Servings as written ("4", "4-6", "Serves 2-3"), or None without a number. A range stays a range: no end of
    it is picked."""
    text = plain(value or "")
    return text if re.search(r"\d", text) else None


def parse(title: str, text: str) -> dict | None:
    """One recipe page, as written; None for pages that are not recipes."""
    summary, infobox = template(text, "recipe summary"), template(text, "recipe")
    parts = sections(text)
    ingredients = ingredient_lines(next((v for k, v in parts.items() if k.startswith("ingredient")), ""))
    step_text = next((v for k, v in parts.items() if k.startswith(STEP_SECTIONS)), "")
    steps = [plain(s.lstrip("#").strip()) for s in step_text.splitlines() if s.startswith("#")]
    if not summary and not ingredients:
        return None
    serves = {k: servings(p.get("servings", "")) for k, p in (("summary", summary), ("infobox", infobox))}
    times = {k: minutes(p.get("time", "")) for k, p in (("summary", summary), ("infobox", infobox))}
    def shown(v: object) -> str:
        return f"{v:g} min" if isinstance(v, float) else str(v)

    conflicts = [f"{field}: {shown(vals['summary'])} vs {shown(vals['infobox'])}" for field, vals in
                 (("servings", serves), ("time", times)) if vals["summary"] and vals["infobox"]
                 and vals["summary"] != vals["infobox"]]
    measured = sum(bool(AMOUNT.search(line)) for line in ingredients)
    name = re.sub(r"\s+(?:[IVX]+|\(.*\))$", "", title.removeprefix("Cookbook:")).strip()
    return {
        "title": title, "name": name, "url": "https://en.wikibooks.org/wiki/" + title.replace(" ", "_"),
        "licence": LICENCE, "ingredients": ingredients, "measured_lines": measured, "steps": steps,
        "servings": serves["summary"] or serves["infobox"], "yield": plain(summary.get("yield", "")) or None,
        "minutes": times["summary"] or times["infobox"],
        "temperatures": sorted({f"{n} {u[0].upper()}" for n, u in TEMP.findall(" ".join(steps))}),
        "origin": plain(summary.get("origin", "") or infobox.get("region", "")),
        "categories": re.findall(r"\[\[Category:\s*([^\]|]+)", text), "conflicts": conflicts,
        "incomplete": bool(re.search(r"\{\{\s*incomplete recipe", text, re.IGNORECASE))}


def read_dump(path: Path) -> list[dict]:
    """The dump's Cookbook recipe pages, parsed. The dump is Wikimedia's own export; Python's expat parser does not
    load external entities and limits entity expansion, so the standard library parser is used (no new dependency)."""
    recipes = []
    with bz2.open(path) as f:
        for _, el in ET.iterparse(f, events=("end",)):  # noqa: S314 - official Wikimedia dump, see the docstring
            if el.tag != MW + "page":
                continue
            title, ns = el.findtext(MW + "title") or "", el.findtext(MW + "ns")
            text = el.findtext(f"{MW}revision/{MW}text") or ""
            if ns == COOKBOOK_NS and el.find(MW + "redirect") is None and not text.lower().startswith("#redirect"):
                recipe = parse(title, text)
                if recipe:
                    recipes.append(recipe)
            el.clear()
    return recipes


def is_measured(r: dict) -> bool:
    n = len(r["ingredients"])
    return n >= MIN_INGREDIENTS and r["measured_lines"] / n >= MEASURED_SHARE


def key(name: str) -> str:
    return re.sub(r"[^\w]+", " ", re.sub(r"\s*\(.*?\)", "", name).casefold()).strip()


def match_dishes(recipes: list[dict]) -> dict[str, list[str]]:
    """Atlas dish QID -> the titles of Wikibooks recipes with the same name (exact, after case and punctuation)."""
    dishes = [json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8")]
    by_key: dict[str, list[str]] = {}
    for d in dishes:
        if d.get("kind") == "dish":
            for n in {d["name"], *d.get("aliases", [])}:
                by_key.setdefault(key(n), []).append(d["qid"])
    out: dict[str, list[str]] = {}
    for r in recipes:
        for qid in set(by_key.get(key(r["name"]), [])):
            out.setdefault(qid, []).append(r["title"])
    return out


def main(dump: str) -> None:
    recipes = read_dump(Path(dump))
    OUT_RAW.parent.mkdir(parents=True, exist_ok=True)
    with OUT_RAW.open("w", encoding="utf-8", newline="\n") as f:
        for r in recipes:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    matched = match_dishes(recipes)
    debt = {r["qid"]: r for r in json.loads((KNOW / "quality" / "recipe_debt.json").read_text(encoding="utf-8"))["rows"]}
    by_title = {r["title"]: r for r in recipes}
    full = [r for r in recipes if is_measured(r) and r["steps"] and r["servings"] and not r["incomplete"]]
    candidates = sorted({q for q, ts in matched.items() if any(by_title[t] in full for t in ts)})
    from_level = Counter(debt[q]["level"] for q in candidates if q in debt)
    cats = Counter(c.strip() for r in recipes for c in r["categories"]
                   if c.strip().endswith(" recipes") and not c.startswith(("Recipes", "Recipe")))
    numbers = {
        "pages": len(recipes), "with_ingredients": sum(bool(r["ingredients"]) for r in recipes),
        "measured": sum(is_measured(r) for r in recipes), "with_steps": sum(bool(r["steps"]) for r in recipes),
        "with_servings": sum(bool(r["servings"]) for r in recipes),
        "with_yield_only": sum(bool(r["yield"]) and not r["servings"] for r in recipes),
        "with_time": sum(bool(r["minutes"]) for r in recipes),
        "with_temperature": sum(bool(r["temperatures"]) for r in recipes),
        "tagged_incomplete": sum(r["incomplete"] for r in recipes),
        "with_conflicts": sum(bool(r["conflicts"]) for r in recipes),
        "measured_steps_servings": len(full), "atlas_dishes_matched": len(matched),
        "atlas_dishes_with_a_full_candidate": len(candidates),
        "candidates_by_current_level": {str(k): from_level[k] for k in sorted(from_level)}}
    OUT_JSON.write_text(json.dumps({
        "by": "scripts/knowledge/wikibooks_cookbook.py", "built_on": date.today().isoformat(),
        "dump": Path(dump).name, "licence": LICENCE, "measured_rule": f"at least {MIN_INGREDIENTS} ingredient lines, "
        f"{MEASURED_SHARE:.0%} of them with an amount", "numbers": numbers,
        "conflicts": [{"title": r["title"], "url": r["url"], "conflicts": r["conflicts"]} for r in recipes if r["conflicts"]],
        "candidates": [{"qid": q, "dish": debt.get(q, {}).get("dish", ""), "country": debt.get(q, {}).get("country", ""),
                        "level_now": debt.get(q, {}).get("level", 0), "pages": matched[q]} for q in candidates]},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    n = numbers
    lines = [f"# Wikibooks Cookbook: what it could add to our recipes ({date.today().isoformat()})", "",
             (f"From the official dump `{Path(dump).name}` (no scraping), read by `scripts/knowledge/wikibooks_cookbook.py`. "
              f"Licence {LICENCE}: each recipe would carry its page link and the credit. **Evidence for review item 44 "
              "only:** nothing is added to the app; adopting the source is the team's decision."), "",
             "## What the recipe pages hold", ""]
    lines += table(["Measure", "Pages"], [
        ["recipe pages", n["pages"]], ["with ingredients", n["with_ingredients"]],
        [f"measured ({MEASURED_SHARE:.0%} of the lines with an amount, {MIN_INGREDIENTS} lines or more)", n["measured"]],
        ["with numbered steps", n["with_steps"]], ["with servings (as written; a range stays a range)", n["with_servings"]],
        ["with a yield but no servings", n["with_yield_only"]],
        ["with a time (one total time, not prep and cook apart)", n["with_time"]],
        ["with an oven or frying temperature in the steps", n["with_temperature"]],
        ["tagged \"Incomplete recipe\" by Wikibooks editors", n["tagged_incomplete"]],
        ["with conflicting servings or times inside the page", n["with_conflicts"]],
        ["measured, with steps and servings, not tagged incomplete", n["measured_steps_servings"]]])
    lines += ["", "## Against our atlas", "",
              (f"{n['atlas_dishes_matched']:,} atlas dishes have a Wikibooks recipe of the same name; "
               f"**{n['atlas_dishes_with_a_full_candidate']:,}** have one that is measured, with steps and servings. "
               "By the level of their best recipe today:"), ""]
    lines += table(["Level now", "Dishes with a full Wikibooks candidate"],
                   [[k, v] for k, v in n["candidates_by_current_level"].items()])
    lines += ["", ("Level 5 also needs a prep and a cook time; Wikibooks pages give one total time, so a candidate "
                   "reaches level 5 only with the team's rule on total time (a question for item 44)."), "",
              "## Conflicts inside a page (kept for review, none picked)", ""]
    lines += table(["Page", "Conflict"], [[f"[{c['title']}]({c['url']})", "; ".join(c["conflicts"])]
                                          for c in json.loads(OUT_JSON.read_text(encoding="utf-8"))["conflicts"][:25]])
    lines += ["", "## Cuisine categories with the most recipe pages", ""]
    lines += table(["Category", "Pages"], [[c, k] for c, k in cats.most_common(20)])
    save_md("wikibooks_cookbook.md", lines)
    print(json.dumps(numbers))


if __name__ == "__main__":
    main(sys.argv[1])
