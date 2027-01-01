# Brackenwood handoff

## 2.14 complete - stop here

Phase 1 and 2.01 through 2.14 are packaged and reviewed. Preserve the offline first-person forest, V-toggle lumberjack, editable A-pose, grounded gait and sound. See GOALS.md for acceptance and Docs/Character-release.md for goal-by-goal evidence. Close-up facial realism remains limited, particularly skin, hairline and eyes. Camera recovery briefly crops the character. Contact checks sample collision markers. No benchmark was requested.

Master 148896c, initially clean, now uncommitted. Changed Forest/project.godot and export_presets.cfg for 0.2.0 and a separate default export to protect Phase 1. Forest/scripts/verification.gd adds optional frame readback during verification only. Updated README.md, Docs/Character.md, Credits.md, Source-files.csv, Tools/asset_manifest.py, PLAN.md, PROGRESS.md and this file. Added Docs/Character-release.md and Screenshots/Character/{Trail,Ford}.png. The ignored Distribution/Brackenwood-Character folder contains the EXE, README, credits, notices and manifest. No commit or deployment.

Blender reopened and passed, 168 sources verified. Cache-free source 338/338, isolated executable 338/338 and 359/359 graphical. All three isolated runs exited 0. Reviewed 157 frames and audio. No blocker or pending numbered task. No further action unless requested. Recheck from the project root with the following commands. Use fresh folders for rebuilds and preserve the evidence below.

~~~powershell
git status -sb
Get-FileHash Distribution/Brackenwood-Character/Brackenwood.exe,Distribution/Brackenwood/Brackenwood.exe
& ./.build/py/Scripts/python.exe Tools/asset_manifest.py --check
Get-Content .build/review/character/2.14/results.txt
~~~

## 2.14 operation log (completed)

Initial checkpoint on master148896c, initially clean
Package a separate offline x64 character build. Preserve Phase 1. Confirmed prior 338 and 359 passes. First update source index, preset and verification captures. Reopen the rig and verify 168 sources, then require clean copy, zero exits, 338 passes and embedded EXE. Next test isolated controls, sound and both views, document results and finish tracking. No blocker.
~~~powershell
$d="$pwd/.build/review/character/2.14"; $g='.\.build\engine\Godot_v4.8-stable_win64_console.exe'; $py='.\.build\py\Scripts\python.exe'; $b='C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'; $out="$pwd/Distribution/Brackenwood-Character"; $exe="$out/Brackenwood.exe"
& $b -b ArtSource/Character/Lumberjack.blend --python-exit-code 1 -P Tools/walk_review.py *> "$d/blender.log"
Get-Content "$d/blender.log" -Tail 6
& $py Tools/asset_manifest.py
& $py Tools/asset_manifest.py --check
if(Test-Path "$d/Forest"){throw 'Use a fresh directory'}
robocopy Forest "$d/Forest" /E /XD .godot /NFL /NDL > "$d/copy.log"
if($LASTEXITCODE -ge 8){throw 'Copy failed'}
& $g --headless --path "$d/Forest" --import *> "$d/import.log"
if($LASTEXITCODE){throw 'Import failed'}
& $g --headless --path "$d/Forest" --fixed-fps 60 -- --verify *> "$d/source.log"
if($LASTEXITCODE){throw 'Source failed'}
New-Item -ItemType Directory -Force $out | Out-Null
& $g --headless --path "$d/Forest" --export-release 'Windows Desktop' $exe *> "$d/export.log"
if($LASTEXITCODE){throw 'Export failed'}
Get-FileHash $exe
~~~

Blender 5.1.2 passed walk_review.py on the delivered source. Manifest generated and rechecked 168 originals. Cache-free import underway (259 copied). After export run the isolated EXE alone, require both --verify exits 0, no network endpoints observed, --audio-check WAV and review PNG sequences.

~~~powershell
& "$d/test.ps1"
~~~

While the clean textures import, check verification.gd against the working Forest cache. Require no script errors and 338 passes.
~~~powershell
& $g --headless --path Forest --fixed-fps 60 --log-file "$d/preflight.log" -- --verify
~~~

