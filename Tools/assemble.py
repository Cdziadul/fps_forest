"""Reproduce the large-object authoring pass, or check its cached output without writing it."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY = ROOT / ".build/assembly"


def assemble():
    from composition import Grove
    from geometry import Collection
    from land import build_terrain

    (ROOT / ".build/review").mkdir(parents=True, exist_ok=True)
    scene = Collection()
    build_terrain(scene)
    grove = Grove(scene)
    grove.grow()
    grove.mass()
    from forest_floor import roots, trail_roots, moss
    roots(grove)
    trail_roots(scene)
    moss(scene)
    from undergrowth import Carpet
    Carpet(grove).finish()
    from deadwood import colonize
    colonize(scene)
    grove.draw_plan()
    scene.write()


def verify():
    plan = json.loads((ASSEMBLY / "plan.json").read_bytes())
    triangles = Counter()
    with (ASSEMBLY / "geometry.bin").open("rb") as geometry:
        for model, (offset, materials) in plan["models"].items():
            assert geometry.tell() == offset, model
            for material in materials:
                count, faces = struct.unpack("<ii", geometry.read(8))
                assert count > 0 and faces > 0, model
                attrs = np.fromfile(geometry, dtype="<f4", count=count * 16)
                assert attrs.size == count * 16 and np.isfinite(attrs).all(), model
                indices = np.fromfile(geometry, dtype="<i4", count=faces * 3)
                assert indices.size == faces * 3 and 0 <= indices.min() and indices.max() < count, model
                triangles[model] += faces
                if material in ("floor", "water", "blade", "bracket"):
                    assert (ROOT / f"Forest/shaders/{material}.gdshader").is_file(), material
                else:
                    assert (ROOT / f"Forest/assets/surfaces/{material}_c.png").is_file(), material
        assert not geometry.read(1), "Unreferenced geometry"

    groups = plan["groups"]
    total = 0
    with (ASSEMBLY / "transforms.bin").open("rb") as transforms:
        for section, key, cx, cz, end, cast, start, offset, count in groups:
            assert transforms.tell() == offset and key in triangles, (section, key)
            data = np.fromfile(transforms, dtype="<f4", count=16 * count)
            assert data.size == 16 * count and np.isfinite(data).all(), key
            total += triangles[key] * count
        assert not transforms.read(1), "Unreferenced transforms"

    size, spacing = plan["extra"]["land"]
    heights = np.fromfile(ASSEMBLY / "height.bin", dtype="<f4")
    assert heights.size == size * size and np.isfinite(heights).all()
    for tag in ("stone", "wood"):
        points = np.fromfile(ASSEMBLY / f"{tag}.bin", dtype="<f4")
        assert points.size and points.size % 9 == 0 and np.isfinite(points).all(), tag
    print(f"OK: {len(triangles)} models, {len(groups)} groups, {sum(g[-1] for g in groups)} instances")
    print(f"{total:,} triangles before culling, {size} x {size} heights at {spacing} m")
    print("Checked the offline assembly only. This does not test rendering or gameplay.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Read existing files only")
    if not parser.parse_args().check:
        assemble()
    verify()
