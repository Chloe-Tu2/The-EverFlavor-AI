"""The start-up data check (src/everflavor/data_check.py) and the data pack (scripts/data_pack.py)."""
import json
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import data_pack as dp

from everflavor.data_check import EXTRAS, RECIPES, data_status, pack_files


def _fill(folder: Path, names) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for n in names:
        (folder / n).write_bytes(n.encode())


def test_full_demo_or_none(tmp_path) -> None:
    full, demo = tmp_path / "processed", tmp_path / "demo"
    assert data_status(full, demo)["edition"] == "none"
    _fill(demo, RECIPES)
    status = data_status(full, demo)
    assert status["edition"] == "demo" and status["folder"] == demo
    assert {m[0] for m in status["missing"]} == set(EXTRAS)   # every missing extra is named, with how to get it
    _fill(full, [*RECIPES, "places.parquet"])
    status = data_status(full, demo)
    assert status["edition"] == "full" and "places.parquet" not in {m[0] for m in status["missing"]}


def test_the_demo_data_in_git_is_enough_to_start() -> None:
    assert data_status(ROOT / "missing-folder", ROOT / "data" / "demo")["edition"] == "demo"


def test_a_pack_round_trips_and_a_changed_file_is_caught(tmp_path) -> None:
    _fill(tmp_path / "src", [*RECIPES, "places.parquet"])
    pack = dp.build(tmp_path / "src", tmp_path / "out")
    manifest = dp.verify(pack)
    assert set(manifest["files"]) == {*RECIPES, "places.parquet"} and "dish_photos.parquet" in manifest["missing"]
    dp.unpack(pack, tmp_path / "back")
    assert (tmp_path / "back" / "places.parquet").read_bytes() == b"places.parquet"
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(pack) as z, zipfile.ZipFile(bad, "w") as out:
        out.writestr("manifest.json", z.read("manifest.json"))
        for name in manifest["files"]:
            out.writestr(name, b"changed" if name == "places.parquet" else z.read(name))
    with pytest.raises(SystemExit, match="hash"):
        dp.verify(bad)


def test_a_pack_with_a_foreign_path_is_refused(tmp_path) -> None:
    evil = tmp_path / "evil.zip"
    with zipfile.ZipFile(evil, "w") as z:
        z.writestr("manifest.json", json.dumps({"files": {"../x.py": {"sha256": "", "bytes": 0}}, "built_on": "",
                                                "commit": ""}))
        z.writestr("../x.py", b"")
    with pytest.raises(SystemExit):
        dp.verify(evil)
    assert pack_files()[:3] == RECIPES