Working-cache preflight passed 338/338 including Escape. Pending clean build and isolated tests. After testing, bundle the notices, credits, README and manifest. Check SHA-256 equality, local links, stereo WAV levels and consecutive 720p images, then inspect the five review sheets.
~~~powershell
Copy-Item Docs/Character-release.md "$out/README.md"
Copy-Item Docs/Credits.md,Docs/Source-files.csv,Docs/Godot-Notices.txt $out
& $py "$d/check.py"
~~~
Clean import, source 338/338 and export passed. Non-debug 0.2.0.0 EXE 528206032 bytes, SHA-256 6ac80393fa599627d1cf1e221744a37ee11fb5a1de54e9b46b5ba83839c9690f. Running test.ps1 above.
Headless isolated 338/338 passed, 176 endpoint samples clear. Reviewed 30 opening, 41 switch and 38 recovery frames. switch-00051.png copied to Screenshots/Character/Trail.png. Waiting for graphical and audio runs. No change to original release.

## Phase 2.13 complete

Walker starts reversals while braking and keeps the stride through short drops. PlayerVisual staggers the return to idle and fits the boots to terrain with a heel and toe probe, a stance anchor and a two-bone solve. Only the visual rig adjusts. The capsule, clock, footsteps and first-person camera retain their previous roles.

Evidence under .build/review/character/2.13. Godot 4.8 exited 0 for head5.log (338/338), live3.log (359/359, High 960x540 RTX 4050 Laptop) and planted.log. Both runs covered 42.82 m, 99.7% grounded, 64 sounds including three in water. Follow replayed all 2,167 Eye steering ticks with zero position or cycle difference, including mid-stride V checks in water. Maximum horizontal drift across 65 flat heel intervals was 0.102 mm rounded up. Absolute stance height error over 2,540 full-blend grounded samples was 5.42 mm at the 95th percentile and 35.60 mm maximum. Markers measure physics surfaces, not every boot vertex or decorative mesh. Dummy audio checked timing without listening.

Reviewed 320 planted-*.png crops in 16-pose rear and side sequences through startup, the turn between obstacles, ascent, descent, wooden lip, bank, ford, stony exit, reversal and stop. Follow retained its 2.65 m arm here. Existing wall and slope checks exercise retraction. Clothing stayed attached and the alternate side angles cleared obstructions. Comparing scan.csv to planted.csv through frame 1083 (1,282 markers including transitions), absolute height error at the 95th percentile fell from 84.84 to 5.61 mm. Original captures had incorrect cropping or timing. Use planted only. The early head.log compile failure needed an explicit ray result type. Euler replay drifted 8.26 mm until both starts and absolute headings used the same basis. A separate check of final.csv revealed 146 mm of heel motion over the lip, prompting the anchor and PLANT regression.

Phase 1 and 2.01 through 2.13 complete. Retain the open first-person forest, V-toggle animated player, matched pace and sound and offline Windows delivery per GOALS.md. Master 5816cf4 with uncommitted work since 2.08 preserved. This phase changed Forest/scripts/player_visual.gd, walker.gd, verification.gd, Docs/Character.md, PLAN.md, PROGRESS.md and HANDOFF.md and added Tools/trail_review.gd. Distribution unchanged. No blocker.

Stop here. When requested resume 2.14 only. Read the project instructions, goals and plan, inspect current status and logs with the commands below. Then prepare a clean import and separate Distribution/Brackenwood-Character Windows export, update documentation and license records and verify the standalone app and Blender source per PLAN.md. Preserve the Phase 1 release. Record commands before long operations.

~~~powershell
git status -sb
git log -1 --oneline
Get-Content .build/review/character/2.13/head5.log,.build/review/character/2.13/live3.log -Tail 12
Get-Content Forest/export_presets.cfg,Docs/Character.md,README.md
~~~

Reproduce 2.13 from the project root with fresh log names if needed.

~~~powershell
$g='.\.build\engine\Godot_v4.8-stable_win64_console.exe'; $d='.build/review/character/2.13'; $tag='planted'
& $g --path Forest --windowed --resolution 1280x720 --fixed-fps 60 --audio-driver Dummy --log-file "$pwd/$d/$tag.log" --script "$pwd/Tools/trail_review.gd" -- --size=1280x720 --quality=high --tag=$tag
& $g --headless --path Forest --fixed-fps 60 --log-file "$pwd/$d/head5.log" -- --verify
& $g --path Forest --windowed --resolution 960x540 --audio-driver Dummy --log-file "$pwd/$d/live3.log" -- --verify --quality=high
~~~

