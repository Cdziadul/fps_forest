# Character authoring and interchange

## Source decision for 2.02

Build the lumberjack from original geometry in Blender 5.1.2. Start with a mirrored half torso made from transverse quad rings. Bridge the pelvis to the leg loops, route the shoulder loops around the deltoid into the armpit and add support rings on either side of each bend. Keep the subdivision cage editable. Shape the head and hands from original loops. Fit front and profile silhouettes together in a relaxed A-pose with palms inward, arms about 40 degrees from the torso and slightly bent elbows and knees. Use the 1.77 m Walker capsule and 1.64 m eye line as clothed references. Reserve about 30 mm under the bare feet for soles and check the actual thickness when fitting boots.

Later, duplicate fitted regions into separate garment panels, offset them for ease and retopologize across joints. Give denim and flannel their own seam loops and UVs, build the rolled cuffs as layered cloth and model each boot around a foot last with a separate outsole. Paint original wear masks and bake procedural weave, plaid, leather grain and skin detail to portable texture maps. This keeps both fit and surface detail editable without a generator dependency.

| Source or output | Location | Status |
|---|---|---|
| Original gauge and measurement code | [Blender generator](../Tools/character_probe.py) and [Godot check](../Tools/character_measure.gd) | Verified in 2.01 |
| Disposable Godot project and gauge.glb | `.build/review/character/2.01/` | Local only |
| [Editable body](../ArtSource/Character/Lumberjack.blend) | `ArtSource/Character/Lumberjack.blend` | A-pose with 2.03 skin and hair, 2.04 jeans and work boots, 2.05 rolled flannel and 2.07 armature |
| Original skin and hair textures | Inside Lumberjack.blend | Pigment attributes and material nodes |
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

The crown is within 1 mm of Walker's capsule height. The eye line marks the intended eye centres. The 2.02 head and inward-facing hands were simple volumes. The arms spread about 40 degrees from vertical. In profile the elbows sit behind the wrists and the knees ahead of the ankles.

In the 2.02 blockout the Hip, Shoulder, Knee and Elbow groups selected the bending regions for inspection. A shared saddle connects the legs. Each shoulder opening leads into a 16-vertex loop around the upper arm. Five successive rings span each elbow and knee. Preserve these loops when refining the mesh. See the 2.07 flexion review below.

Run from the repository root with Blender 5.1.2. The [review](../Tools/character_review.py) checks the 2.02 modifier stack, joint patches, eye line, height, manifold edges and intersections, then renders front and side construction views in memory without saving scene changes. Evidence goes to `.build/review/character/2.02/`. Adjust checks as the source evolves.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
& $blender --background .build\review\character\2.02\Lumberjack.blend --python-exit-code 1 --python Tools\character_review.py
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

## Face and hands in 2.03

Open the current source for continued modeling. Use Material Preview or Rendered shading to see the color attributes. The body retains its X mirror and subdivision. Each hand grows from the wrist ring, with four webbed bases across the palm and a lateral thumb opening. The neck connects directly into the head. Eyes are shaped corneal patches with painted irises for a fixed forward gaze. Lids, ears, nails and tapered hair ribbons are separate mirrored meshes in the same coordinates. Select those meshes with the body when preparing future binds and exports.

Edit the point color attribute named `Pigment` on each mesh. The Weathered skin node tree uses object coordinates in metres for coarse mottling, local roughness and pore bump. These procedural textures live in the blend file. Bake to portable maps for the planned engine preview. Hair and whiskers carry root-to-tip geometry with color per strand. Retain two-sided rendering for the fine ribbons.

