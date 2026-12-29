# Brackenwood

Brackenwood is a first-person walk through roughly 50 × 50 metres of old-growth woodland. A trail leads from mossy roots and a fern understory to a shallow creek crossing. Morning light, moving foliage, spatial creek audio and surface-matched footsteps are part of the scene.

![The trailhead in the packaged Windows build](Screenshots/01_Trailhead.png)

## Run the Windows build

On Windows 11 x64 with Vulkan-capable graphics, open [Brackenwood.exe](Distribution/Brackenwood/Brackenwood.exe). Version 0.1.0 has its project data embedded and runs offline. Keep the accompanying credits and notices when copying the release folder. The app starts fullscreen with V-sync. Use headphones or stereo speakers for the creek and forest ambience.

| Control | Action |
| --- | --- |
| W, A, S, D | Walk |
| Mouse | Look |
| Escape | Exit |
| F1, F2, F3, F4 | Low, Medium, High, Epic |

High is the default. The hotkeys save the chosen preset locally. Low and Medium lower internal resolution and reduce foliage and shadow reach. High and Epic render at native scale. Epic increases shadow coverage, foliage range and lighting detail.

To start in a 1080p window from PowerShell at the repository root, run:

```powershell
& .\Distribution\Brackenwood\Brackenwood.exe --windowed --resolution 1920x1080
```

## Edit and export

1. In Godot 4.8 stable, import [Forest/project.godot](Forest/project.godot). Let imports finish and press F5 to run. The entry scene is [grove.tscn](Forest/scenes/grove.tscn).
2. Use the baked woodland in `Forest/generated` and the runtime resources in `Forest/assets`. The source authoring library is [Woodland Library.blend](ArtSource/Woodland%20Library.blend), made with Blender 5.1.2. Keep it alongside the original scans so its relative texture paths resolve. The Python and Godot authoring scripts are in [Tools](Tools).
3. Install matching Godot 4.8 stable export templates and use **Project → Export → Windows Desktop → Export Project**. Clear **Export With Debug**. The preset embeds the project in a Windows x64 executable.

With the local Godot toolchain and templates, export from PowerShell at the repository root. The last command creates or replaces the executable at the given path.

```powershell
$godot = '.\.build\engine\Godot_v4.8-stable_win64_console.exe'
New-Item -ItemType Directory -Force 'Distribution/Brackenwood' | Out-Null
& $godot --headless --path Forest --import
& $godot --headless --path Forest --export-release 'Windows Desktop' '../Distribution/Brackenwood/Brackenwood.exe'
```

The Godot project opens and exports with the checked-in runtime resources. For procedural rebakes and the required local caches, see [HANDOFF.md](HANDOFF.md).

## Release evidence

- [Screenshots](Screenshots/README.md) from the standalone executable
- [Performance and verification](Docs/Performance.md), including hardware, timings and known limitations
- [Asset credits](Docs/Credits.md), [source manifest](Docs/Source-files.csv) and [Godot notices](Docs/Godot-Notices.txt)