## Phase 2.12 complete

Walker emits a step on each half-cycle crossing after resolving the floor. The animation and sounds share grounded travel, including acceleration and braking. Placement skips the starting right heel. The existing material lookup, signal and sound banks remain in use.

Godot 4.8 returned 0 with 318/318 headless and 339/339 graphical checks (High 960x540, RTX 4050 Laptop). In .build/review/character/2.12, head2.log and live.log have matching CONTACT records. Each traced 84 strikes within one physics tick, including seven on wood, seven on stone, eight in water, 61 on leaves and one on grass. The 42.83 m trail produced 64 sounds including three in the ford, with 99.7% grounded. The initial head.log missed grass because the route stayed on leaf litter there. Added a walk across the known grass patch. Silent resets, idle and wall stops passed, as did moving view changes in water. Dummy audio verified playback and bank selection without listening.

Phase 1 and 2.01 through 2.12 complete. Preserve the first-person forest, V-toggle character, gait and sounds, and offline delivery per GOALS.md. Master 5816cf4 with uncommitted work from 2.08 onward. This phase edited Forest/scripts/walker.gd and verification.gd, Docs/Character.md, PLAN.md, PROGRESS.md and HANDOFF.md. Distribution unchanged. No blocker.

Stop here. When requested start 2.13 only. Review consecutive rear and side Godot frames on the trail, compare identical input in both views and switch mid-stride per PLAN.md. Use a new 2.13 evidence directory for new runs. Packaging remains for 2.14. Inspect and reproduce 2.12 from the project root as follows.

~~~powershell
git status -sb
git log -1 --oneline
$g='.\.build\engine\Godot_v4.8-stable_win64_console.exe'; $d='.build/review/character/2.12'
Get-Content "$d/head2.log","$d/live.log" -Tail 10
Get-Content Forest/scripts/walker.gd,Forest/scripts/verification.gd,.build/review/character/2.11/review.gd
& $g --headless --path Forest --fixed-fps 60 --log-file "$pwd/$d/head2.log" -- --verify
& $g --path Forest --windowed --resolution 960x540 --audio-driver Dummy --log-file "$pwd/$d/live.log" -- --verify --quality=high
~~~

## Earlier checkpoints

## Phase 2.11 complete

Walker uses D/T, counts grounded horizontal cycles and steers PlayerVisual independently. Its manual AnimationTree blends Idle with the distance-sampled walk. Verification now includes a level lane, rig pose repetition, acceleration, braking, wall stops, water, physical key headings, diagonal speed and pace-based waypoint budgets. Existing collision, route and audio assertions retained.

Godot 4.8 exited 0 for head.log (130/130) and live.log (151/151, High 960x540, RTX 4050 Laptop) under .build/review/character/2.11. Each view covered 3.96001 m in 3.2 s for 3.00001 cycles. Water covered 3.20760 m and 2.43 cycles. Both routes covered 42.82 m with 99.7% grounded and 55 legacy steps. Fixed an inferred bool parse error and five heading failures (heading.log) by typing the test flag and smoothing travel for yaw only. Reviewed 20 consecutive High Godot frames in sheet.png through walking, braking and idle. Final heading error on that stop fell from 0.244 to 0.038 radians. See render.log and review.gd.

Phase 1 and 2.01 through 2.11 complete. Keep first-person forest startup, V-toggle animated player, gait-matched movement and steps, and offline Windows delivery per GOALS.md. Branch master at 5816cf4 with uncommitted 2.08 through 2.11 preserved. This phase changed Forest/scripts/walker.gd, player_visual.gd, verification.gd, Docs/Character.md, PLAN.md, PROGRESS.md and HANDOFF.md. Distribution unchanged. No blocker.

Stop here. Next session when requested do 2.12 only. Replace legacy thresholds with strikes each half cycle using Walker.cycles. Keep material_underfoot, step_taken and sound banks. Test wrap, placement, switches, blocked movement and all surfaces per PLAN.md. Then 2.13 trail review and 2.14 packaging remain. From root in PowerShell inspect state and logs first. Commands below reproduce 2.11. Use new log destinations for 2.12.

