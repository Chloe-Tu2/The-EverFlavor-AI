"""A data pack: the files the app reads from data/processed, zipped with a manifest, so another computer or a server
can run the full app without rebuilding the data (hosting plan, 2026-11-30). Nothing is uploaded here.

    python scripts/data_pack.py build              # data/raw/data_packs/everflavor_data_<date>.zip (git-ignored)
    python scripts/data_pack.py verify PACK.zip    # every file's SHA-256 against the manifest
    python scripts/data_pack.py unpack PACK.zip    # verify, then put the files in data/processed

The manifest (manifest.json inside the zip) names each file with its size and SHA-256, the commit that built the
pack, and notebook 01's dataset_info.json (the sources' versions). The file list is everflavor.data_check's, so the
pack holds what the start-up check asks for.

**Licences:** several recipe sources may not be republished (docs/sources.md: Food.com is for research use).
A pack is for the team's own computers or private storage only, never a public release or a public repository,
until a person has checked each source's terms (the team's hosting plan, not yet shared).
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from everflavor.data_check import pack_files

PROCESSED = ROOT / "data" / "processed"
PACKS = ROOT / "data" / "raw" / "data_packs"


def sha256(path_or_bytes: Path | bytes) -> str:
    h = hashlib.sha256()
    if isinstance(path_or_bytes, bytes):
        h.update(path_or_bytes)
        return h.hexdigest()
    with path_or_bytes.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def build(source: Path = PROCESSED, out_dir: Path = PACKS) -> Path:
    """Zip the pack files found in `source` with their manifest; the missing ones are listed, not invented."""
    files = [f for f in pack_files() if (source / f).exists()]
    if not all((source / f).exists() for f in pack_files()[:3]):
        raise SystemExit(f"the recipe tables are not in {source}: run notebook 01 first")
    git = shutil.which("git")
    try:
        commit = subprocess.run([git, "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True,  # noqa: S603
                                check=True).stdout.strip() if git else "unknown"
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown"
    info = source / "dataset_info.json"
    manifest = {"by": "scripts/data_pack.py", "built_on": date.today().isoformat(), "commit": commit,
                "files": {f: {"bytes": (source / f).stat().st_size, "sha256": sha256(source / f)} for f in files},
                "missing": [f for f in pack_files() if f not in files],
                "dataset_info": json.loads(info.read_text(encoding="utf-8")) if info.exists() else None,
                "licence_note": "Team use only: several sources may not be republished (docs/sources.md)."}
    out_dir.mkdir(parents=True, exist_ok=True)
    pack = out_dir / f"everflavor_data_{date.today().isoformat()}.zip"
    with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=1, ensure_ascii=False))
        for f in files:
            z.write(source / f, f)
    print(f"{pack} ({pack.stat().st_size / 2**20:.0f} MB): {len(files)} files; missing: {manifest['missing'] or 'none'}")
    return pack


def verify(pack: Path) -> dict:
    """The manifest, after checking that every file in it is in the pack with the right hash and nothing else is."""
    with zipfile.ZipFile(pack) as z:
        manifest = json.loads(z.read("manifest.json"))
        names = set(z.namelist()) - {"manifest.json"}
        expected = set(manifest["files"])
        if names != expected:
            raise SystemExit(f"pack and manifest differ: extra {sorted(names - expected)}, "
                             f"missing {sorted(expected - names)}")
        for name, meta in manifest["files"].items():
            if name not in pack_files():   # only the known file names: no paths, no surprises
                raise SystemExit(f"unexpected file in the pack: {name}")
            if sha256(z.read(name)) != meta["sha256"]:
                raise SystemExit(f"{name}: the hash does not match the manifest (damaged or changed)")
    print(f"{pack.name}: {len(expected)} files verified (built {manifest['built_on']}, commit {manifest['commit']})")
    return manifest


def unpack(pack: Path, target: Path = PROCESSED) -> None:
    """Verify, then write each file into `target` (only the known names, never a path from the zip)."""
    manifest = verify(pack)
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(pack) as z:
        for name in manifest["files"]:
            (target / Path(name).name).write_bytes(z.read(name))
    print(f"{len(manifest['files'])} files in {target}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("build", "verify", "unpack") or \
            (sys.argv[1] != "build" and len(sys.argv) != 3):
        raise SystemExit("usage: data_pack.py build | verify PACK.zip | unpack PACK.zip")
    if sys.argv[1] == "build":
        build()
    elif sys.argv[1] == "verify":
        verify(Path(sys.argv[2]))
    else:
        unpack(Path(sys.argv[2]))
