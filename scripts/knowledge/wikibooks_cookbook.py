"""Wikibooks Cookbook (review item 44): recipes from the official Wikibooks dump, kept as written, with their credit.

The English Wikibooks Cookbook is CC BY-SA (credit: "Wikibooks contributors" and the page link). Its recipe pages
write amounts with units ("1 cup (240 ml) bulgur"), servings, a time and numbered steps, which is what our recipes
lack (no source we hold keeps measurements). This script reads the official dump (no scraping), parses each recipe
page and measures how complete it is, then matches page titles to our atlas dishes. Review item 44 was answered by
med27-coder (2026-12-03): matched recipes are adopted with their credit (adopt(), wikibooks_recipes.jsonl).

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
STEP_TEMP = re.compile(r"\b\d{2,3}\s*(?:°\s*|degrees?\s*)(?:F|C|Fahrenheit|Celsius)?\b|\b\d{3}\s*[FC]\b|"
                       r"\bgas mark\s*\d+", re.IGNORECASE)   # as a step writes it: "180 °C", "350F", "gas mark 4"
DURATION = re.compile(r"\b\d+(?:[.,]\d+)?(?:\s*(?:-|–|to)\s*\d+(?:[.,]\d+)?)?\s*(?:minutes?|mins?|hours?|hrs?|"
                      r"seconds?|secs?)\b", re.IGNORECASE)   # "20 minutes", "1-2 hours"
RANGE = re.compile(r"\d\s*(?:-|–|to)\s*\d")
PREP_KEYS = ("prep_time", "prep", "preparation time", "preparation")
COOK_KEYS = ("cook_time", "cook", "cooking time", "cooking")
ADOPTED = KNOW / "wikibooks_recipes.jsonl"
CREDIT = "Wikibooks contributors, Cookbook"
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


def single_minutes(value: str | None) -> float | None:
    """Minutes of a time written as one value; None for a range ("3.5-4 h" stays as written, no end is picked)."""
    return None if not value or RANGE.search(value) else minutes(value)


def times_as_written(*templates: dict[str, str]) -> dict[str, str | None]:
    """The total, prep and cook times as the page writes them, from the template fields ("prep_time", "cook") or a
    labelled time ("Prep: 30 min; Cook: 3.5-4 h; Total: 4-5 h"). The first template that gives one wins; a time
    the page does not give stays None (never worked out from the others)."""
    out: dict[str, str | None] = {"total": None, "prep": None, "cook": None}
    for p in templates:
        time = plain(p.get("time", ""))
        labelled = {k.lower(): v.strip() for k, v in re.findall(r"\b(prep|cook|total)\w*\s*:\s*([^;]+)", time, re.IGNORECASE)}
        found = {"prep": next((plain(p[k]) for k in PREP_KEYS if p.get(k)), None) or labelled.get("prep"),
                 "cook": next((plain(p[k]) for k in COOK_KEYS if p.get(k)), None) or labelled.get("cook"),
                 "total": labelled.get("total") or (time if time and not labelled else None)}
        for k, v in found.items():
            if out[k] is None and v and re.search(r"\d", v):
                out[k] = v
    return out


def step_details(steps: list[str]) -> list[dict[str, list[str]]]:
    """Per step, the times and temperatures it writes ("simmer 20 minutes", "bake at 180 °C"), as written."""
    return [{"times": [m.group(0) for m in DURATION.finditer(s)],
             "temperatures": [m.group(0).strip() for m in STEP_TEMP.finditer(s)]} for s in steps]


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
    written = times_as_written(summary, infobox)
    per_step = step_details(steps)
    return {
        "title": title, "name": name, "url": "https://en.wikibooks.org/wiki/" + title.replace(" ", "_"),
        "licence": LICENCE, "ingredients": ingredients, "measured_lines": measured, "steps": steps,
        "step_details": per_step,
        "servings": serves["summary"] or serves["infobox"], "yield": plain(summary.get("yield", "")) or None,
        "time_written": written, "minutes": single_minutes(written["total"]),
        "prep_minutes": single_minutes(written["prep"]), "cook_minutes": single_minutes(written["cook"]),
        "temperatures": list(dict.fromkeys(t for s in per_step for t in s["temperatures"])),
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


def adopt(recipes: list[dict], matched: dict[str, list[str]]) -> list[dict]:
    """Review item 44, answered by med27-coder (2026-12-03): Wikibooks recipes are shown with their credit. Kept: a
    page matched to an atlas dish, with ingredients and numbered steps, not tagged "Incomplete recipe". Every value
    is as the page writes it; a servings or time conflict inside the page empties that field and is listed, none
    picked. Writes data/knowledge/wikibooks_recipes.jsonl (CC BY-SA 4.0, each row with its credit and link)."""
    qids: dict[str, list[str]] = {}
    for qid, titles in matched.items():
        for t in titles:
            qids.setdefault(t, []).append(qid)
    rows = []
    for r in recipes:
        if r["title"] not in qids or r["incomplete"] or not r["ingredients"] or not r["steps"]:
            continue
        clash = " ".join(r["conflicts"])
        timed = "time:" not in clash
        rows.append({
            "qids": sorted(qids[r["title"]]), "title": r["title"], "name": r["name"], "url": r["url"],
            "licence": LICENCE, "credit": CREDIT, "ingredients": r["ingredients"], "measured": is_measured(r),
            "steps": r["steps"], "step_details": r["step_details"],
            "servings": r["servings"] if "servings:" not in clash else None, "yield": r["yield"],
            "time_written": r["time_written"] if timed else {"total": None, "prep": None, "cook": None},
            "minutes": r["minutes"] if timed else None, "prep_minutes": r["prep_minutes"] if timed else None,
            "cook_minutes": r["cook_minutes"] if timed else None, "temperatures": r["temperatures"],
            "conflicts": r["conflicts"], "origin": r["origin"]})
    rows.sort(key=lambda x: x["title"])
    with ADOPTED.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return rows


def main(dump: str) -> None:
    recipes = read_dump(Path(dump))
    OUT_RAW.parent.mkdir(parents=True, exist_ok=True)
    with OUT_RAW.open("w", encoding="utf-8", newline="\n") as f:
        for r in recipes:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    matched = match_dishes(recipes)
    adopted = adopt(recipes, matched)
    adopted_dishes = {q for r in adopted for q in r["qids"]}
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
        "with_time": sum(any(r["time_written"].values()) for r in recipes),
        "with_prep_or_cook_time": sum(bool(r["time_written"]["prep"] or r["time_written"]["cook"]) for r in recipes),
        "with_step_times": sum(any(s["times"] for s in r["step_details"]) for r in recipes),
        "with_temperature": sum(bool(r["temperatures"]) for r in recipes),
        "tagged_incomplete": sum(r["incomplete"] for r in recipes),
        "with_conflicts": sum(bool(r["conflicts"]) for r in recipes),
        "measured_steps_servings": len(full), "atlas_dishes_matched": len(matched),
        "atlas_dishes_with_a_full_candidate": len(candidates),
        "adopted_recipes": len(adopted), "adopted_dishes": len(adopted_dishes),
        "adopted_measured": sum(r["measured"] for r in adopted),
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
    lines = [f"# Wikibooks Cookbook: recipes for our atlas ({date.today().isoformat()})", "",
             (f"From the official dump `{Path(dump).name}` (no scraping), read by `scripts/knowledge/wikibooks_cookbook.py`. "
              f"Licence {LICENCE}: each recipe carries its page link and the credit. **Review item 44 answered: adopted (below); "
              "values as written, never filled in.**"), "",
             "## What the recipe pages hold", ""]
    lines += table(["Measure", "Pages"], [
        ["recipe pages", n["pages"]], ["with ingredients", n["with_ingredients"]],
        [f"measured ({MEASURED_SHARE:.0%} of the lines with an amount, {MIN_INGREDIENTS} lines or more)", n["measured"]],
        ["with numbered steps", n["with_steps"]], ["with servings (as written; a range stays a range)", n["with_servings"]],
        ["with a yield but no servings", n["with_yield_only"]],
        ["with a time (as written; a range stays a range)", n["with_time"]],
        ["with a prep or a cook time of its own", n["with_prep_or_cook_time"]],
        ["with a time written in at least one step", n["with_step_times"]],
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
    lines += ["", "## Adopted (review item 44, med27-coder, 2026-12-03)", "",
              (f"**{n['adopted_recipes']:,}** Wikibooks recipes ({n['adopted_measured']:,} measured) now give "
               f"**{n['adopted_dishes']:,}** atlas dishes a recipe with its credit: pages matched to a dish, with "
               "ingredients and numbered steps, not tagged incomplete. They are in `data/knowledge/wikibooks_recipes.jsonl` "
               "(CC BY-SA 4.0). Every value is as the page writes it: the total, prep and cook times, each step's "
               "times and temperatures. One total time counts for prep and cook when the page gives no split; the "
               "split is never worked out. A conflict inside a page empties that field."), "",
              "## Conflicts inside a page (kept for review, none picked)", ""]
    lines += table(["Page", "Conflict"], [[f"[{c['title']}]({c['url']})", "; ".join(c["conflicts"])]
                                          for c in json.loads(OUT_JSON.read_text(encoding="utf-8"))["conflicts"][:25]])
    lines += ["", "## Cuisine categories with the most recipe pages", ""]
    lines += table(["Category", "Pages"], [[c, k] for c, k in cats.most_common(20)])
    save_md("wikibooks_cookbook.md", lines)
    print(json.dumps(numbers))


if __name__ == "__main__":
    main(sys.argv[1])