~~~powershell
git status -sb
git log -1 --oneline
Get-Content Forest/scripts/walker.gd,Forest/scripts/verification.gd,Forest/scripts/soundscape.gd
$g='.\.build\engine\Godot_v4.8-stable_win64_console.exe'; $d='.build/review/character/2.11';
Get-Content "$d/head.log","$d/live.log" -Tail 12
& $g --headless --path Forest --fixed-fps 60 --log-file "$pwd/$d/head.log" -- --verify
& $g --path Forest --windowed --resolution 960x540 --audio-driver Dummy --log-file "$pwd/$d/live.log" -- --verify --quality=high
& $g --path Forest --windowed --resolution 1280x720 --fixed-fps 30 --audio-driver Dummy --log-file "$pwd/$d/render.log" --script "$pwd/$d/review.gd" -- --quality=high
~~~

## Archived handoffs

# Brackenwood handoff

## Phase 2.10 complete - stop here

Phase 1 and 2.01 through 2.10 complete. Goal per GOALS.md and PLAN.md is a clear first-person forest with a V-toggle animated lumberjack, distance-matched walking and steps, and offline Windows delivery. V now switches once per press without resetting movement, orientation or playback. Walker owns both cameras for shared yaw and movement. Eye remains the capture and startup view. Follow sweeps a sphere excluding Walker, eases back and hides the mesh at tight clearance. See Docs/Character.md.

Master 5816cf4, uncommitted. Preserve 2.08 and 2.09 files listed below. This phase edited Forest/scenes/grove.tscn, Forest/scripts/walker.gd, grove.gd and verification.gd, Docs/Character.md, HANDOFF.md, PROGRESS.md and PLAN.md. Distribution unchanged. No blocker. Model still plays Idle during movement pending 2.11.

Godot 4.8 returned 0 for head2.log (104/104), live2.log (125/125, RTX 4050 Laptop, High, 960x540) and render2.log under .build/review/character/2.10. Both routes covered 42.90 m with 55 steps. Reviewed 00-13.png from the live grove at High, full body through mouse turns between clear Eye views. At the trunk and boulder locations the sweep shortened from 2.65 m to 1.79 and 1.85 m. Verification covers held V, moving and stationary switches, framing, terrain and progressive recovery from a close wall. Initial scratch quit leaked audio resources. Using grove.exit_app fixed it. Final logs clean.

## Next session - 2.11 only when requested

Run from project root in PowerShell. Check logs and current files, then implement D/T pace (1.32 m per 32/30 s), grounded distance playback, idle blends and visual heading per PLAN.md. Update speed-dependent checks and retain collision coverage. Record commands before long runs. Later phases are 2.12 sound, 2.13 trail review and 2.14 packaging.

~~~powershell
git status --short --branch
git log -1 --oneline
$g = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
$d = '.build/review/character/2.10'
& $g --version
Get-Content "$d/head2.log","$d/live2.log","$d/render2.log"
Get-Content Forest/scripts/walker.gd,Forest/scripts/player_visual.gd,Forest/scripts/verification.gd
# Recheck commands for 2.10
& $g --headless --path Forest -- --verify
& $g --path Forest --windowed --resolution 960x540 --audio-driver Dummy -- --verify --quality=high
& $g --path Forest --windowed --resolution 1280x720 --audio-driver Dummy --script "$pwd/$d/review.gd" -- --quality=high
~~~

## Phase 2.09 archive

Phase 1 and 2.01 through 2.09 are complete. See GOALS.md and PLAN.md for acceptance. Preserve the open first-person forest and reusable A-pose lumberjack. The goal includes a V camera toggle, distance-matched animation and steps, and offline Windows verification. Next is 2.10 only, then 2.11 pace, 2.12 sound, 2.13 trail review and 2.14 packaging.

Master 5816cf4 contains 2.07. Keep the uncommitted 2.08 blend, source index, character_walk.py and walk_review.py. 2.09 added Forest/assets/character, scenes/player_visual.tscn, scripts/player_visual.gd and its UID, Tools/character_export.py, character_timing.py and player_review.gd. Changed grove.tscn, a walker.gd comment, Tools/character_occlusion.py, character_surfaces.py, character_preview.gd and import_profiles.py. Tracking changes in Docs/Character.md, PLAN.md, PROGRESS.md and HANDOFF.md. Distribution remains unchanged.

