# Brackenwood work log

Times use UTC. The initial M1–M7 work is now in Git at 2273229. Subsequent changes here remain local.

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

## 2026-12-29 · Second resumption

- 12:19 UTC · Checked all five tracking files, Git and tools. Confirmed the final woods.scn bake and 14 Intel survey images completed after the previous note. The structural check passed with 272 models, 3,126 groups, 41,655 placements and 7,656,632 triangles before culling. Vulkan now selects the NVIDIA GeForce RTX 4050 Laptop, 6141 MiB, driver 556.19, without any system changes. Prior timings were Intel only.
- 12:20 UTC · M7 verified .build/verify_m7.log with 71 passed including boulder, five surface probes and a 42.90 m walk. A cleanup warning appeared in the console after headless exit. Confirmed all 34 log support tests and inspected .build/review/survey and roots2. NVIDIA source High 80% spatial FSR plus TAA at 1920 × 1080 averaged 146.43 FPS over 24 s, p95 8.636 ms. Baseline only, see .build/rtx_start.
- 12:23 UTC · M7 · Confirmed the earlier --fixed-fps run quit before audio mixdown. Waiting on a monotonic clock in soundscape.gd fixed the verbose exit and retained all 71 passes. Compared RTX frames in .build/review/compare_low, compare_medium, roots2, compare_epic and rtx_taa100. Native FSR2 resolves bright fern edges and bark much better than 80% spatial FSR + TAA. North perimeter has an underplanted distant slope.
- 12:25 UTC · M7 · RTX 4050 source Epic at native 1080p with FSR2 and Dummy audio measured 92.07 FPS, p95 13.12 ms on the 24 s route. At the opening, isolating shadows saved 3.44 ms of 12.37 GPU ms. Glow and SSAO saved 2.08, canopy 1.22, fog 1.16 and fine vegetation 0.27 ms. See .build/rtx_costs. Independent support check found 2,701 sorrels and 5,279 leaves lifted more than 2 mm inside ±26.5 m on bilinear heights. Rooted scans and per-leaf triangle fitting in progress.
- 12:28 UTC · M7 · New check samples the actual triangles under fourteen sections. All 5,325 leaves and 5,425 sorrels in ±26.5 m reach the ground. Extended thickets, sparse casting sprays, better root seats and short stacked trunk colliders baked. Verified the 42.90 m route, 71/71 probes and clean Escape. The new .build/assembly is backed by .build/meshes and the prior version remains in .build/before_m7.
- 12:33 UTC · M7 · Reviewed six live High 1080p frames and fourteen perimeter views. Native FSR2, sparse overhead branch shadows and the extended margin improved ground and boundary depth. Reworked bark grain and moss wrapping, anchored sorrel movement, reduced haze, tested screen-space bounce and inspected the new branch close-up. See .build/review/grain, grain2 and perimeter.
- 12:36 UTC · M7 · The 96-ray ground lighting completed on 2,519,834 triangles in 90.05 s. All 513 × 513 channel checks passed. The initial current solve found a gravel bar west of the walking rim. Allowed shallow flow through porous shingle, kept the large rock banks impermeable. Tools/stream.py now solves 44,569 connected cells with 4.26e-14 residual and traces 33 hemispheres for off-screen water reflections.
- 12:40 UTC · M7 · Entered tests through mouse events and hotkeys as well as WASD. Splitting physical keyboard and test device IDs fixed an initial WASD test issue. Passed 71/71 headless and 92/92 on RTX Vulkan with no preference file written. Native High ran 92.52 and 91.96 FPS at 1080p over two 24 s route runs. The folder named tuned_epic was the second High run, as confirmed by the JSON.
- 12:45 UTC · M7 · Native High at 1080p on the RTX 4050 averaged 91.01 FPS (p99 13.308 ms) in .build/candidate/high. At Epic, changing 8192 to 4096 retained needle detail in the matched shadow4 and shadow8 frames while improving the opening from 52.75 to 68.59 FPS. Overall .build/alt_epic averaged 78.64 FPS with 0 of 1,888 frames above 16.67 ms. Medium with AO and glow averaged 162.36 FPS. Selected the 4096 atlas, kept four cascades on Epic. V-sync on for normal play, disabled explicitly for benchmarks.
- 12:50 UTC · M7 done · 292 meshes, 3,538 spatial groups, 43,222 instances and 7,981,618 authored triangles. Rechecked all support and binary tests. The original transform, geometry and collision bytes are unchanged before the 77 attached brackets, so no earlier field needs rebaking. Adjusted the shelf sizes after inspecting the close-ups in .build/review/bark_final. Verified all 71 headless checks again. Added the application icon and export preset.
- 12:52 UTC · M8 · Godot Windows Desktop export succeeded without warnings. The first embedded 444,200,824-byte release showed version 0.1.0.0. Copied it to .build/Isolated Release/Game with no other files. The copy matched SHA256 and passed 71 headless checks. Corrected a positional Select-String argument in the shell validation and read the saved results directly.
- 12:54 UTC · M8 · Isolated Windows build f3d036860291786cf81c45174ce570c2de6648187307df8732389dfb5f2830c9 passed 71 headless and 92 graphical checks at 1920 × 1080 High, including the 42.90 m walk and all presets. No TCP/UDP endpoint observed across 219 process snapshots. 6.869 s audio at 48 kHz stereo, peak −13.28 dBFS. No display preference saved. Evidence in .build/Isolated Release/Evidence.
- M8 pause checkpoint · All four release benchmarks completed in .build/Release Profiling/20261229-125411-547. High at native 1080p on the RTX 4050 Laptop averaged 91.33 FPS with p99 13.426 ms and zero frames above 16.67 ms. One impossible Windows High utilization sample invalidated that aggregate. The packaged screenshots and documentation are pending. Tools/asset_manifest.py exists and has yet to be run. See HANDOFF.md for the exact resume sequence.