The [detail generator](../Tools/character_detail.py) requires the exact 2.02 vertex order. It writes to scratch and does not preserve later edits. If that input is missing, regenerate it with the body script in a fresh workspace. The [review script](../Tools/detail_review.py) creates temporary cameras and lights in memory. Run from the repository root.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
& $blender -b .build\review\character\2.02\Lumberjack.blend --python-exit-code 1 -P Tools\character_detail.py
if ($LASTEXITCODE) { throw 'Detail generation failed' }
& $blender -b ArtSource\Character\Lumberjack.blend --python-exit-code 1 -P Tools\detail_review.py
if ($LASTEXITCODE) { throw 'Detail review failed' }
& .\.build\py\Scripts\python.exe Tools\asset_manifest.py --check
```

## Jeans and work boots in 2.04

Continue from the saved source. The Workwear collection contains the fitted jeans, layers of denim, leather, rubber and hardware, and four non-rendering contact markers. Coordinates are in metres in Blender. Positive X is the wearer's right. The hem dips behind the ankle. The shaft and padded collar extend inside the hem. Keep the overlapping layers together when weighting. The 2.07 bind includes mesh copies of the seam and lace curves. The materials use object-space noise for local fading, leather wear and grain. Preserve the original nodes when baking for the engine.

| Marker pair | Blender X for L / R | Y | Z |
|---|---:|---:|---:|
| Heel.L and Heel.R | -0.156 / +0.156 | -0.049 | 0 |
| Forefoot.L and Forefoot.R | -0.156 / +0.156 | 0.107 | 0 |

Both soles rest at Z = 0.000 m. The bare plantar surface remains at 0.030 m and EyeLine at 1.640 m. The boot shafts reach 0.205 m. The turned hems start near 0.140 m and rise to 0.180 m at their highest edges. The review checks ground contact with rays through the actual tread at all four markers. These measurements describe the rest pose only.

The [workwear generator](../Tools/character_workwear.py) takes only the preserved 2.03 input. It writes the 2.04 scratch file. Use the [review](../Tools/workwear_review.py) separately on the saved source for measurements. Omit the final `-- check` to include the five Cycles views. Run from the repository root.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
& $blender -b .build\review\character\2.03\Lumberjack.blend --python-exit-code 1 -P Tools\character_workwear.py
if ($LASTEXITCODE) { throw 'Workwear generation failed' }
& $blender -b ArtSource\Character\Lumberjack.blend --python-exit-code 1 -P Tools\workwear_review.py -- check
if ($LASTEXITCODE) { throw 'Workwear review failed' }
& .\.build\py\Scripts\python.exe Tools\asset_manifest.py --check
```

## Rolled flannel in 2.05

The Flannel collection keeps the front and back, button stand, horn buttons, chest pockets, collar leaves and neck band, sleeves and two turnbacks per arm editable. The Grain UV layer uses one 72 mm repeat per tile. Crosswise distances follow the curved panels. The pocket pieces, collar leaves and cuff rolls turn the grain 45 degrees. The brushed cotton material combines warp and weft color bands with fine procedural bump. Preserve these repeating coordinates when baking into a separate atlas on the export copy. Convert the seam curves on that copy.

