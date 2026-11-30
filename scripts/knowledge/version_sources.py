"""Walter debt, phase 0: could a dish's own Wikipedia article answer "its versions" where Wikidata cannot?
Audit only: nothing is written into the knowledge and Walter says nothing new.

    python scripts/knowledge/version_sources.py   # before walter_gaps.py (which reads dish_versions.json)

Walter's fifth question ("its versions") is answered today only from Wikidata's subclass links (P279), which give
250 of our 3,868 dishes a version. Many dish articles have their own "Variations", "Regional variations",
"Varieties" or "Types" section. This reads the articles the story fetch already cached (no new request) and
counts, for the dishes without a version, how many have such a section, with its first sentence as an example.
Review item 42 (med27-coder, 2026-11-30): yes, such a section answers "its versions", in the section's own words
with its credit, never a model's summary; "Similar dishes" and "Related dishes" sections are left out (they answer
another question). Writes docs/audits/version_source_research.md, data/knowledge/quality/version_source_candidates.json
(every candidate) and data/knowledge/dish_versions.json (the accepted ones, which Walter and the dish page use).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))

from quality_reports import read, save_md, table

KNOW = ROOT / "data" / "knowledge"
CACHE = ROOT / "data" / "raw" / "knowledge_cache" / "wikipedia"
VERSION_SECTIONS = re.compile(r"variation|variant|version|varieties|variety|types|kinds|styles|regional|by country|"
                              r"around the world|similar dishes|related dishes", re.IGNORECASE)
NOT_VERSIONS = re.compile(r"similar|related", re.IGNORECASE)   # item 42: these answer "similar dishes"
HEADING = re.compile(r"^(={2,4})\s*(.+?)\s*\1\s*$", re.MULTILINE)


def cached_text(title: str) -> str | None:
    """The whole-article extract the story fetch cached (fetch_knowledge.article_stories), or None."""
    file = CACHE / (hashlib.sha1(f"full:{title}".encode(), usedforsecurity=False).hexdigest()[:16] + ".json")
    if not file.exists():
        return None
    data = json.loads(file.read_text(encoding="utf-8")).get("query", {})
    return next((p.get("extract", "") for p in data.get("pages", [])), "")


def version_sections(text: str, sentences: int = 1) -> list[tuple[str, str]]:
    """(heading, its first sentences) of every section that looks like it lists versions."""
    parts = HEADING.split(text)
    out = []
    for i in range(1, len(parts) - 2, 3):
        heading, body = parts[i + 1], parts[i + 2].strip()
        if VERSION_SECTIONS.search(heading) and len(body) > 40:
            first = re.split(r"(?<=[.!?])\s+", " ".join(body.split()))[:sentences]
            out.append((heading, " ".join(first)[:240 * sentences]))
    return out


def accepted(heading: str) -> bool:
    """Item 42: a versions heading that is not about similar or related dishes."""
    return bool(VERSION_SECTIONS.search(heading)) and not NOT_VERSIONS.search(heading)


def wikipedia_title(d: dict) -> str | None:
    for s in d.get("sources", []):
        url = s.get("url", "")
        if "en.wikipedia.org/wiki/" in url:
            return unquote(url.rsplit("/wiki/", 1)[1]).replace("_", " ")
    return None


def main() -> None:
    walter = read(KNOW / "walter_context.json")["dishes"]
    dishes = [json.loads(line) for line in (KNOW / "dishes.jsonl").open(encoding="utf-8")]
    dishes = [d for d in dishes if d.get("kind") == "dish"]
    without = [d for d in dishes if not (walter.get(d["qid"], {}).get("variants")
                                         or walter.get(d["qid"], {}).get("variants_not_in_everflavor"))]
    rows, read_n, headings = [], 0, Counter()
    for d in without:
        title = wikipedia_title(d)
        text = cached_text(title) if title else None
        if text is None:
            continue
        read_n += 1
        found = version_sections(text)
        headings.update(h.lower() for h, _ in found)
        if found:
            rows.append({"qid": d["qid"], "dish": d["name"], "country": d.get("country") or "",
                         "article": title, "sections": [{"heading": h, "first_sentence": s} for h, s in found]})
    countries = Counter(r["country"] for r in rows)
    # item 42: the accepted sections, two sentences in the article's own words, with the credit
    versions = {}
    for r in rows:
        title = r["article"]
        found = [(h, s) for h, s in version_sections(cached_text(title) or "", sentences=2) if accepted(h)]
        if found:
            heading, words = found[0]
            versions[r["qid"]] = {"dish": r["dish"], "heading": heading, "text": words,
                                  "url": "https://en.wikipedia.org/wiki/" + title.replace(" ", "_") + "#"
                                         + heading.replace(" ", "_"),
                                  "licence": "CC BY-SA 4.0", "credit": f"Wikipedia contributors, \"{title}\""}
    (KNOW / "dish_versions.json").write_text(json.dumps(
        {"by": "scripts/knowledge/version_sources.py", "built_on": date.today().isoformat(),
         "rule": ("review item 42 (med27-coder, 2026-11-30): a Variations-type section of the dish's own Wikipedia "
                  "article answers 'its versions' in its own words, with credit; Similar and Related dishes left out"),
         "dishes": versions}, ensure_ascii=False, indent=1), encoding="utf-8")
    (KNOW / "quality" / "version_source_candidates.json").write_text(json.dumps(
        {"by": "scripts/knowledge/version_sources.py", "built_on": date.today().isoformat(),
         "source": "the dish's own English Wikipedia article (CC BY-SA 4.0), sections only, from the fetch's cache",
         "dishes": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Version source research (Walter debt, phase 0, {date.today().isoformat()})", "",
             (f"Walter answers \"its versions\" for only {len(dishes) - len(without):,} of {len(dishes):,} dishes "
              "(Wikidata subclass links). From `scripts/knowledge/version_sources.py`. **Audit only:** nothing is "
              "added; whether a Wikipedia section may answer the question is a person's choice (a review item)."), "",
             (f"Of the {len(without):,} dishes without a version, {read_n:,} have a cached whole article; "
              f"**{len(rows):,}** of those have a section that looks like it lists versions, in "
              f"{len(countries)} countries."), "",
             (f"**Applied (item 42, med27-coder, 2026-11-30):** {len(versions):,} dishes get a versions answer from "
              "their article (Similar and Related dishes sections left out), in `data/knowledge/dish_versions.json`."),
             "",
             "## The commonest section headings", ""]
    lines += table(["Heading", "Articles"], [[h, n] for h, n in headings.most_common(15)])
    lines += ["", "## Examples (the section's own first sentence)", ""]
    lines += table(["Dish", "Country", "Section", "First sentence"],
                   [[r["dish"], r["country"], r["sections"][0]["heading"], r["sections"][0]["first_sentence"]]
                    for r in sorted(rows, key=lambda r: r["dish"])[:25]])
    lines += ["", "## Countries with the most such dishes", ""]
    lines += table(["Country", "Dishes"], [[c, n] for c, n in countries.most_common(15)])
    save_md("version_source_research.md", lines)
    print(f"{len(without)} dishes without a version; {read_n} cached articles; {len(rows)} with a versions section; "
          f"{len(versions)} accepted (item 42)")


if __name__ == "__main__":
    main()
