"""Q3 image completion, phase 0: free photos for the dishes of the countries the atlas counts as "no photo".

    python scripts/knowledge/photo_sources.py   # after atlas_health.py and image_queue.py

Those countries' dishes have no Wikidata image (P18), so `image_queue.py` finds nothing for them. Two other routes
lead to the same Wikimedia Commons files under the same rules: the lead image of the dish's own English Wikipedia
article (the API's page image) and the files in the dish's Commons category (Wikidata P373). Only file information
is read (licence, author, size, type); no image is downloaded and nothing is shown in the app. Each candidate must
pass `image_queue.check` (free licence, an author to credit, a photo type, at least 400 px, not a map or drawing).

Claude finds and queues; a person approves every photo (planner, Q3): the queue is for the photo pipeline to fetch
and for a person to check by eye, like every dish photo. Writes data/knowledge/media/photo_source_candidates.json
and docs/audits/photo_source_research.md.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "src"))

from image_queue import META, UA, check, commons_credit, fetch_meta
from quality_reports import save_md, table

KNOW = ROOT / "data" / "knowledge"
CACHE = ROOT / "data" / "raw" / "knowledge_cache" / "photo_sources.json"
OUT = KNOW / "media" / "photo_source_candidates.json"
PER_CATEGORY = 6   # the first files of a dish's Commons category, enough to find one that passes


def wikipedia_title(d: dict) -> str | None:
    for s in d.get("sources", []):
        url = s.get("url", "")
        if "en.wikipedia.org/wiki/" in url:
            return unquote(url.rsplit("/wiki/", 1)[1]).replace("_", " ")
    return None


def api(session: requests.Session, url: str, params: dict) -> dict:
    r = session.get(url, timeout=60, params={**params, "format": "json", "formatversion": 2})
    r.raise_for_status()
    time.sleep(1)
    return r.json()


def lead_images(session: requests.Session, titles: list[str], cache: dict) -> dict[str, str]:
    """Article title -> its lead image file name (Wikipedia's page image), 25 titles per request."""
    todo = [t for t in titles if f"lead:{t}" not in cache]
    for i in range(0, len(todo), 25):
        j = api(session, "https://en.wikipedia.org/w/api.php", {
            "action": "query", "titles": "|".join(todo[i:i + 25]), "prop": "pageimages", "piprop": "name",
            "redirects": 1})
        q = j.get("query", {})
        back = {n["to"]: n["from"] for n in q.get("normalized", []) + q.get("redirects", [])}
        for t in todo[i:i + 25]:
            cache[f"lead:{t}"] = ""
        for p in q.get("pages", []):
            title = p.get("title", "")
            while title in back:
                title = back[title]
            cache[f"lead:{title}"] = p.get("pageimage", "")
    return {t: cache[f"lead:{t}"] for t in titles if cache.get(f"lead:{t}")}


def commons_categories(qids: list[str]) -> dict[str, str]:
    """Dish qid -> its Commons category (Wikidata P373), cached SPARQL."""
    from everflavor.knowledge import _sparql
    out = {}
    values = " ".join(f"wd:{q}" for q in qids)
    for r in _sparql(f"SELECT ?d ?cat WHERE {{ VALUES ?d {{ {values} }} ?d wdt:P373 ?cat . }}",
                     ROOT / "data" / "raw" / "knowledge_cache" / "wikidata"):
        out[r["d"].rsplit("/", 1)[-1]] = r["cat"]
    return out


def category_files(session: requests.Session, category: str, cache: dict) -> list[str]:
    """The first files of a Commons category (no subcategories)."""
    key = f"cat:{category}"
    if key not in cache:
        j = api(session, "https://commons.wikimedia.org/w/api.php", {
            "action": "query", "list": "categorymembers", "cmtitle": "Category:" + category, "cmtype": "file",
            "cmlimit": PER_CATEGORY})
        cache[key] = [m["title"][5:] for m in j.get("query", {}).get("categorymembers", [])]
    return cache[key]


def main() -> None:
    debt = json.loads((KNOW / "atlas" / "atlas_debt.json").read_text(encoding="utf-8"))["countries"]
    targets = {r["country"] for r in debt if "no photo" in r["gaps"]}
    audit = json.loads((KNOW / "media" / "dish_media_audit.json").read_text(encoding="utf-8"))["dishes"]
    queued = json.loads((KNOW / "media" / "approved_image_queue.json").read_text(encoding="utf-8"))["dishes"]
    already = {r["dish_id"] for r in queued}
    dishes = {json.loads(line)["qid"]: json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8")}
    wanted = [a for a in audit if a["country"] in targets and a["best_level"] in ("placeholder", "family")
              and a["dish_id"] not in already]
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    titles = {a["dish_id"]: wikipedia_title(dishes.get(a["dish_id"], {})) for a in wanted}
    with requests.Session() as s:
        s.headers.update(UA)
        lead = lead_images(s, sorted({t for t in titles.values() if t}), cache)
        cats = commons_categories([a["dish_id"] for a in wanted])
        files = {q: category_files(s, c, cache) for q, c in cats.items()}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    options = {a["dish_id"]: ([("article lead image", lead[titles[a["dish_id"]]])] if lead.get(titles[a["dish_id"]] or "")
                              else []) + [("Commons category", f) for f in files.get(a["dish_id"], [])]
               for a in wanted}
    known = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    known = fetch_meta([f for opts in options.values() for _, f in opts], known)
    META.write_text(json.dumps(known, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8",
                    newline="\n")
    rows, none, reasons = [], [], Counter()
    for a in wanted:
        passing = []
        for route, f in options[a["dish_id"]]:
            why = check(f, known.get(f, {}))
            reasons.update(w.split(" (")[0] for w in why)
            if not why:
                passing.append((route, f))
        if not passing:
            none.append({"dish_id": a["dish_id"], "dish_name": a["dish_name"], "country": a["country"],
                         "tried": len(options[a["dish_id"]])})
            continue
        route, f = passing[0]   # the article's own lead image first: its editors chose it to show the dish
        m = known[f]
        rows.append({"dish_id": a["dish_id"], "dish_name": a["dish_name"], "country": a["country"],
                     "route": route, "commons_file": f, "file_page": m.get("file_page", ""),
                     "license": m["license"], "author": m["author"], "width": m["width"], "height": m["height"],
                     "credit": commons_credit(a["dish_name"], m["author"], m["license"]),
                     "other_candidates": [g for _, g in passing[1:]], "status": "queued_for_review"})
    rows.sort(key=lambda r: (r["country"], r["dish_name"]))
    reached = {r["country"] for r in rows}
    OUT.write_text(json.dumps({
        "about": ("Q3 phase 0: Commons photos for dishes of the 'no photo' countries, from the dish's Wikipedia lead "
                  "image or Commons category, passing the photo pipeline's rules. Not downloaded and not shown; a "
                  "person checks each one by eye before the app may show it."),
        "built_on": date.today().isoformat(), "by": "scripts/knowledge/photo_sources.py",
        "countries": len(targets), "dishes_asked": len(wanted), "queued": len(rows), "countries_reached": len(reached),
        "dishes": rows, "no_candidate": none}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    by_route = Counter(r["route"] for r in rows)
    lines = [f"# Photo source research (Q3 image completion, phase 0, {date.today().isoformat()})", "",
             (f"{len(targets)} countries have no verified dish photo and no cuisine photo. Their {len(wanted)} dishes "
              "without a photo or a queued Wikidata image were looked up by two more routes to the same Wikimedia "
              "Commons files: the lead image of the dish's English Wikipedia article and the dish's Commons category "
              "(Wikidata P373). From `scripts/knowledge/photo_sources.py`; file information only, nothing "
              "downloaded."), "",
             (f"**{len(rows)}** dishes have a candidate that passes the photo pipeline's rules (" +
              ", ".join(f"{n} from the {k}" for k, n in by_route.items()) + f"), reaching **{len(reached)}** of the "
              f"{len(targets)} countries. They are queued in `data/knowledge/media/photo_source_candidates.json`; a "
              "person checks each photo by eye before the app shows it (planner, Q3)."), "",
             "## Queued, by country", ""]
    lines += table(["Country", "Dish", "Route", "Licence", "File"],
                   [[r["country"], r["dish_name"], r["route"], r["license"], f"[{r['commons_file']}]({r['file_page']})"]
                    for r in rows])
    lines += ["", "## Why candidates failed the rules", ""]
    lines += table(["Reason", "Files"], [[k, n] for k, n in reasons.most_common()]) if reasons else ["None."]
    lines += ["", "## Countries still without a candidate", "",
              ", ".join(sorted(targets - reached)) or "None."]
    save_md("photo_source_research.md", lines)
    print(f"{len(wanted)} dishes in {len(targets)} no-photo countries; {len(rows)} queued "
          f"({dict(by_route)}), {len(reached)} countries reached")


if __name__ == "__main__":
    main()
