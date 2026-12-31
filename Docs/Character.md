# Character authoring and interchange

## Source decision for 2.02

Build the lumberjack from original geometry in Blender 5.1.2. Start with a mirrored half torso made from transverse quad rings. Bridge the pelvis to the leg loops, route the shoulder loops around the deltoid into the armpit and add support rings on either side of each bend. Keep the subdivision cage editable. Shape the head and hands from original loops. Fit front and profile silhouettes together in a relaxed A-pose with palms inward, arms about 40 degrees from the torso and slightly bent elbows and knees. Use the 1.77 m Walker capsule and 1.64 m eye line as clothed references. Reserve about 30 mm under the bare feet for soles and check the actual thickness when fitting boots.

Later, duplicate fitted regions into separate garment panels, offset them for ease and retopologize across joints. Give denim and flannel their own seam loops and UVs, build the rolled cuffs as layered cloth and model each boot around a foot last with a separate outsole. Paint original wear masks and bake procedural weave, plaid, leather grain and skin detail to portable texture maps. This keeps both fit and surface detail editable without a generator dependency.

| Source or output | Location | Status |
|---|---|---|
| Original gauge and measurement code | [Blender generator](../Tools/character_probe.py) and [Godot check](../Tools/character_measure.gd) | Verified in 2.01 |
| Disposable Godot project and gauge.glb | `.build/review/character/2.01/` | Local only |
| [Editable body](../ArtSource/Character/Lumberjack.blend) | `ArtSource/Character/Lumberjack.blend` | A-pose in 2.02, clothing pending |
| Original texture sources | `ArtSource/Character/Textures/` | Planned |
| Skinned runtime export | `Forest/assets/character/` | Planned for 2.09 |

**Provenance and terms.** The gauge was written for this project. The selected character workflow uses only project-created meshes, maps, rig and actions. No external base, scan, pattern, add-on asset or source URL applies. No third-party character license requires attribution or restricts modification, editable source delivery or offline game distribution. This workflow grants no new public license. Index the actual inputs with `Tools/asset_manifest.py` as they are created. If any outside source is introduced, first document its author, URL, license and permission for all three uses.

## Coordinate convention

Use metric units at scale 1.0. Put the origin on the ground between the soles. In Blender use +Z up and **+Y forward**. Use identity object rotation and unit scale before binding. The glTF Y-up export maps (x, y, z) to (x, z, -y), so a neutral Godot instance faces Walker's -Z with +Y up. Use the scene importer at root scale 1 with no corrective parent transform.

## Rest body in 2.02

Use the saved Blender file for further edits. The [body generator](../Tools/character_body.py) recreates only the original blockout in scratch. It converts millimetres to metres and leaves the X mirror and two levels of Catmull-Clark subdivision editable. The single mesh has identity transforms. Its origin sits between the feet on the future outsole plane at Z = 0.

| Landmark | Blender height in metres |
|---|---:|
| Bare plantar surface | 0.030 |
| Knee centre ring | 0.500 |
| Elbow centre | 1.148 |
| EyeLine cage group | 1.640 |
| Subdivided crown | 1.77084 |

The crown is within 1 mm of Walker's capsule height. The eye line marks the intended eye centres. The head and inward-facing hands are simple volumes for now. The arms spread about 40 degrees from vertical. In profile the elbows sit behind the wrists and the knees ahead of the ankles.

The Hip, Shoulder, Knee and Elbow groups select the bending regions for inspection, with no skin weights yet. A shared saddle connects the legs. Each shoulder opening leads into a 16-vertex loop around the upper arm. Five successive rings span each elbow and knee. Preserve these loops when refining the mesh. Test deformation with the skeleton in 2.07.

Run from the repository root with Blender 5.1.2. The [review](../Tools/character_review.py) checks the 2.02 modifier stack, joint patches, eye line, height, manifold edges and intersections, then renders front and side construction views in memory without saving scene changes. Evidence goes to `.build/review/character/2.02/`. Adjust checks as the source evolves.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
& $blender --background ArtSource\Character\Lumberjack.blend --python-exit-code 1 --python Tools\character_review.py
if ($LASTEXITCODE) { throw 'Body review failed' }
& .\.build\py\Scripts\python.exe Tools\asset_manifest.py --check
```

## Repeat the static probe

Run in PowerShell at the repository root. The generator starts empty, selects only the gauge and exports binary glTF with Y-up enabled, modifier application and animation disabled, and remaining factory defaults. It creates a separate project and copies the measurement script there. Godot imports the GLB as a PackedScene. The check instantiates it under the scene tree root and measures transformed triangle vertices after tree entry.

```powershell
$godot = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$d = '.build\review\character\2.01'
& $blender --background --factory-startup --python-exit-code 1 --python Tools\character_probe.py
if ($LASTEXITCODE) { throw 'Export failed' }
& $godot --headless --path $d --import
if ($LASTEXITCODE) { throw 'Import failed' }
& $godot --headless --path $d --log-file "$pwd\$d\verified.log" --script res://measure.gd
if ($LASTEXITCODE) { throw 'Measurement failed' }
```

Require the PASS line and zero exits. Blender measured XYZ 0.60 × 0.80 × 1.77 m. Godot 4.8 stable measured XYZ 0.60 × 1.77 × 0.80 m, from (-0.30, 0, -0.60) to (0.30, 1.77, 0.20). The pointed front vertex landed at (0, 0, -0.60) and a rear corner at (0.30, 0, 0.20). The floor was Y = 0. Tolerance was 0.1 mm. This test covers static geometry only. Verify materials, skinning and action export separately in their scheduled phases.
