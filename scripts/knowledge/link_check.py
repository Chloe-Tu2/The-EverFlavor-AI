"""Link accuracy (recipe accuracy charter, 2026-12-02): do the links we show open, and do they point at the same dish
or recipe? Audit only: no link is changed or replaced, a dead or mismatched one is listed for review.

    python -I scripts/knowledge/link_check.py [recipes per source, default 150] [--saved: rebuild from the last run]

- Each atlas dish's main Wikipedia article ("quick" link): checked through the MediaWiki API, 50 titles a request
  (one request a second). A missing article is dead; a redirect to an article with another name is listed as
  "redirects elsewhere" for a person to judge (often a rename, sometimes a different subject).
- Recipe links (Hugging Face and TheMealDB give one per recipe; Food.com and CulinaryDB give none): a random sample
  per source, one request a second, status only (a HEAD request, or a GET whose body is not read). A recipe link that
  ends on the site's home or search page is "redirected away".

Requests carry a descriptive User-Agent, and nothing from the pages is stored. The full results stay local in
data/raw/link_check/ (git-ignored); the counts go to data/knowledge/quality/link_check.json and
docs/audits/link_check.md.
"""
from __future__ import annotations

import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))

from quality_reports import save_md, table

KNOW = ROOT / "data" / "knowledge"
DATA = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw" / "link_check"
AGENT = "EverFlavor-link-check/0.1 (student capstone project; link status only)"
API = "https://en.wikipedia.org/w/api.php"
PAUSE = 1.0
SPLITS = ("train", "val", "test")


def get(url: str, method: str = "GET", timeout: int = 20) -> tuple[int, str]:
    """(status, final URL) of one request; 0 and the error text when it fails before a status."""
    if not url.startswith(("https://", "http://")):
        return 0, "not an http(s) link"
    request = urllib.request.Request(url, method=method, headers={"User-Agent": AGENT})  # noqa: S310 - checked above
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 - http(s) links only
            return response.status, response.geturl()
    except urllib.error.HTTPError as e:
        return e.code, url
    except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
        return 0, str(e)[:80]


def wiki_title(url: str) -> str:
    return urllib.parse.unquote(url.rsplit("/wiki/", 1)[-1]).replace("_", " ")


def api_query(url: str, tries: int = 6) -> dict:
    """One Wikipedia API answer; on "too many requests" or a server error it waits (Retry-After, else longer each
    time) and asks again."""
    for attempt in range(tries):
        request = urllib.request.Request(url, headers={"User-Agent": AGENT})  # noqa: S310 - fixed https API
        try:
            with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310 - the Wikipedia API
                return json.loads(response.read())["query"]
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500 or attempt == tries - 1:
                raise
            wait = e.headers.get("Retry-After")
            time.sleep(int(wait) if wait and wait.isdigit() else 15 * (attempt + 1))
    raise RuntimeError("unreachable")


def check_wikipedia(titles: list[str]) -> dict[str, dict]:
    """Title -> {"state": ok | missing | redirects elsewhere, "to": the final title}."""
    out: dict[str, dict] = {}
    for i in range(0, len(titles), 50):
        batch = titles[i:i + 50]
        query = urllib.parse.urlencode({"action": "query", "format": "json", "redirects": 1, "titles": "|".join(batch)})
        data = api_query(f"{API}?{query}")
        moved = {n["from"]: n["to"] for n in data.get("normalized", [])}
        redirects = {r["from"]: r["to"] for r in data.get("redirects", [])}
        missing = {p["title"] for p in data.get("pages", {}).values() if "missing" in p or "invalid" in p}
        for t in batch:
            norm = moved.get(t, t)
            final = redirects.get(norm, norm)
            state = "missing" if final in missing else "redirects elsewhere" if final != norm else "ok"
            out[t] = {"state": state, "to": final}
        time.sleep(3 * PAUSE)
    return out


def check_recipe(url: str) -> str:
    status, final = get(url, "HEAD")
    if status in (403, 405, 0):          # some sites refuse HEAD: one GET, body not read
        time.sleep(3 * PAUSE)
        status, final = get(url)
    if status == 0:
        return "unreachable"
    if status >= 400:
        return f"dead ({status})"
    path = urllib.parse.urlparse(final).path.strip("/")
    if not path or "search" in final.lower() or path == urllib.parse.urlparse(url).netloc:
        return "redirected away"
    return "ok"


def kind(state: str) -> str:
    """A link's state in the report: only 404 and 410 say the page is gone; 403 and 429 are the site refusing an
    automated check (not judged); other errors and no answer are "error or unreachable"."""
    if state.startswith("dead"):
        code = int(state.split("(")[1].rstrip(")"))
        return "gone (404, 410)" if code in (404, 410) else "refused the check (403, 429)" if code in (403, 429) \
            else "error or unreachable"
    return "error or unreachable" if state == "unreachable" else state


