# Brackenwood 0.2.0

Open **Brackenwood.exe** on Windows 11 x64 with a Vulkan-capable graphics card. The forest and player are embedded in the executable. You can play offline. Keep the [credits](Credits.md), [source manifest](Source-files.csv) and [engine notices](Godot-Notices.txt) with the game.

## Walk to the creek

Follow the path downhill using **W, A, S, D** and the **mouse**. You start in first person. Press **V** for a view behind the lumberjack. Press it again mid-stride to return to first person. In tight spaces the camera pulls forward and can hide the body until there is room again. At the ford the walker slows down and the sound changes as the boots reach the water.

**F1** selects Low, **F2** Medium, **F3** High and **F4** Epic. High is the initial default. The game saves your choice locally. **Escape** exits.

## What was checked

### Appearance and clothing

The sun and shade studies in Godot covered the face, hands, shirt, denim and boots. The rolled sleeves, plaid, beard and laced work boots read clearly at full length. In close-up the hairline is sharply defined, the skin is smooth and the eyes look rigid. The character falls short of photographic realism at that distance.

### Editable model

Blender 5.1.2 reopened the editable A-pose character with separate Idle, Walk and Walk_InPlace actions. The rig has 52 bones. The source review compared three reconstructed walk cycles with the traveling animation and checked both soles through stance and swing. The editable project includes the Blender file and instructions for adding actions in `Docs/Character.md`.

### Pace and contact

One full stride covers 1.32 m in 32 frames at 30 frames per second. That gives a normal walking speed of 1.2375 m/s. Water reduces speed to 81%. The controller advances the animation by distance traveled on the ground and plays a footstep every half cycle. Terrain adjustment affects the visual skeleton only. Contact checks measure heel and toe markers against collision surfaces. Small gaps or intersections with decorative stones, leaves and other details remain possible.

### Windows release checks

The clean Godot 4.8 project passed 338 headless checks. An isolated copy of the Windows x64 executable passed 338 headless and 359 graphical checks. The tests sent WASD, mouse motion, V, F1 through F4 and Escape through the game input handlers. The process had no observed TCP or UDP endpoints in 430 samples across three runs. The host network remained enabled.

At High, 1280 × 720 on the RTX 4050 Laptop GPU, 157 consecutive frames across five sequences showed an unobstructed opening, a switch while walking, camera recovery and both views at the ford. The test wall forced the body to disappear briefly. On recovery the shirt filled the centre of the view before the camera pulled back to show both boots again. The clothing stayed attached through the sampled steps.

The two cameras followed the same 42.82 m route with identical positions and stride progress over 2,167 ticks. Each pass produced 64 footfalls including three water steps. Maximum horizontal drift across 65 planted heel intervals was 0.102 mm rounded up. Absolute vertical marker error was 5.42 mm at the 95th percentile and 35.60 mm at worst. The 6.89-second stereo recording captured six leaf steps and one grass step. Separate contact checks covered wood, stone and water too.

The tested executable is 528,206,032 bytes. Its SHA-256 is `6ac80393fa599627d1cf1e221744a37ee11fb5a1de54e9b46b5ba83839c9690f`. The original forest performance figures apply only to version 0.1.0.