Walker/PlayerVisual is hidden by default and plays Idle through its player property. The child inherits the feet origin and -Z forward. Body is the sole collider and Eye remains current. Keep one controller. Retain all animation keys and the zero-based GLB timestamps. Frame reduction and a one-frame lead caused errors during import. See Docs/Character.md for rebuild commands and PROGRESS.md for Blender validation warnings. The GLB is 167,656,480 bytes. No publication or commit. Traveling Walk remains in the source. D 1.32 m, T 32/30 s, pace 1.2375 m/s. Right strike 0 s, left 16/30 s.

Evidence in .build/review/character/2.09. Both live and fresh rigs passed three cycles per clip with zero root drift and under 0.002 mm marker error. Both headless suites passed 71/71. Reviewed rendered front idle and side walk sequences and clear opening. No blocker. Travel, terrain adjustment and the new standalone build remain unverified. Do not change movement speed or step thresholds during 2.10.

## Archived 2.09 resumption notes (superseded)

Read project instructions and tracking files. Compare hashes against PROGRESS.md, then inspect input, exposure, view placement and verification. Log long operations before running. Implement the collision-aware V camera and its input and recovery checks in PLAN.md. Keep captures first person. Stop after 2.10.

~~~powershell
Set-Location 'C:\Users\craig\projects\fps_forest'
git status --short --branch --untracked-files=all
git log -1 --oneline
$g = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
$py = '.\.build\py\Scripts\python.exe'
$b = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$d = '.build/review/character/2.09'
& $g --version
& $b --version
& $py --version
Get-FileHash ArtSource/Character/Lumberjack.blend,Forest/assets/character/lumberjack.glb | Format-List
Get-Content "$d/pose.log","$d/check.log","$d/fresh-rig.log","$d/fresh-check.log"
Get-Content Forest/scenes/grove.tscn,Forest/scenes/player_visual.tscn,Forest/scripts/player_visual.gd,Forest/scripts/walker.gd,Forest/scripts/grove.gd,Forest/scripts/verification.gd
~~~

---

<details>
<summary>Phase 1 archive - historical handoffs, release commands and evidence</summary>

The archived commands, branch references, performance targets and completion statements below apply only to Phase 1. Resume Phase 2 from the current checkpoint above.

## Phase 1 closing checkpoint

M1–M9 are complete. The original Windows release, eight packaged screenshots, credits, source manifest and performance report are in place. A cache-free Godot copy imported and exported successfully, and the re-export passed the headless suite. No milestone remains open. See the final delivery checkpoint below.

## Objective and required results

The original brief called for a photorealistic, peaceful 50 × 50 m wilderness prototype for Windows 11. The user switched from Unreal to Godot and Blender. Preserve the morning sun, volumetric beams, detailed PBR forest, wind, footsteps, camera-only exploration, collision, four presets and offline play. Target 1080p at 60 FPS on an RTX 4050 Laptop with 6 GB. Deliver the editable source, standalone runtime, README, licenses, real screenshots and measured performance. See GOALS.md for all acceptance checks and exclusions.

## Completed work and decisions

- M1–M7 are verified in PLAN.md and PROGRESS.md. Godot 4.8 Forward+ uses Vulkan. The original NVIDIA GPU probe failed and a repeat reported access blocked by the OS. Confirm the actual device on each later test. Do not reboot. Intel results are valid only for Intel. On resumption Godot now selects the RTX 4050 Laptop by default. Vulkan 1.3.278, 6141 MiB, driver 556.19. No device settings changed.
- M6 added Forest/scripts/walker.gd, soundscape.gd and verification.gd, connected by grove.gd and grove.tscn. The 42.90 m traversal and 59 checks passed with --verify after reducing ford shingle size. The mixer recording is .build/mix.wav. The motes shader responds to sunlight and shadow. Runtime captures in .build/review/motion and pollen confirmed wind movement and particles.
- The user prefers visual fidelity over gameplay. Authored landmarks are combined with seeded scattering. World units are metres. +Y is up, -Z is north. The trailhead is at x -3.4, z 18.7, yaw 15.5 degrees right of north, pitch -3 degrees. Sun direction towards the light is normalized (0.316,0.545,-0.779). The ford crosses water at y 0.
- The offline cache separates Blender and Python processing from the Godot runtime. Bake resources under Forest for export. The playable edge is around ±25 m. Terrain collision covers ±27 m. Extended scenery continues approximately 100 m.
- The working branch is `master` at `4e87e0d`. The implementation and Godot notices are in that commit. Release documentation, screenshots, benchmark counter handling and checkpoint updates are local changes. Run `git status --short --branch --untracked-files=all` for the full list. Preserve ignored build tools, caches, evidence and distribution files in `.build`, `Forest/.godot` and `Distribution`.

