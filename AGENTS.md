# Brackenwood operating instructions

Follow the user's global instructions in ~/.codex/AGENTS.md. The active engine is Godot 4.8 with Blender 5.1 for authoring. The user replaced Unreal Engine. Keep that decision unless they change it.

- On resumption read HANDOFF.md, GOALS.md, PLAN.md and PROGRESS.md. Check Git, files, tools and the last successful test against disk. Resume at the first incomplete milestone. Do not redo verified work without a reason.
- For the Phase 2 character plan, use one numbered phase per medium-reasoning session. Finish its checks and handoff, then stop. If interrupted or a check fails, keep that phase open and record the exact next action. Continue into another phase only if the user requests it.
- Work autonomously. Before each long operation record its purpose, exact command, inputs and success condition in HANDOFF.md. After each milestone verify the result, mark PLAN.md, append evidence to PROGRESS.md and refresh HANDOFF.md. Keep GOALS.md aligned with user changes.
- Preserve all work. No commit, push, deployment or external publication without authorization. Never clean the ignored .build directory blindly. It contains the local toolchain, authoring data and validation output.
- Work from this directory in PowerShell. The Godot root is Forest. Keep offline runtime dependencies inside Forest, source scans in ArtSource and authoring scripts in Tools. Keep standalone Windows exports in Distribution.
- Judge image quality from actual Godot renders and the exported application's frames. Review motion over consecutive frames. No mockup or concept art as proof. Defer FPS targets, benchmarking and optimization during Phase 2. Keep any performance figures tied to hardware, output resolution, render scale, preset and build. Never ascribe Intel timings to the RTX 4050.
- Respect all asset licenses. Keep source URLs and license notes. Do not add a player account, network calls, UI clutter, combat, NPCs, story, music or other game systems. Keep the unobstructed first-person view as the default. Phase 2 adds one animated player, visible in a third-person view toggled with V.
- Do not reboot or change device settings on the user's behalf. Work around an unavailable discrete GPU with the available renderer while documenting the limits of verification.