Run the [pattern generator](../Tools/character_flannel.py) only on the archived 2.04 input. It writes a scratch blend under .build/review/character/2.05. The [review script](../Tools/flannel_review.py) checks the reopened source. Omit the final `-- check` to render the five construction views.

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
& $blender -b .build\review\character\2.04\Lumberjack.blend --python-exit-code 1 -P Tools\character_flannel.py
if ($LASTEXITCODE) { throw 'Flannel generation failed' }
& $blender -b ArtSource\Character\Lumberjack.blend --python-exit-code 1 -P Tools\flannel_review.py -- check
if ($LASTEXITCODE) { throw 'Flannel review failed' }
& .\.build\py\Scripts\python.exe Tools\asset_manifest.py --check
```

## Grove lighting study in 2.06

From the repository root, regenerate the static study in this order. Check each exit before continuing. The console window size can differ from the rendered 1920 × 1080 viewport.

```powershell
$py = '.\.build\py\Scripts\python.exe'
$g = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
$b = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$d = '.build/review/character/2.06'
& $b -b ArtSource/Character/Lumberjack.blend --python-exit-code 1 -P Tools/character_preview.py
& $py Tools/character_occlusion.py
& $py Tools/character_surfaces.py
& $g --path Forest --windowed --resolution 1200x1000 --script "$pwd/Tools/character_preview.gd" -- --quality=high
```

The Blender process evaluates mirrors, subdivision and curves in memory. It exports rest.glb without saving the blend. The Python pass expects identity transforms and tightly packed accessors from this export. It traces 32 directions with a 23 mm falloff against the dressed mesh, darkening recessed Pigment vertices in shaded.glb. Keep this static reference separate from animation data. Reassess occlusion near moving joints when baking the runtime maps.

The external SceneTree loads the actual grove and an extra review camera. It binds the maps by material name. Cotton follows the 72 mm Grain repeat with the glTF V flip reversed for the weft. Skin, denim and boot leather use local triplanar repeats of 100, 200 and 133 mm. Color maps are sRGB. Roughness and tangent normals are linear. Transfer the appearance to deforming UVs before runtime use to avoid texture sliding.

Each location uses the lowest spread across four boot contacts near a trail waypoint. The sole sits 2 mm below the lowest sample. Save sun- and shade- views of front, back, side, face, shirt, hand and boots in the phase folder. Use the same model-local camera offsets and fields of view for later comparisons. Foliage moves and canopy shadows are dappled.

## Reusable armature in 2.07

Open the saved Lumberjack.blend. Select Woodsman and enter Pose Mode. Its 52 bones use the original A-pose. The armature object stays at identity. The ground-level Root points along +Y. Key travel on that bone and body sway on Pelvis. The rig uses direct FK. All bones belong to the animation hierarchy. There are no IK targets or control bones to export. Keep the four contact empties out of the exported skeleton. Heel follows Foot and Forefoot follows Toe.

| Chain | Names in parent order |
|---|---|
| Centre | Root, Pelvis, Spine, Chest, Neck, Head |
| From Chest | Clavicle, UpperArm, Forearm, Hand |
| From Hand | Index, Middle, Ring, Little and Thumb each take 1, 2, 3 from palm to tip |
| From Pelvis | Thigh, Shin, Foot, Toe |

Append .L for negative X or .R for positive X to each limb and digit name, for example Index2.R. The original Hip, Shoulder, Knee, Elbow and EyeLine groups are selection aids. Only groups matching bone names drive the armature. The final modifier uses linear skinning after symmetry and surface construction. Matching spatial falloffs keep seams, garment panels and anatomy together. Nails follow the last digit bones. The skinned seam and lace meshes have editable curve backups in the unlinked **Unbound curve originals** collection. Find it under Blender File in the Outliner. Link it only for pattern edits and keep duplicates out of the export.

### Add an action

1. Turn off Auto Keying. In the Dope Sheet choose Action Editor with Woodsman active. Preserve an existing action with the shield icon before unlinking it. In Pose Mode select all bones and clear location, rotation and scale with Alt-G, Alt-R and Alt-S.
2. Create a new action, give it a unique name and enable the shield. Key the starting pose with I using Location & Rotation. Use quaternion rotation for the joints. Move to each new frame, pose and insert keys. Scrub through both sides and watch the boot markers.
3. To return to the A-pose, unlink the action and clear the transforms again. Rest Position temporarily bypasses animation for inspection. Switch back to Pose Position before editing or testing. Never apply a flexed pose as the armature rest pose.

### Recheck the bind

Run from the repository root. The optional render flag saves front, side, rear and right-hand Workbench views of the evaluated meshes for all five frames. These check deformation only. The disposable action flexes both shoulders by 28 degrees, elbows by 21 and 55, hips by -14 and 26, knees by 15 and 45, ankles by ±10 and digit joints by 15, 26 and 12. The feet are free in this test. Grounded motion belongs to 2.08. Each frame tests the skin against the Workwear and Flannel meshes. The enclosed top of each welt contacts the bare sole at rest height 32 mm. The test checks the face in foot space and rejects contact elsewhere.

~~~powershell
$b = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$s = 'ArtSource/Character/Lumberjack.blend'
$d = '.build/review/character/2.07'
& $b -b $s --python-exit-code 1 -P Tools/rig_review.py -- render
if ($LASTEXITCODE) { throw 'Rig review failed' }
~~~

The review removes its action and checks restored coordinates in memory. It never saves over the source. To reproduce the initial bind locally, run the command below **only on the unrigged 2.05 archive**. It writes a scratch blend in the 2.07 review folder. The generator depends on the original digit topology. Continue future animation work in the reviewed ArtSource file.

~~~powershell
& $b -b .build/review/character/2.05/Lumberjack.blend --python-exit-code 1 -P Tools/character_rig.py
& $b -b "$d/Lumberjack.blend" --python-exit-code 1 -P Tools/rig_review.py
~~~