## Paths and data format

- Tools/acquire.py, materials.py, sound.py, import_profiles.py and specimens.py produce ArtSource, Forest/assets and .build/meshes. Source scans have files.json records. Woodland Library.blend uses relative paths. Texture suffix _c carries color and any cutout alpha. _n carries tangent normal XY, roughness and height. Render masks and packed data are linear.
- Tools/land.py, trees.py, composition.py, geometry.py and assemble.py produce .build/assembly and the surface map. The six view anchors and stream centreline are in plan.json under extra. The scene has 292 models, 3,538 groups, 43,222 placements and 762 cylinder records. Tools/deadwood.py placed 77 wood brackets. Tools/stream.py bakes 44,569 connected cells and 33 hemispheres along the ford. Tools/check_world.py also tests the log supports, vegetation offsets and starting clearance. Tools/radiance.py --rays 96 builds the Embree ground light map. Tools/forest_floor.py provides terrain-following roots and Tools/undergrowth.py distributes the botanical layers. The native Godot asset builder is Tools/bake.gd. It saves Forest/generated/woods.scn and external materials. Forest/scripts/grove.gd and Forest/shaders handle the lighting, surface materials and capture mode. Inspect .build/review/grounded for six intermediate renders.
- In plan.json each model maps to [byte offset, material name list]. For each material, geometry.bin holds two little-endian int32 counts V,F followed by separate float32 arrays of V positions (3), normals (3), tangents (4), UVs (2), colors (4), then 3F int32 indices already flipped for Godot. Use ArrayMesh. Each group is [section, model, cellX, cellZ, endDistance, castShadow, startDistance, byteOffset, count]. Each transforms.bin record is a row-major 3 × 4 transform plus four custom floats, matching a 3D MultiMesh with custom data. Use byte offsets. Do not transpose the rows twice.
- height.bin stores 433 × 433 row-major float32 heights along +Z at 0.125 m. The baker makes a centred triangle mesh so collision matches the terrain and normals. wood.bin and stone.bin are flat triangle vertex triples. Use backface-aware concave ground tests. Physics cylinders are [kind, flattened transform, radius and height, surface]. The ground color channels store tread, turf, leaf litter and wetness. The surface map covers ±32 m. Forest/scenes/grove.tscn is the entry point. .build/api.json contains a runtime property dump for this engine version.
- License documentation and the source manifest are in `Docs` and the distribution copy. CC0 steps and creek audio come through StarKnightt/island and the forest bed through BrenoBertucci/Terrarium. Source URLs are in `ArtSource/Audio/sources.json`. `Boughs.wav` is an original generated sound. Keep private generation data local.

## Resume from PowerShell

Run in C:\Users\craig\projects\fps_forest. First read AGENTS.md and the latest checkpoint below, inspect Git and verify the files. Skip work already validated.

```powershell
Set-Location 'C:\Users\craig\projects\fps_forest'
$workspace = (Get-Location).Path
$py = '.\.build\py\Scripts\python.exe'
$godot = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$env:PYTHONUTF8 = '1'
git status --short --branch
& $py Tools\assemble.py --check
& $godot --version
nvidia-smi -L
```

If authoring inputs change, regenerate with the relevant stage only. Mesh extraction is `& $blender --background --factory-startup --python-exit-code 1 --python Tools\specimens.py`. The assembly rebuild is `& $py Tools\assemble.py`. To refresh changed runtime assets, run `& $godot --headless --path Forest --import`, `& $py Tools\import_profiles.py`, and the import command again. The metadata download and mesh pipeline have already run. The Windows export templates live in .build/engine/editor_data/export_templates/4.8.stable. The current executable and scene do not need rebuilding for documentation, captures or a counter-only fix.

