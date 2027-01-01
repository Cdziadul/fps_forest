# Brackenwood milestones

## Phase 2 — The player character

**One numbered phase per session, with reasoning set to Medium.** Work in order. The first unchecked box is the next phase. Each phase uses the verified outputs of the preceding phases. Leave the game and its documentation accurate at each stopping point.

Reusable prompt for a fresh session

> Read AGENTS.md and the current handoff. Complete only the first unchecked Phase 2 item in PLAN.md, verify its exit checks, update the project Markdown files and stop. If work remains on that item, leave it unchecked and record exactly where to resume.

- Before work, compare the handoff with Git, the relevant files and the last evidence. Record long operations in [HANDOFF.md](HANDOFF.md) before running them.
- After the checks pass, tick only that box. Append commands, measurements, review paths and any limitations to [PROGRESS.md](PROGRESS.md). Refresh the handoff with the next ID, inputs and first command. If a check fails, record the failing case and continue that phase next time.
- Save review material under `.build/review/character/<phase>/`. Use Blender to check construction and deformation, Godot to judge the look in the forest and the Windows build for final acceptance. Review movement in sequence at normal speed and frame by frame.
- Keep the original forest and its release intact. No FPS target, benchmark pass or visual quality reductions for performance in this plan. See [GOALS.md](GOALS.md) for acceptance criteria.

### Build the character in Blender

- [x] **2.01 — Prove the asset and import workflow.** Choose a workable source for a realistic human and clothes. Use original work or assets whose terms allow modification, editable project delivery and offline game distribution. Record provenance, license terms, source paths, units, orientation and export settings in `Docs/Character.md`. Test a minimal Blender-to-GLB import in a scratch Godot scene before detailed work.
  - **Pass when** a measured sample keeps its dimensions, points forward along Godot −Z and stands on Y = 0. Record the repeatable export/import commands and the specific base or authoring route for 2.02. Keep test geometry out of the game.

- [x] **2.02 — Shape the body in a reusable rest pose.** Create `ArtSource/Character/Lumberjack.blend`. Fit realistic adult proportions to the existing Walker, using its 1.77 m capsule and 1.64 m eye height as references. Use a standard A-pose by default, or retain a suitable T-pose. Set the origin between the soles and allow for boot thickness. Extend `Tools/asset_manifest.py` and source records as needed for character files.
  - **Pass when** the source reopens cleanly, front and side views show plausible proportions, shoulder, elbow, hip and knee topology supports bending, and scale and eye height are documented. Verify the updated source index with `Tools/asset_manifest.py --check`. Keep indexing new inputs in later phases.

- [x] **2.03 — Give the man a recognizable age and natural hands.** Refine the face, eyelids, eyes, hairline, skin, exposed forearms and hands. Use subtle age cues, varied skin roughness and believable knuckles, nails and finger lengths.
  - **Pass when** front, profile and three-quarter close-ups read as the same middle-aged man. Inspect both hands for fused fingers, unnatural thumbs and seams at the wrists and neck. Save the editable geometry and textures.

- [x] **2.04 — Fit jeans and work boots.** Model denim with seams, pockets, knee folds and cuffs. Give the boots shaped leather uppers, laces, soles, tread and wear. Mark heel and forefoot contact points for each boot.
  - **Pass when** both boots rest on the same ground plane, the fit looks plausible from front, side and rear, and the cuffs meet the uppers without exposed gaps. Record the final sole and eye heights.

- [x] **2.05 — Fit the rolled-sleeve flannel.** Shape the collar, placket, buttons, shoulder seams, waist folds and thick rolled cuffs. Map the plaid at a consistent fabric scale and show the exposed forearms.
  - **Pass when** the rolls read from both sides, the checks follow panels without obvious stretching, and the shirt sits naturally over the waistband with no visible body intersections at rest.

- [x] **2.06 — Match the forest's realism.** Export the clothed character for a temporary Godot preview in the existing grove. Inspect the face, hair, hands, flannel, denim and leather under morning sun and in shade. Correct material scale, normals, roughness, color and contact shadows on the character. Preserve the forest lighting.
  - **Pass when** actual full-body front, back and side frames and close-ups show a consistent human scale, distinct materials and natural skin. Save matched views for later comparison and verify that normal game startup is unchanged.

### Rig and animate

- [x] **2.07 — Bind and test the reusable skeleton.** Create or adapt a humanoid armature. Weight the body, clothing and boots together. Keep authoring controls separate from exported deform bones. Document bone names, root, rest pose and how to add an action in `Docs/Character.md`.
  - **Pass when** a disposable test action bends shoulders, elbows, hips, knees, ankles and fingers without collapsed joints, detached clothing or exposed skin through cloth. Clear it, reopen the file and verify the original A/T rest pose and weights survive.

- [x] **2.08 — Author the natural walk and measure it.** Save separate relaxed `Idle` and looping `Walk` actions. Work from one heel strike to the next strike of that same foot. Include weight transfer, heel roll, toe-off, knee flexion, pelvic rotation, opposing arm swing and relaxed fingers. Measure forward travel before baking an in-place runtime copy. Keep the editable traveling action.
  - **Pass when** several repeated cycles show planted feet, natural weight and a seamless loop from the side, front and rear. Record full-cycle distance **D** in metres, duration **T** in seconds, left and right contact times and the implied pace **D / T** in `Docs/Character.md`. Check that restoring travel to the in-place copy reproduces the planted contacts.

