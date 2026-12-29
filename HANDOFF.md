# Brackenwood handoff

## Current checkpoint

M7. 64-ray indirect lighting finished on 2.43 million occlusion triangles. The new assembly has 272 meshes, 3,126 groups and 41,655 instances. High and Medium now use spatial FSR with TAA, Epic uses native-resolution FSR2. Added warped bark, fern color tuning, five surface probes, a boulder walk test and 14 --survey views.

## Objective and required results

The original brief called for a photorealistic, peaceful 50 × 50 m wilderness prototype for Windows 11. The user switched from Unreal to Godot and Blender. Preserve the morning sun, volumetric beams, detailed PBR forest, wind, footsteps, camera-only exploration, collision, four presets and offline play. Target 1080p at 60 FPS on an RTX 4050 Laptop with 6 GB. Deliver the editable source, standalone runtime, README, licenses, real screenshots and measured performance. See GOALS.md for all acceptance checks and exclusions.

## Completed work and decisions

- M1–M6 are verified in PLAN.md and PROGRESS.md. Godot 4.8 Forward+ uses Vulkan. The original NVIDIA GPU probe failed and a repeat reported access blocked by the OS. Confirm the actual device on each later test. Do not reboot. Intel results are valid only for Intel.
- M6 added Forest/scripts/walker.gd, soundscape.gd and verification.gd, connected by grove.gd and grove.tscn. The 42.90 m traversal and 59 checks passed with --verify after reducing ford shingle size. The mixer recording is .build/mix.wav. The motes shader responds to sunlight and shadow. Runtime captures in .build/review/motion and pollen confirmed wind movement and particles.
- The user prefers visual fidelity over gameplay. Authored landmarks are combined with seeded scattering. World units are metres. +Y is up, -Z is north. The trailhead is at x -3.4, z 18.7, yaw 15.5 degrees right of north, pitch -3 degrees. Sun direction towards the light is normalized (0.63,0.49,-0.77). The ford crosses water at y 0.
- The offline cache separates Blender and Python processing from the Godot runtime. Bake resources under Forest for export. The playable edge is around ±25 m. Terrain collision covers ±27 m. Extended scenery continues approximately 100 m.
- Git is on master with no commits. The project directories, .gitignore and five tracking files are untracked. .build, Forest/.godot and Distribution are ignored. Preserve all of them. No commit, push or deploy is authorized.

## Paths and data format

- Tools/acquire.py, materials.py, sound.py, import_profiles.py and specimens.py produce ArtSource, Forest/assets and .build/meshes. Source scans have files.json records. Woodland Library.blend uses relative paths. Texture suffix _c carries color and any cutout alpha. _n carries tangent normal XY, roughness and height. Render masks and packed data are linear.
- Tools/land.py, trees.py, composition.py, geometry.py and assemble.py produce .build/assembly and the surface map. The six view anchors and stream centreline are in plan.json under extra. The latest checkpoint has 254 models, 3,023 groups, 40,021 placements and 218 cylinder records. Tools/check_world.py also tests the log supports, vegetation offsets and starting clearance. Tools/radiance.py --rays 32 builds the Embree ground light map. Tools/forest_floor.py provides terrain-following roots and Tools/undergrowth.py distributes the botanical layers. The native Godot asset builder is Tools/bake.gd. It saves Forest/generated/woods.scn and external materials. Forest/scripts/grove.gd and Forest/shaders handle the lighting, surface materials and capture mode. Inspect .build/review/grounded for six intermediate renders.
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
& $godot --path Forest --windowed --resolution 320x180 --audio-driver Dummy --script (Resolve-Path .build\gpu.gd).Path
& $godot --headless --path Forest --import
& $py Tools\import_profiles.py
& $godot --headless --path Forest --import
```

If authoring inputs change, regenerate with the relevant stage only. Mesh extraction is `& $blender --background --factory-startup --python-exit-code 1 --python Tools\specimens.py`. The assembly rebuild is `& $py Tools\assemble.py`. Full materials/import can take minutes. The metadata download and mesh pipeline have already run. The Windows export templates live in .build/engine/editor_data/export_templates/4.8.stable.

## Remaining work in order

M7 art iteration, presets and profiling. M8 release export and Windows tests. M9 final documentation and validation. See PLAN.md for the checks. The section below supersedes older status notes as work advances.

## Live checkpoint

**2026-12-29 01:27 UTC**  M7. 64-ray indirect lighting finished on 2.43 million occlusion triangles. The new assembly has 272 meshes, 3,126 groups and 41,655 instances. High and Medium now use spatial FSR with TAA, Epic uses native-resolution FSR2. Added warped bark, fern color tuning, five surface probes, a boulder walk test and 14 --survey views.

Confirm the final native bake line in .build/bake_recent.log. Then run the tests below. Review boundary images for gaps, close detail for floating roots or clay seams, and compare all four presets before profiling.

```powershell
Get-Content .build\bake_recent.log -Tail 6
& $godot --headless --path Forest --fixed-fps 60 --audio-driver Dummy --quit-after 4300 -- --verify
& $godot --path Forest --windowed --resolution 1152x648 --audio-driver Dummy --disable-vsync -- "--capture=$workspace\.build\review\survey" --size=1152x648 --quality=high --survey --frames=18
& $godot --path Forest --windowed --resolution 1920x1080 --audio-driver Dummy --disable-vsync -- "--capture=$workspace\.build\review\roots2" --size=1920x1080 --quality=high --all --frames=24
```
