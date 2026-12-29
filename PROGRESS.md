# Brackenwood work log

Times use UTC. Completed work remains on disk without a Git commit.

## 2026-12-28 · M1 through M3

- The user changed engines from Unreal to Godot and Blender. Removed the unneeded Epic installer. Found Windows 11, 16 GB RAM, Intel Core 5 210H, Intel graphics and an RTX 4050 Laptop GPU. The first Vulkan run exposed Intel only. D3D12 creation on the NVIDIA adapter failed. Set up local Godot 4.8 stable, matching x64 templates, Blender 5.1.2 and Python 3.11.
- Downloaded 28 Poly Haven CC0 source sets and ambientCG Moss002. Converted source glTF meshes in Blender, generating an editable Woodland Library.blend with 77 specimens and 131 cached mesh files including reduced versions. Prepared 55 runtime surface textures. Visually checked atlas cutouts and corrected rectangular fragments in alder leaves.
- Prepared 20 step samples, a field recording of the forest, a creek loop and original stereo leaf rustle. Rejected an unsuitable gust effect. Replaced a failing Vorbis encode of the leaf loop with PCM WAV and checked the decoded result.
- Sculpted the ground, winding main and secondary trails, shallow ford and backdrop. Authored tree shapes, landmarks, rocks, stump and log placement, six proposed views and physics data. Reviewed .build/review/layout.png. This is a layout diagram, not an application screenshot.
- Validated 125 mesh definitions, 942 spatial groups, 1,926 instances, 3,284,672 triangles before culling and a 433 × 433 heightfield with 0.125 m spacing. The previous session ended before it saved a handoff or connected the scene to Godot.

## 2026-12-29 · Resumption

- Read the global AGENTS.md, verified branch and files, confirmed Godot 4.8.stable.official.6b1d9928d and reran the read-only assembly check. Passed. The initial grove.tscn contains only a Node3D. No executable, runtime test, screenshots or FPS data existed yet.
- Established all five project tracking documents. No earlier HANDOFF.md existed on disk.

- 2026-12-29 00:39 UTC · M4 device recheck exposed Intel only. NVIDIA management reports OS access blocked. Surface controls imported with linear profile and no import errors.

- 2026-12-29 00:43 UTC · Verified the GDScript importer and generated a native 24 MB scene. Camera, environment, PBR shaders and capture mode added. First visual check pending.

- 2026-12-29 00:44 UTC · M4 passed in Godot Vulkan Forward+ with no runtime errors. First 1920 × 1080 capture in .build/review/first shows correctly imported materials, atmospheric depth and obvious floating angular roots, excessive haze, long stubs and unfilled ground. This is an intermediate frame, not final evidence.

- 2026-12-29 00:45 UTC · Inspected the first six views. Recorded ground contact, sun exposure and water issues for the next pass.

- 2026-12-29 00:48 UTC · The offline survey found negligible direct light with the original crowns, increasing to 11–13% around the trail without them. Changed the crown treatment and solar opening. Replaced the floating roots with terrain-following geometry and scanned forks.

- 2026-12-29 00:52 UTC · Terrain-conforming roots, constrained branch length, solar path and 32-sample indirect lighting verified in six views under .build/review/roots. Crown and floor shadows now read. The creek is no longer blown out. A small foreground log still needs fitting.

- 2026-12-29 00:54 UTC · The first botanical bake has 254 mesh definitions and 3,029 spatial batches. This includes 1,726 fern placements, 6,278 sorrel and 5,932 fallen leaves. All geometry and transform data passed offline checks, and woods.scn saved.

- 2026-12-29 00:57 UTC · First fully planted frames in .build/review/carpet confirmed full understory, visible shafts, ground and water. The log test found multiple floating sections. The corrected placement math makes all 13 sampled logs rest on the ground.

- 2026-12-29 00:58 UTC · All 34 logs touch the terrain at both outer thirds. The first full offline LOD import emitted empty surface errors. Switched to feeding the arrays directly to ImporterMesh.

- 2026-12-29 00:59 UTC · M5 passed. Six live frames confirmed grounded roots, visible shafts, dense vegetation and a readable ford. The corrected importer saved 40,174 placements. At the trailhead, Godot reported 4.58 million primitives versus 6.70 million before LODs and blade reduction. Frame sampling remains too short for a benchmark.

- 2026-12-29 01:06 UTC · M6 integrated physical WASD, level walking, restrained eye smoothing, three ambient layers, positional water, five types of footstep and a route test. The initial pass found a collision with jagged shingle immediately beyond the ford. Verified ground height and stone vertices at the failure.

- 2026-12-29 01:09 UTC · All 59 runtime checks passed in Godot. The actual player traversed 42.90 m, stayed grounded 99.7% of the time, triggered 55 steps including water and exited on a parsed Escape event. Rechecked all 34 log contacts, vegetation and six spawns. Heard .build/mix.wav recorded from the live mixer at -13.4 dBFS peak. .build/review/motion contains a foliage motion pair.

- 2026-12-29 01:10 UTC · M6 passed. Frame A/B at fixed simulation time in .build/review/pollen shows sparse warm motes against lit trunks. Only one extra draw is needed for the particles. Wind, sound, collision and movement passed the preceding checks. NVIDIA management still reports access blocked by OS, Intel is the active display adapter.

- 2026-12-29 01:13 UTC · M7 added reversible presets, a 24 s camera path, frame CSV and benchmark JSON. Verified Windows process counters during the first run and captured trial.json data under .build/trial/benchmark.json. Intel Vulkan High 1080p averaged 12.85 FPS over 309 frames. Median GPU time 76.48 ms and CPU rendering 4.24 ms. No RTX figures available.

- 2026-12-29 01:16 UTC · Reviewed .build/review/high1 captures. Isolated nine rendering costs at the opening in .build/costs. GPU median time 84.44 ms on Intel. Bypassing temporal upscaling saved 22.57 ms, disabling all shadows saved 15.81 ms, disabling SSAO and glow saved 13.30 ms, and removing understory only saved 3.41 ms. Continue with the denser planting.

- 2026-12-29 01:17 UTC · Identified lingering streams on benchmark exit using verbose mode. Added a shared exit path for the close button, Escape, recorded mix and benchmark.

- 2026-12-29 01:20 UTC · After the audio stop fix the verbose run reported zero retained resources. --verify still passed all 59 checks. The Vulkan loader only found Intel. A ray from the ford camera identified the sharp foreground stem as shrub_02_3_d at (2.68,-3.06).

- 2026-12-29 01:21 UTC · Built and verified 258 meshes, 3,046 groups, 40,021 placements and 34 grounded logs after the curved branch and shrub pass. Native terrain and roots now use mesh LODs.

- 2026-12-29 01:24 UTC · Reviewed .build/review/branch. The ford now shows reflected banks and submerged stones, the sharp stem is gone, and curved alder limbs read clearly. A source trace showed that the step mask stored wetness where the walker expected grass. Aligned it with the four terrain channels and set wet shingle steps to stone.

- 2026-12-29 01:27 UTC · The 64-ray canopy transport pass completed in 100 s. Added 1,623 cushions of scanned moss on upward-facing rock, wood and root triangles and embedded 24 pine root sections. The expanded assembly validation and all 34 log support checks passed.