### Connect the player and both views

- [x] **2.09 — Attach the animated model to Walker.** Export the skinned GLB and materials to `Forest/assets/character/`. Create `Forest/scenes/player_visual.tscn` as a child scene of `Walker` in `grove.tscn`. Keep `Walker/Body` as the only player collider and `Walker/Eye` as the default camera. Settle into idle and hide the mesh from the first-person view.
  - **Pass when** a fresh Godot import resolves all resources. Preview both clips through the live skeleton in the grove from a test camera. Verify the loop duration and contact poses against 2.08, no root drift, no change to the opening view and a passing headless suite.

- [x] **2.10 — Toggle third person with V.** Add a collision-aware follow camera that frames head to boots in clear space. Ignore the player's capsule, retract near trunks, rocks and slopes and smoothly recover. Retain mouse look and camera-relative WASD. Handle one toggle per press, including key repeat, and use the active camera for exposure. Keep captures and the original camera path in first person by default.
  - **Pass when** tests in `Forest/scripts/verification.gd` send V through the normal input handler using the test device. Check both directions while stopped and moving, holding V, repeated switches and obstacle recovery. Confirm one active camera, no visible body in first person, no position or heading reset and no camera passing through the mesh.

- [x] **2.11 — Match player and camera speed to the walk.** In `Forest/scripts/walker.gd`, replace the fixed 1.78 m/s dry pace with **D / T**. Let `move_and_slide()` alone translate the player. Both cameras follow Walker. Advance the in-place cycle by grounded horizontal distance actually traveled divided by **D**. Blend to idle as movement stops. Turn the visual toward actual travel for sideways, backward and diagonal input without rotating the controls.
  - **Pass when** steady walking covers **D** per full cycle at natural playback speed in both views. Log measured distance, elapsed time and cycles over several strides. Verify acceleration, braking, normalized diagonals, the existing water slowdown and blocked movement. Update speed-dependent WASD, diagonal and route timing checks using the recorded gait values. Do not relax collision or route checks.

- [x] **2.12 - Synchronize surface footsteps.** Use the two contact times from 2.08 and the same distance-driven cycle as the visible feet. Replace the independent 0.785/0.691 m step thresholds. Keep `material_underfoot()` in Walker, the `step_taken` signal and the five sound banks in `soundscape.gd`. Handle phase wrap, resets and view switches without duplicate sounds.
  - **Pass when** a trace shows one sound per planted contact across several cycles, including water, and none while stationary or pushing into an obstacle. Check all five surfaces. Replace the old 0.78 m cadence assertion with expected contacts derived from the recorded cycle and distance.

- [x] **2.13 — Refine the walk on the actual trail.** Review starts, stops, reversals, turns, slopes, low steps, the ford and narrow gaps. Inspect planted boot positions, clothing, camera clearance and footstep timing. Correct visible sliding, hovering, penetration and abrupt transitions. Add terrain adjustment only where the evidence warrants it.
  - **Pass when** consecutive Godot frames show convincing motion from behind and from a side review camera. Complete the existing roughly 43 m route, compare the same input in both views and switch mid-stride without a phase jump. Run headless and graphical `--verify` with the new checks and retain the logs.

### Verify the Windows build

- [ ] **2.14 — Package and review the playable result.** Reimport from a clean project copy and export Windows Desktop x64 to a separate `Distribution/Brackenwood-Character/` folder. Preserve the original executable and its performance evidence. Update the README, V control, character authoring notes, credits and source manifest. Include the applicable notices with the build.
  - **Pass when** the standalone build runs offline and passes headless and graphical checks. Review real packaged frames at rest and in motion in both views, including a V switch, obstacle recovery and the ford. Check WASD, mouse, F1–F4, Escape and footsteps. Reopen the Blender source, verify the source index and record evidence against each Phase 2 goal. Leave unverified work open.

## Phase 1 — Completed forest demo

The original M1–M9 checks below describe the forest-only release. They remain historical evidence.

| ID | State | Work and verification |
|---|---|---|
| M1 | Done | Inventory the machine, establish Godot, Blender, export templates, Python and offline asset sources. Verify versions and available rendering device. |
| M2 | Done | Prepare licensed scans, crown atlases, PBR texture sets and sound library. Check imports, alpha cutouts, audio decode and Blender library. |
| M3 | Done | Generate terrain, creek, major objects, tree variations, view anchors and collision data. Validate all binary ranges with Tools/assemble.py --check. |
| M4 | Done | Convert the assembly to editable Godot resources. Implement surface shaders, environment, camera and first live frame capture. Verify a nonblank scene, materials, scale and lighting. |
| M5 | Done | Build layered understory, fine debris, contact shading and indirect light. Validate placement against paths, rocks, slopes, creek and view anchors. |
| M6 | Done | Implement and test collision, boundary treatment, WASD, mouse, Escape, audio, wind and airborne dust. Test walking and obstruction cases. |
| M7 | Done | Tune multiple rendered views, fix visible defects and compare quality settings. Establish four usable presets and a repeatable benchmark. |
| M8 | Done | Export and launch Windows x64 release. Verify offline operation, controls, captures, frame times, utilization and memory on available hardware. Iterate until sound, look and performance are acceptable or limits are documented. |
| M9 | Done | Finish README, source and license manifest, polished screenshots, performance report, limitations, final project and handoff checks. |
