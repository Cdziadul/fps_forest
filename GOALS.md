# Brackenwood objectives

Brackenwood is an offline, explorable cinematic old-growth forest built with **Godot 4.8 and Blender 5.1** for Windows 11. Phase 1 delivered the first-person forest. Phase 2 adds a human player character and a natural walk to that same world.

The [character workflow](Docs/Character.md) records the source decision, verified coordinate convention and measured A-pose body.

## Phase 2 acceptance criteria

1. **Character.** A photorealistic middle-aged male lumberjack looks at home in the forest at full-body and close viewing distances. His proportions, face, hair, hands, skin, lighting and shadows hold up in actual Godot frames.
2. **Clothing.** His outfit includes weathered work boots, denim jeans and a flannel shirt with visibly rolled sleeves. Material, thickness, fit and folds remain convincing at rest and in motion.
3. **Reusable model.** Deliver editable Blender source with a standard A-pose rest skeleton, skin weights and separate animation actions. A standard T-pose is also acceptable. It must be possible to author another action and return to the rest pose without rebuilding the rig.
4. **Walking.** In the live forest he settles naturally at rest, starts, walks, turns and stops without a visible loop seam, stiff limbs, sliding planted boots or obvious clipping. Check both feet on the trail, uneven ground and the ford.
5. **Matched pace.** Set normal player and camera travel speed from the measured distance and duration of a complete walk cycle. Both views follow the same physical player. Match the visible stride and surface footsteps to actual grounded movement, including slowing in water and stopping at obstacles.
6. **Views.** Start with the current clear first-person view. Each press of **V** switches between it and a third-person view that shows the full character in open space. Retain position, heading, walk progress and controls across switches. Keep the camera out of the character, terrain and solid obstacles.
7. **Proof.** Verify in Godot and a standalone offline Windows build. Inspect real close-ups and consecutive frames of the walk in the forest. Retain the editable assets, source and license records, control instructions and test results.

**Performance is deferred.** Preserve the four presets and existing visual quality. Phase 2 has no FPS threshold, benchmarking requirement or optimization pass. The original measurements describe the forest-only release.

## Phase 1 acceptance criteria and continuing constraints

The original targets below describe the delivered forest. During Phase 2 the view and performance decisions above take precedence over the original body restriction, FPS target and profiling work.

1. Ship a complete editable Godot project, source assets and an independently runnable Windows 11 x64 executable with every required runtime file. No account or network dependency for play.
2. Compose a roughly 50 × 50 m walking area, framed by natural barriers and extended scenery. Include undulating ground, small clearings and several distinct views. Make the opening shot a strong first impression.
3. Aim for photorealism, convincing scale and a cohesive, subdued earthy palette. Feature mature irregular trees, bark, root flares, mossy rocks, fallen timber, dense varied ferns, grasses, leaves and debris. Eliminate obvious repetition, floating props, exposed world edges and plastic-looking surfaces.
4. Use warm morning sunlight, cooler indirect light, detailed occlusion, dynamic foliage shadows, gentle volumetric haze with shafts, subtle pollen, restrained grading and believable exposure. Vary wind in branches, leaves, ferns and grass.
5. Provide natural WASD walking and mouse look. Collide with terrain and major objects. Escape must pause or exit. Show no body, HUD, crosshair or unnecessary menus. Avoid excessive camera motion or blur.
6. Blend forest wind, rustling foliage and distance-synchronized footsteps matched to surfaces. Exclude music, voices, narrative, NPCs, combat, gameplay systems, maps, scoring, multiplayer and online features.
7. Provide Low, Medium, High and Epic presets. Optimize the default toward consistent 60 FPS at 1920 × 1080 on a 6 GB RTX 4050 Laptop GPU. Evaluate the tradeoffs of shadows, lighting, foliage density, instancing, culling and scaling.
8. Launch, visually inspect and iteratively refine actual rendered output. Playtest and benchmark the packaged application. Record measured frame rate, GPU utilization and memory where available, with no inferred target-device results.
9. Deliver the build and project alongside a README for building, running and controls, traceable license documentation, representative screenshots, performance records, known limitations and worthwhile improvements.

Visual excellence and immersion take precedence over scope. Ask the user only for consequential blockers that cannot be resolved autonomously.
