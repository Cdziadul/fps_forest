# Brackenwood handoff

## Current checkpoint

Paused at the user's request after the token limit was reached. M1–M7 are complete. M8 has a working Windows release, a validated isolated launch and four completed release benchmark runs. Resume M8 at counter validation and packaged screenshots, then finish M9 documentation and delivery checks. No build or test processes remained running at the checkpoint.

## Objective and required results

The original brief called for a photorealistic, peaceful 50 × 50 m wilderness prototype for Windows 11. The user switched from Unreal to Godot and Blender. Preserve the morning sun, volumetric beams, detailed PBR forest, wind, footsteps, camera-only exploration, collision, four presets and offline play. Target 1080p at 60 FPS on an RTX 4050 Laptop with 6 GB. Deliver the editable source, standalone runtime, README, licenses, real screenshots and measured performance. See GOALS.md for all acceptance checks and exclusions.

## Completed work and decisions

- M1–M7 are verified in PLAN.md and PROGRESS.md. Godot 4.8 Forward+ uses Vulkan. The original NVIDIA GPU probe failed and a repeat reported access blocked by the OS. Confirm the actual device on each later test. Do not reboot. Intel results are valid only for Intel. On resumption Godot now selects the RTX 4050 Laptop by default. Vulkan 1.3.278, 6141 MiB, driver 556.19. No device settings changed.
- M6 added Forest/scripts/walker.gd, soundscape.gd and verification.gd, connected by grove.gd and grove.tscn. The 42.90 m traversal and 59 checks passed with --verify after reducing ford shingle size. The mixer recording is .build/mix.wav. The motes shader responds to sunlight and shadow. Runtime captures in .build/review/motion and pollen confirmed wind movement and particles.
- The user prefers visual fidelity over gameplay. Authored landmarks are combined with seeded scattering. World units are metres. +Y is up, -Z is north. The trailhead is at x -3.4, z 18.7, yaw 15.5 degrees right of north, pitch -3 degrees. Sun direction towards the light is normalized (0.316,0.545,-0.779). The ford crosses water at y 0.
- The offline cache separates Blender and Python processing from the Godot runtime. Bake resources under Forest for export. The playable edge is around ±25 m. Terrain collision covers ±27 m. Extended scenery continues approximately 100 m.
- The baseline is master at 2273229. The working tree has 30 modified tracked files and new untracked files. Run `git status --short --branch --untracked-files=all` for the full list. Local work includes Forest assets, shaders, scripts, generated scene and export preset, the Tools scripts, Docs/Godot-Notices.txt and the tracking files. .build, Forest/.godot and Distribution are ignored. Preserve all of them. No commit, push or deploy is authorized.

## Paths and data format

- Tools/acquire.py, materials.py, sound.py, import_profiles.py and specimens.py produce ArtSource, Forest/assets and .build/meshes. Source scans have files.json records. Woodland Library.blend uses relative paths. Texture suffix _c carries color and any cutout alpha. _n carries tangent normal XY, roughness and height. Render masks and packed data are linear.
- Tools/land.py, trees.py, composition.py, geometry.py and assemble.py produce .build/assembly and the surface map. The six view anchors and stream centreline are in plan.json under extra. The scene has 292 models, 3,538 groups, 43,222 placements and 762 cylinder records. Tools/deadwood.py placed 77 wood brackets. Tools/stream.py bakes 44,569 connected cells and 33 hemispheres along the ford. Tools/check_world.py also tests the log supports, vegetation offsets and starting clearance. Tools/radiance.py --rays 96 builds the Embree ground light map. Tools/forest_floor.py provides terrain-following roots and Tools/undergrowth.py distributes the botanical layers. The native Godot asset builder is Tools/bake.gd. It saves Forest/generated/woods.scn and external materials. Forest/scripts/grove.gd and Forest/shaders handle the lighting, surface materials and capture mode. Inspect .build/review/grounded for six intermediate renders.
- In plan.json each model maps to [byte offset, material name list]. For each material, geometry.bin holds two little-endian int32 counts V,F followed by separate float32 arrays of V positions (3), normals (3), tangents (4), UVs (2), colors (4), then 3F int32 indices already flipped for Godot. Use ArrayMesh. Each group is [section, model, cellX, cellZ, endDistance, castShadow, startDistance, byteOffset, count]. Each transforms.bin record is a row-major 3 × 4 transform plus four custom floats, matching a 3D MultiMesh with custom data. Use byte offsets. Do not transpose the rows twice.
- height.bin stores 433 × 433 row-major float32 heights along +Z at 0.125 m. The baker makes a centred triangle mesh so collision matches the terrain and normals. wood.bin and stone.bin are flat triangle vertex triples. Use backface-aware concave ground tests. Physics cylinders are [kind, flattened transform, radius and height, surface]. The ground color channels store tread, turf, leaf litter and wetness. The surface map covers ±32 m. Forest/scenes/grove.tscn is the entry point. .build/api.json contains a runtime property dump for this engine version.
- Licenses still need a distribution manifest. See the Poly Haven license, ambientCG Moss002, Godot MIT and bundled notices. CC0 step and creek sources come via StarKnightt/island and forest via BrenoBertucci/Terrarium. Source URLs are in ArtSource/Audio/sources.json. Boughs.wav is an original generated sound. Do not publish private generation data.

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

## Remaining work in order

1. M8. Validate the High GPU utilization counter and review actual screenshots from the standalone build. Frame timing and input verification are complete.
2. M9. Verify the source manifest, write the README, asset and audio credits, and the performance report. Populate Screenshots and the distribution folder with the chosen release documentation and evidence. Check links, hashes, and the editable project, then update PLAN.md, PROGRESS.md and this handoff.

## Live checkpoint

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
