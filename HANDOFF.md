# Brackenwood handoff

## Phase 2.07 complete - stop here

Objective and acceptance remain in GOALS.md and PLAN.md. Add one realistic lumberjack with rolled flannel, denim and boots, reusable A-pose, natural walk and matched camera speed. Preserve the default unobstructed first person view and add V for third person.

### Verified state

Phase 1 and 2.01 through 2.07 complete. Master d1616af includes 2.02. Uncommitted 2.03 through 2.07 changes in ArtSource/Character/Lumberjack.blend, Docs/Character.md, Docs/Credits.md, Docs/Source-files.csv, PLAN.md, PROGRESS.md, HANDOFF.md, Tools/asset_manifest.py and Tools/character_review.py. Untracked Tools/character_detail.py, detail_review.py, character_workwear.py, workwear_review.py, character_flannel.py, flannel_review.py, character_preview.py, character_preview.gd, character_surfaces.py, character_occlusion.py, character_rig.py and rig_review.py. No commit. Forest and Distribution unchanged.

Use the promoted ArtSource file. Earlier generators rebuild from earlier states. Do not bind preview GLBs. The 2.06 static reference uses Grain UVs with 72 mm repeat and local triplanar detail that needs deforming UVs for runtime. See Docs/Character.md. The 2.07 source has a 52-bone direct FK rig, mirrored skin and footwear, seam meshes, unlinked curve backups and four bone-parented contact markers. Use Root for travel, Pelvis for body weight. Positive X is .R. Keep marker empties out of runtime skeleton. Shared shoulder falloff fixed underarm collisions. Corrected a digit indexing error and capped influences at four. No blocker.

Evidence in .build/review/character/2.07. combined.log and verified.log passed. Reviewed front, back, side and hand frames 1-5. Zero exterior skin contacts. Internal plantar contact at welt top was checked separately. Cleared action and reopened with 163 meshes, 389040 weighted vertices and original A-pose. Index passed for 168 originals. These are Blender construction checks. No grounded motion or runtime skinning verified.

### Next session only - 2.08

Read tracking files and inspect disk. Confirm the matching hashes and PASS logs below. Record long operations first. Create a relaxed Idle and traveling Walk in a scratch copy. Review multiple loops front, side and rear for planted boots, weight and seam continuity. Record D, T, contacts and D/T. Bake an in-place copy and verify reconstructed travel. Keep both versions, update index and handoff and stop after 2.08. Then 2.09 through 2.14 remain in order.

~~~powershell
Set-Location 'C:\Users\craig\projects\fps_forest'
$py = '.\.build\py\Scripts\python.exe'
$g = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
$b = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$d = '.build/review/character/2.07'
$s = 'ArtSource/Character/Lumberjack.blend'

git status --short --branch --untracked-files=all
git log -1 --oneline
& $g --version
& $b --version
& $py --version
Get-Content Docs/Character.md
Get-Content "$d/combined.log","$d/verified.log","$d/index.log"
Get-FileHash $s,"$d/Lumberjack.blend" | Format-List
& $py Tools/asset_manifest.py --check
& $b $s
~~~


### Integration notes

- Use the existing `CharacterBody3D` named `Walker` in `Forest/scenes/grove.tscn`. Its origin is at the feet, +Y is up, -Z is forward, the capsule is 1.77 m tall and the smoothed eye is at 1.64 m. Keep one movement and collision controller so the camera and model stay together. Preserve a clean first-person start.
- `walker.gd` currently sets 1.78 m/s and a 0.81 water speed multiplier. Measure the gait in 2.08 before changing speed or contact timing. `verification.gd` includes fixed distance, time and cadence assumptions. `grove.gd` uses `Walker/Eye` for exposure and view placement. `soundscape.gd` listens for `step_taken`.
- `Tools/asset_manifest.py` rejects unindexed files in `ArtSource`. Keep trial files in scratch. Extend source coverage when adding more character inputs, including any third-party terms. Use the original A-pose workflow in Docs/Character.md.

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
