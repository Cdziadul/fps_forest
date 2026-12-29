"""Bake the ford's current and the canopy visible in off-screen reflections.

The surface follows a steady flow around actual boulders. This calculation is
an authoring step. The shipped shader reads two small linear textures.
"""
import json
import struct

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, label
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

from geometry import BUILD, ROOT, clip, transform
from land import creek, ground_at
from radiance import ray

FIELD = ROOT / "Forest/assets/field"
CELL = 1 / 16


def save(data, name):
    assert np.isfinite(data).all()
    Image.fromarray(np.rint(clip(data) * 255).astype("uint8")).save(FIELD / name)


def geometry(sections, radius, coverage=1.):
    """Load just the requested layers. Include non-shadow-casting crowns."""
    plan = json.loads((BUILD / "plan.json").read_bytes())
    rows = np.fromfile(BUILD / "transforms.bin", dtype="<f4").reshape(-1, 16)
    rng = np.random.default_rng(632)
    meshes, points, faces = {}, [], []
    offset = 0
    with (BUILD / "geometry.bin").open("rb") as source:
        for section, key, _, _, _, _, _, pos, count in plan["groups"]:
            if section not in sections:
                continue
            if key not in meshes:
                start, materials = plan["models"][key]
                source.seek(start)
                meshes[key] = []
                for mat in materials:
                    n, m = struct.unpack("<ii", source.read(8))
                    p = np.fromfile(source, "<f4", n * 3).reshape(-1, 3)
                    source.seek(13 * n * 4, 1)
                    idx = np.fromfile(source, "<i4", m * 3).reshape(-1, 3)
                    meshes[key].append((p, idx, mat in ("fir", "alder")))
            for row in rows[pos // 64:pos // 64 + count]:
                xf = row[:12].reshape(3, 4)
                if max(abs(xf[0, 3]), abs(xf[2, 3])) > radius:
                    continue
                for p, idx, leaves in meshes[key]:
                    if leaves:
                        idx = idx[rng.random(len(idx)) < coverage]
                    points.append(transform(p, xf))
                    faces.append(idx + offset)
                    offset += len(p)
    scene = EmbreeScene()
    mesh = TriangleMesh(scene, np.concatenate(points).astype("f"), np.concatenate(faces).astype("i"))
    return scene, mesh


def currents():
    x, z = np.meshgrid(np.arange(-32, 32, CELL) + CELL / 2, np.arange(-16, 0, CELL) + CELL / 2)
    bed = ground_at(x, z)
    scene, mesh = geometry({"Talus", "Pebbles", "Riverbed", "Shingle"}, 36)
    origins = np.column_stack([x.ravel(), np.full(x.size, 5.), z.ravel()])
    rock = 5. - ray(scene, origins, [0., -1., 0.]).reshape(x.shape)
    depth = np.maximum(0., -np.maximum(bed, rock))
    # A shallow bar at the west outlet contains gaps below the 6.25 cm
    # sampling interval. Allow a thin permeable layer through low shingle.
    # Larger emergent rocks and the dry bank stay impermeable.
    gravel = np.minimum(-bed, .048 * clip((.058 - rock) / .08))
    hydraulic_depth = np.maximum(depth, gravel)
    # Keep only the reach that joins both ends of the channel. A landlocked
    # puddle must not make the potential system singular.
    regions, _ = label(hydraulic_depth > .008)
    connected = (set(regions[:, 0]) & set(regions[:, -1])) - {0}
    if not connected:
        raise ValueError("No connected watercourse across the ford")
    wet = np.isin(regions, list(connected))
    index = np.full(wet.shape, -1)
    index[wet] = np.arange(wet.sum())
    # The depth-weighted discrete Laplace equation conserves flux. Omitting
    # land edges imposes impermeable banks and boulders. Head rises to the east.
    links = []
    for axis in (1, 0):
        a = wet & np.roll(wet, -1, axis)
        if axis:
            a[:, -1] = False
        else:
            a[-1, :] = False
        b = np.roll(a, 1, axis)
        weight = np.sqrt(hydraulic_depth[a] * hydraulic_depth[b])
        links.append((index[a], index[b], weight))
    i, j, w = (np.concatenate(v) for v in zip(*links))
    system = coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])),
                        shape=(wet.sum(), wet.sum())).tocsr()
    head = np.zeros(wet.sum())
    head[index[wet[:, -1], -1]] = 64.
    inner = np.flatnonzero(abs(x[wet]) < 32 - CELL)
    head[inner] = spsolve(system[inner][:, inner], -(system @ head)[inner])
    residual = np.max(abs((system @ head)[inner]))
    assert residual < 1.e-7
    velocity = np.zeros((*wet.shape, 2))
    for component, (first, second, weight) in enumerate(links):
        flux = (head[second] - head[first]) * weight / CELL
        centres = np.bincount(np.r_[first, second], weights=np.r_[flux, flux], minlength=len(head))
        velocity[:, :, component][wet] = centres / (2. * np.maximum(.065, depth[wet]))
    velocity /= max(.01, np.percentile(np.linalg.norm(velocity[wet], axis=-1), 97))
    # Extend the current into the dry fringe to prevent sampling seams.
    closest = distance_transform_edt(~wet, return_distances=False, return_indices=True)
    velocity = gaussian_filter(velocity[tuple(closest)], (1.4, 1.4, 0))
    speed = np.linalg.norm(velocity, axis=-1)
    velocity /= np.maximum(1., speed[..., None])
    assert np.median(velocity[:, :, 0][wet]) > .01
    shore = distance_transform_edt(wet) * CELL
    wakes = (rock > -.075) & (bed < -.035)
    lee = np.maximum.reduce([np.roll(gaussian_filter(wakes.astype(float), 1. + i * .28), -i, axis=1)
                             for i in (1, 3, 5, 8)])
    chop = (.58 * np.exp(-shore * 5.8) + .92 * lee) * (.28 + .92 * np.minimum(speed, 1.))
    # The shader advects texture coordinates upstream, so wave crests move west.
    save(np.dstack((velocity * .5 + .5, chop, depth / .4)), "flow.png")
    print(f"Ford: {wet.sum()} connected cells, residual {residual:.3g}, "
          f"median normalized current {np.median(speed[wet]):.3f}", flush=True)