## Previous release checkpoint

### Verified at the pause

- The standalone Windows x64 executable is `Distribution/Brackenwood/Brackenwood.exe`, version 0.1.0.0, 444,200,824 bytes, with embedded project data. SHA256 is `f3d036860291786cf81c45174ce570c2de6648187307df8732389dfb5f2830c9`. The same executable ran by itself under `.build/Isolated Release/Game`.
- `.build/Isolated Release/Evidence/checks.json` records 71 headless and 92 graphical checks passed. The 42.90 m walk and F1–F4 switching passed. The game closed through Escape and had zero observed TCP/UDP endpoints across 219 samples. `walk.wav` has 6.869 s of 48 kHz stereo with peak −13.28 dBFS and RMS −36.28 dBFS. The tool could not render audio for listening in this session. Keep the objective recording results and note the listening limitation if a listening check is still unavailable.
- All four 24-second benchmarks finished after the interruption. Raw JSON, per-frame CSVs, Windows counter samples and `summary.csv` are in `.build/Release Profiling/20261229-125411-547`. Verified the release hash, packaged non-debug build, RTX 4050 Laptop, Vulkan, WASAPI, 1920 × 1080 and V-sync off. Low averaged 286.19 FPS at 62.5% render scale, Medium 163.11 at 80%, High 91.33 and Epic 78.45 at native resolution. High stayed above 78.31 FPS in every quarter, with p99 13.426 ms and zero of 2,192 frames exceeding 16.67 ms. Epic had five frames above 16.67 ms.
- One Windows High utilization sample at 12:55:35.3538 UTC reports 182125740805566 percent. Preserve the raw run. High frame times and memory readings are available independently. Do not cite the High mean utilization in the original summary. Validate process 3D percentages before aggregation and document exclusions. Rerun High alone if needed. Record utilization as unavailable if it cannot be established reliably.
- `Tools/asset_manifest.py` was written just before the interruption and has not been run. `Docs/Godot-Notices.txt` is generated. The README, license narrative, performance report and final screenshots remain unwritten. `.build/review/bark_final` and other review folders contain source-project captures. Use actual packaged frames for release evidence.

### First commands on resumption

```powershell
$run = Join-Path $workspace '.build\Release Profiling\20261229-125411-547'
$exe = Join-Path $workspace 'Distribution\Brackenwood\Brackenwood.exe'
Get-FileHash -LiteralPath $exe
Import-Csv -LiteralPath "$run\summary.csv"
Import-Csv -LiteralPath "$run\High\windows-gpu.csv" |
    Where-Object { [double]$_.Process3DPercent -lt 0 -or [double]$_.Process3DPercent -gt 100 }
& $py Tools\asset_manifest.py
& $py Tools\asset_manifest.py --check
```

For release captures, use an isolated release EXE and write to the review folder first. Review the PNGs before copying to Screenshots. Use `--survey` for perimeter views and `--details` for close-ups in separate capture runs. Keep the benchmark and capture runs sequential.

```powershell
$exe = Join-Path $workspace '.build\Isolated Release\Game\Brackenwood.exe'
$capture = Join-Path $workspace '.build\review\release_high'
$log = Join-Path $workspace '.build\review\release_high.log'
$argsForCapture = @('--windowed','--resolution','1920x1080','--disable-vsync',
    '--audio-driver','Dummy','--log-file',('"' + $log + '"'),'--',
    ('"--capture=' + $capture + '"'),'--size=1920x1080','--quality=high','--all','--frames=46')
$captureProcess = Start-Process -FilePath $exe -WorkingDirectory (Split-Path -Parent $exe) -ArgumentList $argsForCapture -PassThru -Wait
Get-Content -LiteralPath $log
Get-ChildItem -LiteralPath $capture -Filter '*.png'
```

Success means a zero exit code, six 1920 × 1080 PNGs, a High RTX 4050 startup log and no warnings or errors. After fixing the High counter aggregation in the host script, a targeted repeat uses `& .\Tools\Benchmark.ps1 -Quality High -Seconds 24 -Results "$workspace\.build\Release Profiling" -Executable "$workspace\Distribution\Brackenwood\Brackenwood.exe"`. Keep earlier raw files.

