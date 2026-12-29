# Brackenwood 0.1.0 release verification

The tested Windows x64 executable contains embedded project data and is 444,200,824 bytes. Its SHA-256 is `f3d036860291786cf81c45174ce570c2de6648187307df8732389dfb5f2830c9`.

## Packaged performance

Windows 11 build 26300, Intel Core 5 210H, 16 GB system RAM, NVIDIA GeForce RTX 4050 Laptop GPU with 6 GB VRAM, NVIDIA driver 556.19. The non-debug Godot 4.8 release used Vulkan 1.3.278, Forward+ and WASAPI. Each run used the same 24-second camera route after warmup at 1920 × 1080 output with V-sync off. Ordinary play uses V-sync.

| Preset | Render scale | Average FPS | p99 frame time | Frames over 16.67 ms | Mean process 3D utilization | Peak dedicated GPU memory |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | 62.5% | 286.19 | 5.707 ms | 0 / 6,869 | 88.48% | 737 MiB |
| Medium | 80% | 163.11 | 7.834 ms | 1 / 3,915 | 94.60% | 993 MiB |
| High | 100% | 91.33 | 13.426 ms | 0 / 2,192 | See repeat | 1,249 MiB |
| Epic | 100% | 78.45 | 15.740 ms | 5 / 1,883 | 97.25% | 1,249 MiB |
| High repeat | 100% | 90.45 | 13.656 ms | 0 / 2,171 | 96.63% | 1,232 MiB |

The original High run averaged 78.32 FPS in its slowest quarter. One Windows process counter sample in that run exceeded 100% and invalidated the utilization average. The repeat recorded 21 valid utilization samples. The benchmark tool now filters invalid percentages during aggregation and keeps the raw samples for diagnosis. The utilization metric samples the busiest 3D engine instance for the process. Memory figures are peaks from the sampled Windows process counters. [Benchmark results CSV](Benchmark-results.csv)

High meets the 1080p 60 FPS target on the measured route and is the default. It uses native temporal resolve, two shadow cascades and shorter foliage visibility than Epic. Epic extends that visibility and spends more on shadows, fog and screen-space lighting. Low and Medium use spatial upscaling and reduce fine foliage coverage. The world batches vegetation into spatial MultiMeshes and culls batches by distance, with mesh LODs for smaller projected objects. During source-project tuning on the RTX 4050 Laptop, moving Epic's shadow atlas from 8192 to 4096 raised the measured opening-view average from 52.75 to 68.59 FPS. Those tuning measurements are separate from the packaged results above.

## Playtest and visual review

- The original executable ran alone in a clean folder. It passed 71 headless checks and 92 graphical checks. The suite exercised a 42.90 m walking route, terrain and major-object collision, mouse look, F1–F4 and Escape.
- No TCP or UDP endpoint appeared in 219 process samples across the isolated tests. The package ran with its embedded assets.
- The packaged walk produced a 6.869-second 48 kHz stereo mix at −13.28 dBFS peak and −36.28 dBFS RMS. The earlier source-project mix was auditioned. The packaged recording was checked by measurement in this session.
- The visual review covered 25 High frames, including the opening, perimeter, stream and close-ups. Eight full-resolution frames accompany the release. [Screenshot gallery](../Screenshots/README.md)
- A cache-free copy of the Godot project imported and exported successfully. The source and the resulting Windows executable each passed 71 headless checks. The delivery executable is the original build used for the graphical and performance tests. Blender 5.1.2 opened the 77-object authoring library and resolved all 61 external images. The source manifest verified all 167 recorded files.

## Limits and follow-up

The 24-second route represents one repeatable workload on one laptop. Longer thermal runs and coverage on other Windows laptops would extend the performance evidence. Low and Medium can lose detail on thin foliage. Water uses a mix of screen-space reflections and baked off-screen canopy data. Finer near-bank reflections and broader variation in edge vegetation are possible visual improvements.

The packaged recording could not be auditioned in the final session. Godot logged a Windows certificate-store access error during capture, benchmarking and the cache-free source check in the restricted shell. Those runs completed, and the earlier isolated playtest logs were clean. The build is unsigned.