def reflections():
    # Sample a hemisphere every 2 m along the meandering reach. The screen
    # trace supplies nearby banks. Only distant trees and sky are needed here.
    scene, mesh = geometry({"OldGrowth", "Canopy", "SunSprays", "Silhouette"}, 58, .135)
    theta, elevation = np.meshgrid((np.arange(384) + .5) * (2 * np.pi / 384) - np.pi,
                                   (np.arange(96) + .5) * (np.pi / 192))
    r = np.cos(elevation)
    directions = np.stack([r * np.cos(theta), np.sin(elevation), r * np.sin(theta)], axis=-1)
    directions = np.ascontiguousarray(directions.reshape(-1, 3), dtype="f")
    tiles = []
    for x in np.arange(-32., 32.1, 2.):
        origins = np.tile([x, .13, creek(x)], (len(directions), 1)).astype("f")
        dist = scene.run(origins, directions, query="DISTANCE").reshape(r.shape)
        visibility = gaussian_filter(np.minimum(dist / 55., 1.)**1.35, (.81, .96), mode=("nearest", "wrap"))
        tiles.append(visibility)
    result = np.vstack(tiles)
    assert .01 < result.mean() < .99
    save(result, "canopy.png")
    print(f"Reflections: {len(tiles)} panoramas, mean visibility {result.mean():.3f}")


if __name__ == "__main__":
    FIELD.mkdir(parents=True, exist_ok=True)
    currents()
    reflections()