- M8 done. Reviewed 25 native 1080p packaged High frames on RTX 4050 Laptop, including six authored views, 14 survey views and five details. All capture runs exited 0. Godot logged a root certificate store startup error in the current restricted shell. Earlier isolated verification logs were clean. High repeat in .build/Release Profiling/20261229-192213-313 measured 90.45 FPS, p99 13.656 ms, zero frames above 16.67 ms, and 96.63% mean process 3D utilization across 21 valid samples. Benchmark.ps1 preserves all raw samples and counts invalid utilization values separately. The packaged recording was measurable, but audio input is unavailable for listening in this session.

- M9 started. The saved manifest and its read-only check both verified 167 original files across all retained sources, including 28 Poly Haven sets.

- M9 done. Cache-free Godot import and Windows x64 re-export completed in .build/Source Delivery Check. Source and re-export each passed 71/71 runtime checks. Blender opened the 77-object library and resolved all 61 external images. Verified source manifest, assembly, original build digest, eight 1080p screenshot copies, benchmark rows and local documentation links. Shipped the original benchmarked executable alongside the README, performance report, benchmark script, results CSV, credits, notices and source manifest in Distribution/Brackenwood. All nine milestones are complete.

## 2026-12-31 - Phase 2 planning

- Planned a photorealistic middle-aged player in work boots, jeans and rolled-sleeve flannel. Updated AGENTS.md, GOALS.md, PLAN.md and HANDOFF.md for 14 separately verifiable sessions at Medium reasoning. The first open item is 2.01. No implementation box is checked.
- Reviewed the scene, movement, camera, sound, verification and source-index code. The plan keeps first person as the default, adds V for third person and uses distance per full walk cycle divided by cycle duration to set normal speed. Footstep events follow the same gait. Performance work is deferred.
- Verified the starting branch was clean at `8e331fc`. Version commands returned Godot 4.8 stable, Blender 5.1.2 and Python 3.11.9. `Get-FileHash` matched the original executable to `.build/Isolated Release/Evidence/checks.json`. Reviewed the saved 71/71 headless and 92/92 graphical results and both 71/71 source delivery logs. These checks describe the existing forest release. No game code, assets or binaries changed.
- Checked all 14 ordered, unchecked items for individual pass criteria. Verified local tracking links, the 2.01 handoff, the unchanged M1-M9 table and earlier log entries. The repository's `git diff --check` passed.

## 2026-12-31 - 2.01 complete

- Confirmed master at 8e331fc, the original executable SHA-256 and prior 71 headless / 92 graphical passes. No forest changes or release retest.
- Selected original Blender quad modeling, fitted garment panels and original surface maps. [Character notes](Docs/Character.md) contain source terms, settings and full PowerShell commands.
- Ran Blender with `--background --factory-startup --python-exit-code 1 --python Tools\character_probe.py`, then Godot with `--headless --path .build\review\character\2.01 --import` and the same headless path with `--log-file "$pwd\$d\verified.log" --script res://measure.gd` where $d is that scratch path. All exited 0.
- Discarded the initial measurement due to premature global transform access. Deferred the check and guarded tree entry. Blender XYZ 0.60 x 0.80 x 1.77 m became Godot XYZ 0.60 x 1.77 x 0.80 m. Forward tip at -0.60 Z, rear at +0.20 Z, base Y = 0. Passed within 0.1 mm.
- Evidence in `.build/review/character/2.01/` includes export.log, import.log, measure.log and verified.log. Restricted shell reported certificate store, user directory, default log and editor RichTextLabel image errors. Explicit scratch logging left only the certificate diagnostic during final measurement. No external resources were needed. Static test only.

## 2026-12-31 - 2.02 complete

- Confirmed 2.01 verified.log, Walker references and tool versions. Ran `& $blender --background --factory-startup --python-exit-code 1 --python Tools\character_body.py` and `& $blender --background "$d\Lumberjack.blend" --python-exit-code 1 --python Tools\character_review.py` with $d set to .build/review/character/2.02. The first cage had ten underarm face intersections. Repositioned and rotated the first three deltoid rings and repeated both commands.
- Reviewed front.png and side.png from the reopened scratch source. Broad shoulders taper to the waist, arms clear the ribs and the slight elbow and knee bends are visible in profile. Both feet reserve 30 mm for soles. Copied the reviewed file to ArtSource/Character/Lumberjack.blend. Confirmed matching SHA-256 and reran the review against that path using the command in [Character.md](Docs/Character.md).
- verified.log records a clean Blender 5.1.2 reopen and zero intersections on both manifold surfaces. Mirrored cage has 2,242 vertices and 2,252 faces. Each half has 56 hip quads and 64 each for shoulder, knee and elbow patches. Subdivided crown 1.770837 m, EyeLine 1.640 m, ground origin zero. Construction review only. Face and hand detail and rigged bending tests remain scheduled.
- Extended Tools/asset_manifest.py and ran `& $py Tools\asset_manifest.py` then `& $py Tools\asset_manifest.py --check`. Both passed with 168 originals and 28 Poly Haven sets. index.log is beside the views. No runtime or release changes.