For M9 credits, start with ArtSource/Audio/sources.json, the [island credits](https://github.com/StarKnightt/island/blob/master/CREDITS.md) and the [Terrarium credits](https://github.com/BrenoBertucci/Terrarium/blob/main/assets/audio/CREDITS.md). The forest loop uses TinyWorlds, the creek uses Hitrison, leaves use PotatokingXII, grass uses sillygrizzlies, stone uses Phil25, wood uses Anthousai and water steps combine savataivanov with 13FPanska_Marval_Lukas. For art, use the per-set Poly Haven records, the [Poly Haven license](https://polyhaven.com/license) and the [ambientCG license](https://docs.ambientcg.com/license/).

## Release verification resumption

Master is clean at 4e87e0d before release edits. The executable, scene, isolated test JSON, and four-run CSV are present. Filter out-of-range Windows 3D samples during aggregation while preserving raw CSV and memory measurements. Run the 24-second High repeat with `Tools/Benchmark.ps1 -Quality High -Results ".build/Release Profiling" -Executable "Distribution/Brackenwood/Brackenwood.exe"`. Capture the same hash-matched isolated executable in High with the above command, then repeat with `--survey` and `--details` in separate folders. Success requires valid render and timing evidence or a documented device limitation. Independently run `& ./.build/py/Scripts/python.exe Tools/asset_manifest.py` and repeat with `--check` for source verification.

## M8 verified, M9 delivery checks

The release hash is unchanged. Reviewed 25 packaged frames, and the High repeat validated utilization across 21 samples (96.63%), 90.45 FPS, 13.656 ms p99, zero frames past 16.67 ms. The restricted shell produced a Godot certificate store error during graphical capture. All capture modes exited 0 and earlier isolated logs showed no such error. Source manifest generation and read-only verification both passed for 167 files. M9 is active, with README, credits and manifest in place.

Before final packaging, verify a cache-free editable project. Copy Forest into a fresh .build/Source Delivery Check/Forest using `robocopy Forest ".build/Source Delivery Check/Forest" /E /XD .godot` (Robocopy codes below 8 are successful). Use the local Godot console executable with `--headless --path ".build/Source Delivery Check/Forest" --import`, `--headless --path ".build/Source Delivery Check/Forest" -- --verify` and `--headless --path ".build/Source Delivery Check/Forest" --export-release "Windows Desktop" "../Brackenwood-Reexport.exe"`. Verify the re-export with `--headless -- --verify`. Success is a fresh import and export with 71 source and 71 re-export checks. Keep the tested original EXE as the delivery binary. Master remains at 4e87e0d with local project and documentation changes.

## Final delivery checkpoint

M9 passed. Launch `Distribution/Brackenwood/Brackenwood.exe` or open `Forest/project.godot` with Godot 4.8 stable. The release folder includes its own README, benchmark script, credits, Godot notices, source manifest, measured results and eight 1080p High screenshots. The repository README links to these deliverables and explains source builds. The original tested executable was kept. Its SHA-256 remains `f3d036860291786cf81c45174ce570c2de6648187307df8732389dfb5f2830c9`.

The fresh source check is under `.build/Source Delivery Check`. Import and export completed. The source and re-export each passed 71 headless checks with zero failures. The re-export is a separate 444,200,824-byte validation artifact. The only logged engine error was the certificate-store access message from the restricted shell. The original packaged test passed 92 graphical checks. Blender 5.1.2 opened 77 objects and resolved all 61 external images. Assembly verification, the 167-file source manifest, local documentation links, screenshot dimensions and provenance, benchmark records and package copies passed.

The remaining caveats are documented in `Docs/Performance.md`, including the final packaged audio listening limitation and performance coverage limited to the measured laptop and route. `master` remains at `4e87e0d` with local changes to `HANDOFF.md`, `PLAN.md`, `PROGRESS.md`, `Tools/Benchmark.ps1`, and new README, Docs and Screenshots files. The finished package remains local and ignored under Distribution. No build or test process remains active.

There are no pending actions for this milestone plan. To recheck delivery later, run `Get-FileHash -LiteralPath Distribution/Brackenwood/Brackenwood.exe`, `& ./.build/py/Scripts/python.exe Tools/asset_manifest.py --check` and `git status --short --branch --untracked-files=all`. For a new export, follow the repository README and rerun release tests before replacing benchmark evidence.

</details>
