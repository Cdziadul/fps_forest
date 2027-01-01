"""Verify source records and produce a portable source index without downloading."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "ArtSource"
INDEX = ROOT / "Docs/Source-files.csv"


def manifest():
    output = io.StringIO(newline="")
    rows = csv.writer(output, lineterminator="\n")
    rows.writerow(["Source file", "Bytes", "SHA256", "Provider", "Terms", "Source URL", "Use"])
    indexed = set()

    def add(file, provider, url, usage, terms="CC0-1.0", expected=None):
        file = file.resolve(strict=True)
        if ART not in file.parents or file in indexed:
            raise ValueError(f"Bad source path {file}")
        data = file.read_bytes()
        if not data:
            raise ValueError(f"Empty source {file}")
        if expected:
            if expected["size"] != len(data):
                raise ValueError(f"Source size mismatch for {file}")
            if "md5" in expected and expected["md5"] != hashlib.md5(data,usedforsecurity=False).hexdigest():
                raise ValueError(f"Provider checksum mismatch for {file}")
        rows.writerow([file.relative_to(ROOT).as_posix(),len(data),hashlib.sha256(data).hexdigest(),
                       provider,terms,url,usage])
        indexed.add(file)

    for record in sorted(ART.glob("PolyHaven/*/files.json")):
        name = record.parent.name
        usage = "Retained source only" if name in {"pine_tree_01","roots"} else "Runtime derivative"
        for key, info in sorted(json.loads(record.read_bytes()).items()):
            add(record.parent / key, "Poly Haven", info["url"], usage, expected=info)
    for file in sorted((ART / "ambientCG").glob("*.jpg")):
        add(file, "ambientCG", "https://ambientcg.com/get?file=Moss002_2K-JPG.zip", "Runtime derivative")
    for name,url in sorted(json.loads((ART / "Audio/sources.json").read_bytes()).items()):
        provider = "Terrarium" if name=="forest.ogg" else "island"
        usage = "Runtime derivative" if name.startswith("step_") else "Runtime loop"
        add(ART / "Audio" / name, provider, url, usage)
    add(ART / "Audio/Boughs.wav","Brackenwood","", "Runtime derivative","Project audio")
    add(ART / "Character/Lumberjack.blend", "Brackenwood", "",
        "Editable source for the animated player", "Original project geometry, textures, rig and actions")

    sources = {p for p in ART.rglob("*") if p.is_file() and
               p.name not in {"files.json","sources.json","Woodland Library.blend"} and
               not p.name.lower().startswith("woodland library.blend")}
    if sources != indexed:
        raise ValueError(f"Uncatalogued or missing sources: {sources ^ indexed}")
    print(f"Verified {len(indexed)} original files and {len(list(ART.glob('PolyHaven/*/files.json')))} Poly Haven sets.")
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="Compare to the saved source index without writing")
    args = parser.parse_args()
    text = manifest()
    if args.check:
        if INDEX.read_text(encoding="utf-8")!=text:
            raise SystemExit("Source index differs. Review the changes before regenerating it.")
    else:
        INDEX.parent.mkdir(parents=True, exist_ok=True)
        INDEX.write_text(text, encoding="utf-8", newline="\n")
