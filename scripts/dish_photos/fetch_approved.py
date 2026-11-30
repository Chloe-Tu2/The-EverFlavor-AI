"""Fetch the approved dish photos (`data/knowledge/media/approved_image_queue.json`) into a staging folder, score them
with the photo check (CLIP) and make contact sheets for a person to check by eye. Nothing reaches the app here:
`dish_photos.parquet` is not touched until the `apply` stage, after the review.

Run from the project folder, stage by stage (each is resumable):

    python -I scripts/dish_photos/fetch_approved.py download   # 480 px thumbnails, 1 s apart
    python -I scripts/dish_photos/fetch_approved.py score      # CLIP clip_score, rank_score, nonfood
    python -I scripts/dish_photos/fetch_approved.py sheets     # contact sheets of 16 for the check by eye
    python -I scripts/dish_photos/fetch_approved.py numbered   # numbered review pages of the passed sheets
    python -I scripts/dish_photos/fetch_approved.py apply      # after the review: counts what would be added
    python -I scripts/dish_photos/fetch_approved.py apply --write   # adds the photos people kept (dated backup)

Staging: data/raw/dish_photos_approved/ (git-ignored): the photos, staging.parquet and sheets/. The check by eye
goes into data/reference/dish_photo_review.csv (keep = no with a reason), as for every dish photo; `apply` takes
a photo only when it passed the CLIP check, was not marked "no", and a person checked it: its row in
data/knowledge/review/dish_photo_numbers.csv (from `numbered`) has a reviewer, or its sheet is listed with a reviewer
in data/reference/contact_sheet_review.csv (or the older approved_photo_sheets_checked.txt).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fetch_tools as ft
from fetch_dish_photos import UA, WIDTH, passes, score_images

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from everflavor.review_words import verdict

QUEUE = Path("data/knowledge/media/approved_image_queue.json")
STAGE = Path("data/raw/dish_photos_approved")
TABLE = STAGE / "staging.parquet"
SHEETS = STAGE / "sheets"
REVIEW = Path("data/reference/dish_photo_review.csv")
CHECKED = Path("data/reference/approved_photo_sheets_checked.txt")   # older sign-off list, still read
SIGNED = Path("data/reference/contact_sheet_review.csv")            # sheet, reviewer, date, note
NUMBERS = Path("data/knowledge/review/dish_photo_numbers.csv")      # one row per numbered photo: keep, reason, reviewer
PASSED_SHEETS = [f"sheet_{n:03d}.jpg" for n in range(37, 109)]      # the sheets the photo check passed
PHOTOS = Path("data/processed/dish_photos.parquet")
PER_SHEET = 16


def queue() -> list[dict]:
    return json.loads(QUEUE.read_text(encoding="utf-8"))["dishes"]


def stage_download() -> None:
    """The 480 px thumbnail of each approved file (the URL from the Commons API), skipping ones already staged."""
    rows = pd.read_parquet(TABLE).to_dict("records") if TABLE.exists() else []
    done = {r["dish_qid"] for r in rows}
    todo = [d for d in queue() if d["dish_id"] not in done]
    print("staged", len(done), "to fetch", len(todo), flush=True)
    s = requests.Session()
    s.headers["User-Agent"] = UA
    for i in range(0, len(todo), 25):
        part = todo[i:i + 25]
        j = ft.get_json(s, "https://commons.wikimedia.org/w/api.php", {
            "action": "query", "titles": "|".join("File:" + d["commons_file"] for d in part), "prop": "imageinfo",
            "iiprop": "url", "iiurlwidth": WIDTH, "format": "json", "formatversion": 2})
        norm = {n["to"]: n["from"] for n in j.get("query", {}).get("normalized", [])}
        thumbs = {norm.get(p["title"], p["title"])[5:]: (p.get("imageinfo") or [{}])[0].get("thumburl", "")
                  for p in j.get("query", {}).get("pages", [])}
        for d in part:
            url = thumbs.get(d["commons_file"], "")
            path = STAGE / f"{d['dish_id']}.jpg"
            status = ft.download_image(s, url, path, pace=1.0) if url else "no thumbnail"
            rows.append({"dish_qid": d["dish_id"], "dish_label": d["dish_name"], "image_file": path.as_posix(),
                         "thumb_url": url, "file_page": d["file_page"], "license": d["license"],
                         "author": d["author"], "credit": d["credit"], "status": status})
        ft.save_table(pd.DataFrame(rows), TABLE)
        print(f"  {min(i + 25, len(todo))}/{len(todo)}", flush=True)
    print(pd.DataFrame(rows).status.value_counts().to_dict())


def stage_score() -> None:
    """The photo check's scores for each staged photo against its dish's name, and whether it passes."""
    t = pd.read_parquet(TABLE)
    got = t[t.status == "got"]
    s = score_images([(f, n.lower()) for f, n in zip(got.image_file, got.dish_label)])
    s = s.drop_duplicates(["image_file", "name"], keep="last").set_index(["image_file", "name"])
    for col in ("clip_score", "rank_score", "nonfood"):
        t[col] = [s[col].get((f, n.lower())) if st == "got" else None
                  for f, n, st in zip(t.image_file, t.dish_label, t.status)]
    t["clip_pass"] = [bool(st == "got" and passes(c, r, nf)) for st, c, r, nf in
                      zip(t.status, t.clip_score, t.rank_score, t.nonfood)]
    ft.save_table(t, TABLE)
    print("passed the photo check", int(t.clip_pass.sum()), "of", int((t.status == "got").sum()))


def stage_sheets() -> None:
    """Contact sheets of 16, the photos that failed the photo check first, each labelled with dish and score."""
    from PIL import Image, ImageDraw
    t = pd.read_parquet(TABLE)
    t = t[t.status == "got"].sort_values(["clip_pass", "clip_score"]).reset_index(drop=True)
    SHEETS.mkdir(parents=True, exist_ok=True)
    index = []
    for n, start in enumerate(range(0, len(t), PER_SHEET)):
        part = t.iloc[start:start + PER_SHEET]
        sheet = Image.new("RGB", (4 * 260, 4 * 290), "white")
        draw = ImageDraw.Draw(sheet)
        for k, r in enumerate(part.itertuples()):
            x, y = (k % 4) * 260, (k // 4) * 290
            try:
                with Image.open(r.image_file) as im:
                    im.thumbnail((250, 250))
                    sheet.paste(im.convert("RGB"), (x + 5, y + 5))
            except OSError:
                draw.text((x + 10, y + 100), "cannot open", fill="red")
            mark = "" if r.clip_pass else "  FAILED CHECK"
            draw.text((x + 5, y + 258), f"{r.dish_label[:30]}", fill="black")
            draw.text((x + 5, y + 272), f"{r.dish_qid}  {r.clip_score:.3f}{mark}", fill="red" if mark else "gray")
        name = f"sheet_{n:03d}.jpg"
        sheet.save(SHEETS / name, quality=85)
        index += [{"sheet": name, "dish_qid": r.dish_qid, "dish_label": r.dish_label} for r in part.itertuples()]
    pd.DataFrame(index).to_csv(SHEETS / "index.csv", index=False)
    print(len(index), "photos on", n + 1 if index else 0, "sheets in", SHEETS)


def stage_numbered() -> None:
    """Review sheets a person can answer in a few words (2026-11-29): the photos of the passed sheets (37-108), 12
    per page, each with a big running number, its dish and its old sheet; numbers.csv maps a number to its dish.
    A person writes the numbers of wrong photos; they go into dish_photo_review.csv (keep = no)."""
    from PIL import Image, ImageDraw, ImageFont
    out = STAGE.parent / "dish_photo_review_sheets"
    out.mkdir(exist_ok=True)
    rows = pd.read_csv(SHEETS / "index.csv")
    rows = rows[rows.sheet.isin(PASSED_SHEETS)].reset_index(drop=True)
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont
    big: ImageFont.FreeTypeFont | ImageFont.ImageFont
    try:
        font, big = ImageFont.truetype("arial.ttf", 15), ImageFont.truetype("arialbd.ttf", 22)
    except OSError:   # no Arial (Colab, Linux): the built-in font
        font = big = ImageFont.load_default()
    rows["number"] = rows.index + 1
    for start in range(0, len(rows), 12):
        part = rows.iloc[start:start + 12]
        page = Image.new("RGB", (4 * 330, 3 * 310), "white")
        draw = ImageDraw.Draw(page)
        for k, r in enumerate(part.itertuples()):
            x, y = (k % 4) * 330, (k // 4) * 310
            try:
                with Image.open(STAGE / f"{r.dish_qid}.jpg") as im:
                    im.thumbnail((320, 240))
                    page.paste(im.convert("RGB"), (x + (330 - im.width) // 2, y + 5))
            except OSError:
                draw.text((x + 10, y + 100), "cannot open", fill="red")
            draw.text((x + 5, y + 252), f"#{r.number}", fill="black", font=big)
            draw.text((x + 70, y + 256), str(r.dish_label)[:34], fill="black", font=font)
            draw.text((x + 70, y + 278), f"{r.dish_qid}  (old {r.sheet[6:9]})", fill="gray", font=font)
        page.save(out / f"photos_{start // 12 + 1:03d}_numbers_{start + 1}-{start + len(part)}.jpg", quality=85)
    rows[["number", "dish_qid", "dish_label", "sheet"]].to_csv(out / "numbers.csv", index=False)
    # the sheet people fill in (in git, so teammates review by pull request); answers already given are kept
    sheet = rows.rename(columns={"sheet": "old_sheet"})[["number", "dish_qid", "dish_label", "old_sheet"]]
    old = pd.read_csv(NUMBERS, dtype=str).fillna("") if NUMBERS.exists() else pd.DataFrame(columns=["dish_qid"])
    kept = {r["dish_qid"]: r for r in old.to_dict("records")}
    for col in ("keep", "reason", "reviewer"):
        sheet[col] = [kept.get(q, {}).get(col, "") for q in sheet.dish_qid]
    sheet.to_csv(NUMBERS, index=False)
    print(len(rows), "photos on", -(-len(rows) // 12), "pages in", out, "; review sheet", NUMBERS)


def checked_sheets() -> set[str]:
    """The sheets a person has finished: contact_sheet_review.csv (with a reviewer; what the release countdown asks
    for) and the older approved_photo_sheets_checked.txt, if any."""
    sheets: set[str] = set()
    if SIGNED.exists():
        signed = pd.read_csv(SIGNED, dtype=str).fillna("")
        sheets |= set(signed[signed.reviewer.str.strip() != ""].sheet.str.strip())
    if CHECKED.exists():
        sheets |= {line.split()[0] for line in CHECKED.read_text(encoding="utf-8").splitlines() if line.strip()}
    return sheets


def stage_apply(write: bool = False, preview: bool = False) -> None:
    """Add the reviewed photos to dish_photos.parquet: passed the check, not marked "no", and checked by a person.

    Each kept photo goes to the recipes the app links to its dish (recipe_dish_links.match_recipes, the app's own
    match) that have no photo yet, so no recipe's own photo or earlier dish photo is replaced. Without `--write` it
    only counts; `--write` keeps a dated copy of the old table first. `--preview` counts as if every photo that
    passed the CLIP check were kept (to size the review; it never writes)."""
    if preview and write:
        raise SystemExit("--preview never writes")
    sheets = checked_sheets()
    index = pd.read_csv(SHEETS / "index.csv")
    checked = set(index[index.sheet.isin(sheets)].dish_qid)
    rejected = set((r := pd.read_csv(REVIEW, dtype=str).fillna(""))[r["keep"].map(verdict) == "no"].dish_qid)
    if NUMBERS.exists():   # the numbered review sheet: a row with a reviewer is checked; keep = no rejects it
        n = pd.read_csv(NUMBERS, dtype=str).fillna("")
        n = n[n.reviewer.str.strip() != ""]
        checked |= set(n.dish_qid)
        rejected |= set(n[n["keep"].map(verdict) == "no"].dish_qid)
    t = pd.read_parquet(TABLE)
    if preview:
        checked, rejected = set(t.dish_qid), set()
    if not checked:
        raise SystemExit(f"no photo checked yet ({NUMBERS}, {SIGNED}): nothing is added")
    keep = t[t.clip_pass & t.dish_qid.isin(checked) & ~t.dish_qid.isin(rejected)]
    print(f"{len(keep)} photos kept (checked {len(checked)}, rejected by eye {len(rejected & checked)})")
    new = recipe_rows(keep)
    print(f"{new.dish_qid.nunique()} dishes give a photo to {len(new):,} recipes that had none "
          f"({len(keep) - new.dish_qid.nunique()} kept photos have no photo-less recipe)")
    if not write:
        print("counted only; run `apply --write` to add them")
        return
    old = pd.read_parquet(PHOTOS)
    backup = PHOTOS.with_name(f"dish_photos_before_apply_{pd.Timestamp.today():%Y-%m-%d}.parquet")
    if not backup.exists():
        old.to_parquet(backup, index=False)
    ft.save_table(pd.concat([old, new[old.columns]], ignore_index=True), PHOTOS)
    print(f"added {len(new):,} rows to {PHOTOS} (copy of the old table: {backup.name})")


def recipe_rows(keep: pd.DataFrame) -> pd.DataFrame:
    """One dish_photos row per photo-less recipe the app links to a kept photo's dish."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "knowledge"))
    from fetch_dish_photos import existing_dish_photos, photoless_recipes
    from recipe_dish_links import match_recipes
    links = match_recipes()
    links = links[links.qid.isin(set(keep.dish_qid))]
    free = set(photoless_recipes().recipe_id) - set(existing_dish_photos().recipe_id)
    links = links[links.recipe_id.isin(free)].drop_duplicates("recipe_id")
    cols = ["dish_qid", "dish_label", "image_file", "thumb_url", "file_page", "license", "author", "credit"]
    rows = links[["recipe_id", "qid"]].merge(keep[cols], left_on="qid", right_on="dish_qid")
    return rows[["recipe_id", *cols]].reset_index(drop=True)


if __name__ == "__main__":
    stages = {"download": stage_download, "score": stage_score, "sheets": stage_sheets, "numbered": stage_numbered, "apply": stage_apply}
    if len(sys.argv) < 2 or sys.argv[1] not in stages:
        raise SystemExit(f"usage: fetch_approved.py {{{'|'.join(stages)}}} [--write|--preview for apply]")
    if sys.argv[1] == "apply":
        stage_apply(write="--write" in sys.argv, preview="--preview" in sys.argv)
    else:
        stages[sys.argv[1]]()