def main(per_source: int = 150, saved: bool = False) -> None:
    """Check the links (or, with saved, rebuild the report from the last local results without any request)."""
    RAW.mkdir(parents=True, exist_ok=True)
    dishes = [json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8")]
    quick = {d["qid"]: next((link["url"] for link in d.get("learn_more", []) if link.get("level") == "quick"), None)
             for d in dishes if d.get("kind") == "dish"}
    recipes = pd.concat([pd.read_parquet(DATA / f"recipes_{s}.parquet", columns=["recipe_id", "source", "url"])
                         for s in SPLITS], ignore_index=True)
    recipes = recipes[recipes.url.astype(str).str.startswith("http")]
    if saved:
        old = json.loads((RAW / "results.json").read_text(encoding="utf-8"))
        wiki, results = old["wikipedia"], old["recipes"]
    else:
        titles = sorted({wiki_title(u) for u in quick.values() if u and "wikipedia.org/wiki/" in u})
        wiki = check_wikipedia(titles)
        rng = random.Random(20261202)
        results = []
        for source, g in recipes.groupby("source"):
            urls = g.url.astype(str).tolist()
            for url in rng.sample(urls, min(per_source, len(urls))):
                results.append({"source": source, "url": url, "state": check_recipe(url)})
                time.sleep(PAUSE)
        (RAW / "results.json").write_text(json.dumps({"wikipedia": wiki, "recipes": results}, ensure_ascii=False,
                                                     indent=1), encoding="utf-8")
    wiki_counts = pd.Series([v["state"] for v in wiki.values()]).value_counts().to_dict()
    recipe_counts: dict[str, dict[str, int]] = {}
    for r in results:
        state = kind(r["state"])
        recipe_counts.setdefault(r["source"], {}).setdefault(state, 0)
        recipe_counts[r["source"]][state] += 1
    elsewhere = sorted((t, v["to"]) for t, v in wiki.items() if v["state"] == "redirects elsewhere")
    numbers = {"dish_articles_checked": len(wiki), "dish_articles": wiki_counts,
               "dishes_without_an_article_link": sum(1 for u in quick.values() if not u),
               "recipe_links_with_a_link": {str(k): int(v) for k, v in recipes.source.value_counts().items()},
               "recipe_links_sampled": recipe_counts}
    (KNOW / "quality" / "link_check.json").write_text(json.dumps(
        {"by": "scripts/knowledge/link_check.py", "built_on": date.today().isoformat(), "numbers": numbers,
         "dead_dish_articles": sorted(t for t, v in wiki.items() if v["state"] == "missing"),
         "redirects_elsewhere": [{"from": a, "to": b} for a, b in elsewhere],
         "dead_or_away_recipe_links": [r for r in results if r["state"] != "ok"]},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    lines = [f"# Link accuracy ({date.today().isoformat()})", "",
             ("Do the links we show open, and do they point at the same dish or recipe? From "
              "`scripts/knowledge/link_check.py`: link status only, one request a second, nothing from the pages kept. "
              "**Audit only:** no link is changed; dead and mismatched ones are listed in "
              "`data/knowledge/quality/link_check.json` for review."), "",
             "## Dish articles (every atlas dish's main Wikipedia link)", ""]
    lines += table(["State", "Articles"], [[k, v] for k, v in sorted(wiki_counts.items())])
    lines += ["", (f"{numbers['dishes_without_an_article_link']:,} dishes have no main article link. \"Redirects "
                   "elsewhere\" is often a renamed article, sometimes a different subject (a dish sent to its "
                   "cuisine's page): a person judges each."), "", "### First redirects to judge", ""]
    lines += table(["Our link", "Wikipedia sends it to"], [[a, b] for a, b in elsewhere[:25]])
    lines += ["", f"## Recipe links (a random sample of up to {per_source} per source)", "",
              ("Food.com and CulinaryDB give no link per recipe, so their recipes cannot be checked; that is "
               "their provenance gap ([recipe_provenance.md](recipe_provenance.md))."), ""]
    states = sorted({s for c in recipe_counts.values() for s in c})
    lines += table(["Source", "Recipes with a link", *states],
                   [[s, numbers["recipe_links_with_a_link"].get(s, 0), *[c.get(k, 0) for k in states]]
                    for s, c in recipe_counts.items()])
    save_md("link_check.md", lines)
    print(json.dumps(numbers))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--saved"]
    main(int(args[0]) if args else 150, saved="--saved" in sys.argv)
